"""Raw data sources.

* OpenWeather  - current weather + air pollution (current and history).  Key required.
* AQICN        - real-time station AQI.                                  Key required.
* Open-Meteo   - weather archive/forecast + air quality + UV.            No key.

Every function returns a DataFrame indexed by hourly UTC timestamps (tz-naive)
using the canonical column names from ``config.OBS_COLUMNS``.  A failed source
returns an empty frame instead of raising, so the pipeline keeps running when an
API is down (gaps are imputed later).
"""
from __future__ import annotations

import logging
import math
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timedelta, timezone

import pandas as pd
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from . import config
from .aqi import us_aqi

log = logging.getLogger(__name__)

_session = requests.Session()
# respect_retry_after_header=False: a rate-limited API can answer 429 with "Retry-After: 3600",
# which would otherwise make a scheduled run sleep for an hour. Worst case here is ~10 s of backoff.
_session.mount("https://", HTTPAdapter(max_retries=Retry(total=3, backoff_factor=1.5,
                                                         status_forcelist=[429, 500, 502, 503, 504],
                                                         respect_retry_after_header=False)))
_session.headers["User-Agent"] = "AgentWeather/1.0 (student forecasting project)"


class SourceError(RuntimeError):
    """API failure whose message never contains the request's query string (where API keys live)."""


def _get(url: str, params: dict, timeout: int = 60) -> dict:
    try:
        r = _session.get(url, params=params, timeout=timeout)
    except requests.RequestException as e:
        raise SourceError(f"{type(e).__name__} calling {url}") from None
    if r.status_code != 200:
        raise SourceError(f"HTTP {r.status_code} from {url}")
    return r.json()


def utc_now_hour() -> pd.Timestamp:
    return pd.Timestamp(datetime.now(timezone.utc)).tz_localize(None).floor("h")


def _hourly_frame(rows: list[dict]) -> pd.DataFrame:
    if not rows:
        return pd.DataFrame(columns=config.OBS_COLUMNS, index=pd.DatetimeIndex([], name="timestamp"))
    df = pd.DataFrame(rows)
    df["timestamp"] = pd.to_datetime(df["timestamp"]).dt.floor("h")
    df = df.groupby("timestamp").mean(numeric_only=True)
    return df.reindex(columns=config.OBS_COLUMNS).sort_index()


# ====================================================================== Open-Meteo
_OM_WEATHER = {
    "temperature_2m": "temperature", "relative_humidity_2m": "humidity", "dew_point_2m": "dew_point",
    "precipitation": "precipitation", "surface_pressure": "pressure", "cloud_cover": "cloud_cover",
    "wind_speed_10m": "wind_speed", "wind_direction_10m": "wind_dir",
}
_OM_AIR = {
    "us_aqi": "aqi", "pm2_5": "pm25", "pm10": "pm10", "nitrogen_dioxide": "no2", "ozone": "o3",
    "carbon_monoxide": "co", "sulphur_dioxide": "so2", "uv_index": "uv_index",
}


def _om_to_frame(payload: dict, mapping: dict) -> pd.DataFrame:
    hourly = payload.get("hourly", {})
    if "time" not in hourly:
        return pd.DataFrame()
    df = pd.DataFrame({"timestamp": pd.to_datetime(hourly["time"], unit="s")})
    for src, dst in mapping.items():
        if src in hourly:
            df[dst] = pd.to_numeric(pd.Series(hourly[src]), errors="coerce")
    return df.set_index("timestamp")


def openmeteo_weather(start: date, end: date) -> pd.DataFrame:
    """Hourly weather. ERA5 archive for older dates, forecast API for the last ~2 weeks."""
    common = {"latitude": config.LAT, "longitude": config.LON, "hourly": ",".join(_OM_WEATHER),
              "wind_speed_unit": "ms", "timezone": "GMT", "timeformat": "unixtime"}
    frames = []
    today = datetime.now(timezone.utc).date()
    archive_end = min(end, today - timedelta(days=7))
    try:
        if start <= archive_end:
            p = _get("https://archive-api.open-meteo.com/v1/archive",
                     {**common, "start_date": start.isoformat(), "end_date": archive_end.isoformat()}, timeout=120)
            frames.append(_om_to_frame(p, _OM_WEATHER))
    except Exception as e:  # noqa: BLE001
        log.warning("Open-Meteo archive failed: %s", e)
    try:
        recent_start = max(start, today - timedelta(days=60))
        p = _get("https://api.open-meteo.com/v1/forecast",
                 {**common, "start_date": recent_start.isoformat(), "end_date": min(end, today).isoformat()})
        frames.append(_om_to_frame(p, _OM_WEATHER))
    except Exception as e:  # noqa: BLE001
        log.warning("Open-Meteo forecast (recent) failed: %s", e)
    if not frames:
        return pd.DataFrame()
    df = pd.concat(frames)
    df = df[~df.index.duplicated(keep="last")]  # recent API wins on overlap
    return df.sort_index()


def openmeteo_air(start: date, end: date) -> pd.DataFrame:
    frames = []
    cur = start
    while cur <= end:
        chunk_end = min(end, cur + timedelta(days=90))
        try:
            p = _get("https://air-quality-api.open-meteo.com/v1/air-quality",
                     {"latitude": config.LAT, "longitude": config.LON, "hourly": ",".join(_OM_AIR),
                      "timezone": "GMT", "timeformat": "unixtime",
                      "start_date": cur.isoformat(), "end_date": chunk_end.isoformat()}, timeout=120)
            frames.append(_om_to_frame(p, _OM_AIR))
        except Exception as e:  # noqa: BLE001
            log.warning("Open-Meteo air quality %s..%s failed: %s", cur, chunk_end, e)
        cur = chunk_end + timedelta(days=1)
    if not frames:
        return pd.DataFrame()
    df = pd.concat(frames)
    return df[~df.index.duplicated(keep="last")].sort_index()


def openmeteo(start: date, end: date) -> pd.DataFrame:
    w, a = openmeteo_weather(start, end), openmeteo_air(start, end)
    df = w.join(a, how="outer") if not w.empty else a
    if df is None or df.empty:
        return _hourly_frame([])
    df = df.reindex(columns=config.OBS_COLUMNS)
    df.index.name = "timestamp"
    return df[df.index <= utc_now_hour()]


# ====================================================================== OpenWeather
def openweather_current() -> pd.DataFrame:
    if not config.OPENWEATHER_API_KEY:
        return _hourly_frame([])
    try:
        p = _get("https://api.openweathermap.org/data/2.5/weather",
                 {"lat": config.LAT, "lon": config.LON, "units": "metric", "appid": config.OPENWEATHER_API_KEY})
        main, wind = p.get("main", {}), p.get("wind", {})
        rain = (p.get("rain") or {}).get("1h", 0.0) + (p.get("snow") or {}).get("1h", 0.0)
        row = {
            "timestamp": datetime.fromtimestamp(p["dt"], timezone.utc).replace(tzinfo=None),
            "temperature": main.get("temp"), "humidity": main.get("humidity"),
            "pressure": main.get("grnd_level") or main.get("pressure"),
            "precipitation": rain, "wind_speed": wind.get("speed"), "wind_dir": wind.get("deg"),
            "cloud_cover": (p.get("clouds") or {}).get("all"),
        }
        return _hourly_frame([row])
    except Exception as e:  # noqa: BLE001
        log.warning("OpenWeather current failed: %s", e)
        return _hourly_frame([])


def _ow_air_rows(items: list[dict]) -> list[dict]:
    rows = []
    for it in items:
        c = it.get("components", {})
        rows.append({
            "timestamp": datetime.fromtimestamp(it["dt"], timezone.utc).replace(tzinfo=None),
            "pm25": c.get("pm2_5"), "pm10": c.get("pm10"), "no2": c.get("no2"), "o3": c.get("o3"),
            "co": c.get("co"), "so2": c.get("so2"),
            "aqi": us_aqi(c.get("pm2_5"), c.get("pm10")),
        })
    return rows


def openweather_air_current() -> pd.DataFrame:
    if not config.OPENWEATHER_API_KEY:
        return _hourly_frame([])
    try:
        p = _get("https://api.openweathermap.org/data/2.5/air_pollution",
                 {"lat": config.LAT, "lon": config.LON, "appid": config.OPENWEATHER_API_KEY})
        return _hourly_frame(_ow_air_rows(p.get("list", [])))
    except Exception as e:  # noqa: BLE001
        log.warning("OpenWeather air (current) failed: %s", e)
        return _hourly_frame([])


def openweather_air_history(start: date, end: date) -> pd.DataFrame:
    if not config.OPENWEATHER_API_KEY:
        return _hourly_frame([])
    rows: list[dict] = []
    cur = start
    while cur <= end:
        chunk_end = min(end, cur + timedelta(days=60))
        t0 = int(datetime(cur.year, cur.month, cur.day, tzinfo=timezone.utc).timestamp())
        t1 = int(datetime(chunk_end.year, chunk_end.month, chunk_end.day, 23, tzinfo=timezone.utc).timestamp())
        try:
            p = _get("https://api.openweathermap.org/data/2.5/air_pollution/history",
                     {"lat": config.LAT, "lon": config.LON, "start": t0, "end": t1,
                      "appid": config.OPENWEATHER_API_KEY}, timeout=120)
            rows += _ow_air_rows(p.get("list", []))
        except Exception as e:  # noqa: BLE001
            log.warning("OpenWeather air history %s..%s failed: %s", cur, chunk_end, e)
        cur = chunk_end + timedelta(days=1)
    df = _hourly_frame(rows)
    return df[df.index <= utc_now_hour()]  # this endpoint also returns *forecast* hours - keep observations only


def openweather_air_recent(start: pd.Timestamp) -> pd.DataFrame:
    """Hourly air pollution from ``start`` until now, one request per day, fetched side by side.
    Missed hours are filled from here so that AQI keeps coming from one source. This endpoint can
    be very slow, so each day gets a single short attempt; a day that fails is retried by the next run."""
    if not config.OPENWEATHER_API_KEY:
        return _hourly_frame([])
    now = utc_now_hour()

    def one_day(day: pd.Timestamp) -> list[dict]:
        t0 = int(day.tz_localize("UTC").timestamp())
        try:
            r = requests.get("https://api.openweathermap.org/data/2.5/air_pollution/history", timeout=(10, 20),
                             params={"lat": config.LAT, "lon": config.LON, "start": t0, "end": t0 + 86399,
                                     "appid": config.OPENWEATHER_API_KEY})
            if r.status_code != 200:
                raise SourceError(f"HTTP {r.status_code}")
            return _ow_air_rows(r.json().get("list", []))
        except Exception as e:  # noqa: BLE001 - only the type is logged: the message can contain the API key
            log.warning("OpenWeather air history for %s failed: %s", day.date(), type(e).__name__)
            return []

    days = pd.date_range(pd.Timestamp(start).normalize(), now.normalize(), freq="D")
    with ThreadPoolExecutor(max_workers=4) as pool:
        rows = [row for part in pool.map(one_day, days) for row in part]
    df = _hourly_frame(rows)
    return df[(df.index >= start) & (df.index <= now)]


# ====================================================================== AQICN
def aqicn_current() -> pd.DataFrame:
    if not config.AQICN_API_KEY:
        return _hourly_frame([])
    try:
        p = _get(f"https://api.waqi.info/feed/{config.AQICN_STATION}/", {"token": config.AQICN_API_KEY})
        if p.get("status") != "ok":
            raise RuntimeError(f"AQICN status={p.get('status')} data={p.get('data')}")
        d = p["data"]
        geo = (d.get("city") or {}).get("geo") or []
        if len(geo) == 2:  # the nearest AQICN station can be in another city; only use it if close
            km = 111.0 * math.hypot(geo[0] - config.LAT, (geo[1] - config.LON) * math.cos(math.radians(config.LAT)))
            if km > config.AQICN_MAX_KM:
                log.warning("AQICN station %s is %.0f km away (> %.0f km); ignoring",
                            (d.get("city") or {}).get("name"), km, config.AQICN_MAX_KM)
                return _hourly_frame([])
        iaqi = d.get("iaqi", {})
        aqi = pd.to_numeric(d.get("aqi"), errors="coerce")
        ts = d.get("time", {}).get("iso")
        ts = pd.Timestamp(ts).tz_convert("UTC").tz_localize(None) if ts else utc_now_hour()
        # AQICN publishes the station's last update; ignore readings older than 3 hours.
        if utc_now_hour() - ts.floor("h") > pd.Timedelta(hours=3):
            log.warning("AQICN reading is stale (%s); ignoring", ts)
            return _hourly_frame([])
        row = {"timestamp": ts, "aqi": aqi}
        for k_src, k_dst in (("pm25", "pm25_aqicn_index"),):
            if k_src in iaqi:
                row[k_dst] = iaqi[k_src].get("v")
        return _hourly_frame([row])
    except Exception as e:  # noqa: BLE001
        log.warning("AQICN failed: %s", e)
        return _hourly_frame([])

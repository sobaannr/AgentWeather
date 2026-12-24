"""Cached data access plus the time-zone and unit helpers every page shares."""
from __future__ import annotations

from datetime import datetime, timezone

import numpy as np
import pandas as pd
import streamlit as st

from agentweather import config
from agentweather.aqi import aqi_category  # noqa: F401 - re-exported for pages
from agentweather.store import FEATURE_GROUPS, get_store

# Runs are hourly at best and GitHub sometimes skips many in a row. After a full day without data the
# last forecast has expired too, so the pages switch to "last saved" mode.
STALE_HOURS = 24

# --------------------------------------------------------------------------- metadata
LABELS = {
    "aqi": "Air quality index", "temperature": "Temperature", "precipitation": "Precipitation",
    "rain_probability": "Chance of rain", "humidity": "Relative humidity", "uv_index": "UV index",
    "wind_speed": "Wind speed", "wind_dir": "Wind direction", "pressure": "Pressure",
    "cloud_cover": "Cloud cover", "dew_point": "Dew point", "pm25": "PM2.5", "pm10": "PM10",
    "no2": "NO2", "o3": "O3", "co": "CO", "so2": "SO2",
}
SHORT = {"aqi": "AQI", "temperature": "Temperature", "precipitation": "Rain", "humidity": "Humidity",
         "uv_index": "UV index", "wind_speed": "Wind"}
BASE_UNITS = {
    "aqi": "", "temperature": "°C", "dew_point": "°C", "precipitation": "mm", "rain_probability": "%",
    "humidity": "%", "uv_index": "", "wind_speed": "m/s", "wind_dir": "°", "pressure": "hPa",
    "cloud_cover": "%", "pm25": "µg/m³", "pm10": "µg/m³", "no2": "µg/m³", "o3": "µg/m³", "co": "µg/m³",
    "so2": "µg/m³",
}
DECIMALS = {"aqi": 0, "temperature": 1, "dew_point": 1, "precipitation": 1, "rain_probability": 0,
            "humidity": 0, "uv_index": 1, "wind_speed": 1, "wind_dir": 0, "pressure": 0, "cloud_cover": 0}
IMPERIAL = {
    "temperature": ("°F", lambda v: v * 9 / 5 + 32, 1),
    "dew_point": ("°F", lambda v: v * 9 / 5 + 32, 1),
    "wind_speed": ("mph", lambda v: v * 2.236936, 1),
    "precipitation": ("in", lambda v: v / 25.4, 2),
}
PUBLIC_METRICS = ["aqi", "temperature", "precipitation", "humidity", "uv_index", "wind_speed"]
POLLUTANTS = ["pm25", "pm10", "no2", "o3", "co", "so2"]
COMPASS = ["N", "NNE", "NE", "ENE", "E", "ESE", "SE", "SSE", "S", "SSW", "SW", "WSW", "W", "WNW", "NW", "NNW"]


# --------------------------------------------------------------------------- settings
def imperial() -> bool:
    return st.session_state.get("units") == "Imperial"


def utc_display() -> bool:
    return st.session_state.get("tz") == "UTC"


def tz_label() -> str:
    return "UTC" if utc_display() else config.TIMEZONE


def unit(metric: str) -> str:
    if imperial() and metric in IMPERIAL:
        return IMPERIAL[metric][0]
    return BASE_UNITS.get(metric, "")


def decimals(metric: str) -> int:
    if imperial() and metric in IMPERIAL:
        return IMPERIAL[metric][2]
    return DECIMALS.get(metric, 1)


def conv(metric: str, values):
    """Convert stored SI values to the display unit system."""
    if imperial() and metric in IMPERIAL:
        return IMPERIAL[metric][1](values)
    return values


def fmt(metric: str, value, with_unit: bool = True) -> str:
    if value is None or (isinstance(value, float) and np.isnan(value)):
        return "-"
    v = conv(metric, float(value))
    u = unit(metric)
    s = f"{v:,.{decimals(metric)}f}"
    if not with_unit or not u:
        return s
    return f"{s}{u}" if u in ("°C", "°F", "%", "°") else f"{s} {u}"


def axis_title(metric: str) -> str:
    u = unit(metric)
    return f"{LABELS.get(metric, metric)} ({u})" if u else LABELS.get(metric, metric)


def compass(deg: float) -> str:
    return COMPASS[int((float(deg) % 360) / 22.5 + 0.5) % 16]


# --------------------------------------------------------------------------- time
def utcnow() -> pd.Timestamp:
    return pd.Timestamp(datetime.now(timezone.utc)).tz_localize(None)


def to_display(ts):
    """Stored timestamps are naive UTC; convert to the selected display zone (naive)."""
    if utc_display():
        return pd.to_datetime(ts)
    if isinstance(ts, pd.Series):
        return pd.to_datetime(ts).dt.tz_localize("UTC").dt.tz_convert(config.TIMEZONE).dt.tz_localize(None)
    if isinstance(ts, pd.DatetimeIndex):
        return ts.tz_localize("UTC").tz_convert(config.TIMEZONE).tz_localize(None)
    return pd.Timestamp(ts).tz_localize("UTC").tz_convert(config.TIMEZONE).tz_localize(None)


def age(ts) -> pd.Timedelta:
    return utcnow() - pd.Timestamp(ts)


def age_text(ts) -> str:
    mins = max(0, int(age(ts).total_seconds() // 60))
    if mins < 60:
        return f"{mins} min ago"
    if mins < 48 * 60:
        return f"{mins // 60} h ago"
    return f"{mins // 1440} days ago"


# --------------------------------------------------------------------------- reads
@st.cache_resource(show_spinner="Connecting to the feature store")
def store():
    return get_store()


@st.cache_resource
def _last_good() -> dict[str, pd.DataFrame]:
    """The last successful read of each table and period, used when the store cannot be reached."""
    return {}


@st.cache_data(ttl=300, show_spinner="Connecting to the feature store")
def connected_backend() -> str | None:
    """Name of the store in use, or None when connecting to it fails.
    Cached, so that a failed login is tried again every five minutes and not for every table."""
    try:
        return store().backend
    except Exception:  # noqa: BLE001 - the pages then say that the store cannot be reached
        return None


@st.cache_data(ttl=300, show_spinner="Loading data")
def _fetch(name: str, days: float | None, end: pd.Timestamp | None) -> tuple[pd.DataFrame, bool]:
    """(rows, whether the store could be read). ``end`` is None for "now"."""
    if connected_backend() is None:
        return pd.DataFrame(), False
    since = None if days is None else (utcnow() if end is None else end) - pd.Timedelta(days=days)
    try:
        return store().read(name, since=since, strict=True), True
    except Exception:  # noqa: BLE001 - pages show an empty state instead of a stack trace
        return pd.DataFrame(), False


def _read(name: str, days: float | None, end: pd.Timestamp | None) -> pd.DataFrame:
    df, ok = _fetch(name, days, end)
    key = f"{name}:{days}"
    if ok:
        _last_good()[key] = df
        return df
    return _last_good().get(key, df).copy()


def stale_since() -> pd.Timestamp | None:
    """None while data is arriving. Otherwise the time it stopped: the older of the newest
    observation and the newest agent run, so that both are inside every page's period."""
    limit = utcnow() - pd.Timedelta(hours=STALE_HOURS)
    ends = []
    for name in ("weather_observations", "agent_runs"):
        col = FEATURE_GROUPS[name].event_time
        df = _read(name, 3 if name == "weather_observations" else 7, None)
        if df.empty or df[col].max() < limit:
            everything = _read(name, None, None)
            df = df if everything.empty else everything
        if not df.empty:
            ends.append(df[col].max())
    return min(ends) if ends and min(ends) < limit else None


def store_reachable() -> bool:
    return _fetch("weather_observations", 3, None)[1]


def clock() -> pd.Timestamp:
    """The moment the pages describe: now, or the last saved data when nothing new arrives."""
    return stale_since() or utcnow()


def read(name: str, days: float | None = None) -> pd.DataFrame:
    """Rows of a table from the last ``days`` days, counted back from ``clock()``."""
    return _read(name, days, None if days is None else stale_since())


def observations(days: float | None) -> pd.DataFrame:
    df = read("weather_observations", days=days)
    if df.empty:
        return df
    df = df.sort_values("timestamp").drop_duplicates("timestamp", keep="last").reset_index(drop=True)
    df["time"] = to_display(df["timestamp"])
    return df


def forecast_runs(ledger: pd.DataFrame) -> pd.DataFrame:
    """One row per forecast run, newest first."""
    if ledger.empty:
        return pd.DataFrame(columns=["run_id", "created_at"])
    return (ledger.groupby("run_id", as_index=False)["created_at"].max()
            .sort_values("created_at", ascending=False).reset_index(drop=True))


def forecast_wide(ledger: pd.DataFrame, run_id: str | None = None) -> pd.DataFrame:
    """Forecast of one run (default: latest) as a time-indexed table, one column per metric."""
    if ledger.empty:
        return pd.DataFrame()
    if run_id is None:
        run_id = forecast_runs(ledger)["run_id"].iloc[0]
    sub = ledger[ledger["run_id"] == run_id]
    wide = sub.pivot_table(index="target_time", columns="metric", values="forecast").sort_index()
    wide.index.name = "target_time"
    return wide


def latest_promoted(mm: pd.DataFrame) -> pd.Series | None:
    if mm.empty:
        return None
    b = mm[mm["target"] == "_bundle"]
    if b.empty:
        return None
    promoted = b[b["promoted"] > 0]
    pick = promoted if not promoted.empty else b
    return pick.sort_values("trained_at").iloc[-1]


def imputed_share(df: pd.DataFrame, column: str) -> float:
    if df.empty or "imputed" not in df:
        return float("nan")
    return float(df["imputed"].astype(str).str.split(",").map(lambda xs: column in xs).mean())


def csv_bytes(df: pd.DataFrame) -> bytes:
    return df.to_csv(index=False).encode("utf-8")

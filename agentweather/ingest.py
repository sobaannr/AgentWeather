"""Feature pipeline logic: hourly ingestion and historical backfill (same code path)."""
from __future__ import annotations

import logging
from datetime import timedelta

import pandas as pd

from . import config, sources
from .features import build_features
from .fusion import PRIORITY, WEATHER_PRIORITY, fuse, impute
from .store import get_store

log = logging.getLogger(__name__)
SRC_COLS = ["aqi_source", "weather_source"]
AIR_COLS = ["aqi", "pm25", "pm10", "no2", "o3", "co", "so2"]
WEATHER_COLS = [c for c in config.OBS_COLUMNS if c not in PRIORITY]
REPAIR_DAYS = 21  # how far back a run looks for weather saved from the fallback source


def _write(obs: pd.DataFrame, feats: pd.DataFrame, since: pd.Timestamp | None, wait: bool = True) -> dict:
    store = get_store()
    o = obs.reset_index()
    o.insert(0, "city", config.CITY)
    if since is not None:
        o = o[o["timestamp"] >= since]
        feats = feats[feats["timestamp"] >= since]
    store.insert("weather_observations", o, wait=wait)
    store.insert("weather_features", feats, wait=wait)
    return {"observation_rows": len(o), "feature_rows": len(feats),
            "first": str(o["timestamp"].min()) if len(o) else None,
            "last": str(o["timestamp"].max()) if len(o) else None}


def backfill(days: int = config.BACKFILL_DAYS) -> dict:
    """Run the feature pipeline over past dates to build training data."""
    end = sources.utc_now_hour().date()
    start = end - timedelta(days=days)
    log.info("Backfilling %s .. %s for %s", start, end, config.CITY)
    om = sources.openmeteo(start, end)
    ow_air = sources.openweather_air_history(start, end)
    fused = fuse({"openweather": ow_air, "openmeteo": om})
    fused = fused[fused.index <= sources.utc_now_hour()]  # never store future hours as observations
    if fused.empty:
        raise RuntimeError("Backfill fetched no data from any source")
    obs = impute(fused)
    feats = build_features(obs)
    summary = _write(obs, feats, since=None)
    summary["mode"] = "backfill"
    return summary


def _stored_raw(stored: pd.DataFrame) -> pd.DataFrame:
    """Stored observations with previously-imputed cells blanked, so real data can replace them."""
    s = stored.set_index("timestamp").sort_index()
    s = s[[c for c in config.OBS_COLUMNS + SRC_COLS + ["imputed"] if c in s]].copy()
    if "imputed" in s:
        for ts, imp in s["imputed"].items():
            cols = [c for c in str(imp).split(",") if c in config.OBS_COLUMNS]
            if cols:
                s.loc[ts, cols] = float("nan")
    return s.drop(columns=["imputed"], errors="ignore")


def _prefer_better_source(stored: pd.DataFrame, fresh: pd.DataFrame) -> pd.DataFrame:
    """Blank stored values that a higher-priority source can now supply.

    The sources differ a lot (AQI, temperature, humidity), so hours kept from a fallback source make
    the series jump between two scales. Runs do not fire every hour and APIs fail at times, so such
    hours are replaced as soon as the main source has them."""
    out = stored.copy()
    for main, src, cols, order in (("aqi", "aqi_source", AIR_COLS, PRIORITY["aqi"]),
                                   ("temperature", "weather_source", WEATHER_COLS, WEATHER_PRIORITY)):
        rank = {name: i for i, name in enumerate(order)}
        old = stored[src].map(rank).fillna(len(rank))
        new = fresh[src].reindex(stored.index).map(rank).fillna(len(rank))
        better = (new < old) & fresh[main].reindex(stored.index).notna()
        for col in cols:
            out.loc[better & fresh[col].reindex(stored.index).notna(), col] = float("nan")
    return out


def hourly() -> dict:
    """Fetch the latest hour from every source, fuse, impute, engineer features and upsert.
    Auto-backfills when the feature store is empty, and self-heals gaps (missed cron runs).
    The read is strict: a store that cannot be read must stop the run, not trigger a 2-year backfill."""
    store = get_store()
    now = sources.utc_now_hour()
    recent = store.read("weather_observations", since=now - pd.Timedelta(days=REPAIR_DAYS), strict=True)
    n_recent = int((recent["timestamp"] >= now - pd.Timedelta(days=config.MIN_HISTORY_DAYS)).sum()) if len(recent) else 0
    if n_recent < config.MIN_HISTORY_DAYS * 24 * 0.5:
        log.info("Feature store has %d recent rows -> running automatic backfill", n_recent)
        return backfill()

    last_ts = recent["timestamp"].max()
    air_start = min(now - pd.Timedelta(days=7), last_ts - pd.Timedelta(days=2))
    # Hours saved from the fallback weather source: include them, and the day before whose 24 h targets
    # they are, so that this run can replace them.
    fallback = recent.loc[recent["weather_source"] == WEATHER_PRIORITY[1], "timestamp"]
    context_start = air_start if fallback.empty else min(air_start, fallback.min() - pd.Timedelta(days=2))
    context_start = max(context_start, recent["timestamp"].min())
    stored = recent[recent["timestamp"] >= context_start]

    live = {
        "aqicn": sources.aqicn_current(),
        "openweather": sources.openweather_current().combine_first(sources.openweather_air_current())
        .combine_first(sources.openweather_air_recent(air_start)),
        "openmeteo": sources.openmeteo(context_start.date(), now.date()),
    }
    fresh = fuse(live)
    fresh = fresh[fresh.index <= now]  # never store future hours as observations
    s = _prefer_better_source(_stored_raw(stored), fresh)
    idx = fresh.index.union(s.index)
    idx = idx[idx >= context_start]
    f, s = fresh.reindex(idx), s.reindex(idx)
    for col in config.OBS_COLUMNS:
        f[col] = s[col].combine_first(f[col])
    f["aqi_source"] = s["aqi_source"].where(s["aqi"].notna(), f["aqi_source"])
    f["weather_source"] = s["weather_source"].where(s["temperature"].notna(), f["weather_source"])

    obs = impute(f)
    feats = build_features(obs)
    # The whole context is saved again, less the first day, whose rolling features lack history.
    write_since = min(context_start + pd.Timedelta(days=1), last_ts - pd.Timedelta(hours=config.HORIZON))
    summary = _write(obs, feats, since=write_since)
    latest = obs.iloc[-1]
    summary.update({"mode": "hourly", "latest_timestamp": str(obs.index[-1]),
                    "aqi_source": latest.get("aqi_source"), "weather_source": latest.get("weather_source"),
                    "imputed_latest": latest.get("imputed"),
                    "sources_ok": {k: (not v.empty) for k, v in live.items()}})
    return summary

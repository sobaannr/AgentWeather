"""Source fusion and missing-value imputation.

Fusion strategy: **source priority**, column by column.  For every hour and every
variable we take the first non-missing value in the priority list below; the
winning source is recorded in ``aqi_source`` / ``weather_source``.

Imputation strategy (applied after fusion, in this order):
1. Gaps that a fallback source could fill were already filled by fusion.
2. ``precipitation`` - remaining gaps set to 0 mm (most hours are dry; interpolating rain is meaningless).
3. Short gaps (<= 6 h) in continuous variables - time-based linear interpolation.
   Wind direction is interpolated through its sin/cos components to respect the 0/360 wrap.
4. Longer gaps - hour-of-day median of the surrounding window (keeps the diurnal cycle,
   e.g. UV stays 0 at night).
5. Anything still missing (very short histories) - forward fill then backward fill.
Every row stores the list of imputed columns in ``imputed`` so imputation is auditable.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from . import config

PRIORITY = {
    "aqi": ["aqicn", "openweather", "openmeteo"],
    "pm25": ["openweather", "openmeteo"], "pm10": ["openweather", "openmeteo"],
    "no2": ["openweather", "openmeteo"], "o3": ["openweather", "openmeteo"],
    "co": ["openweather", "openmeteo"], "so2": ["openweather", "openmeteo"],
    "uv_index": ["openmeteo"],
}
# Open-Meteo first: the models are trained on two years of it, and OpenWeather readings differ enough
# (up to 4 °C and 72 points of humidity in December 2026) to put jumps into the series.
WEATHER_PRIORITY = ["openmeteo", "openweather"]
SHORT_GAP_HOURS = 6


def fuse(sources: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Combine per-source hourly frames into one record per timestamp."""
    frames = {k: v for k, v in sources.items() if v is not None and not v.empty}
    if not frames:
        return pd.DataFrame(columns=config.OBS_COLUMNS + ["aqi_source", "weather_source"])
    idx = pd.DatetimeIndex(sorted(set().union(*[f.index for f in frames.values()])), name="timestamp")
    out = pd.DataFrame(index=idx)
    for col in config.OBS_COLUMNS:
        order = PRIORITY.get(col, WEATHER_PRIORITY)
        series = pd.Series(np.nan, index=idx, dtype="float64")
        src = pd.Series(pd.NA, index=idx, dtype="object")
        for name in order:
            f = frames.get(name)
            if f is None or col not in f:
                continue
            s = pd.to_numeric(f[col], errors="coerce").reindex(idx)
            take = series.isna() & s.notna()
            series[take] = s[take]
            src[take] = name
        out[col] = series
        if col == "aqi":
            out["aqi_source"] = src
        if col == "temperature":
            out["weather_source"] = src
    out["aqi_source"] = out["aqi_source"].fillna("none").astype(str)
    out["weather_source"] = out["weather_source"].fillna("none").astype(str)
    return out


def impute(df: pd.DataFrame) -> pd.DataFrame:
    """Return a gap-free hourly frame (see module docstring for the strategy)."""
    if df.empty:
        return df
    df = df.sort_index()
    full_idx = pd.date_range(df.index.min(), df.index.max(), freq="h", name="timestamp")
    df = df.reindex(full_idx)
    missing_before = df[config.OBS_COLUMNS].isna()

    df["precipitation"] = df["precipitation"].fillna(0.0)

    # wind direction through sin/cos
    rad = np.deg2rad(df["wind_dir"])
    ws, wc = np.sin(rad), np.cos(rad)

    cont = [c for c in config.OBS_COLUMNS if c not in ("precipitation", "wind_dir")]
    tmp = df[cont].copy()
    tmp["_wsin"], tmp["_wcos"] = ws, wc
    tmp = tmp.interpolate(method="time", limit=SHORT_GAP_HOURS, limit_area="inside")
    hour = tmp.index.hour
    for col in tmp.columns:
        if tmp[col].isna().any():
            clim = tmp[col].groupby(hour).transform("median")
            tmp[col] = tmp[col].fillna(clim)
    tmp = tmp.ffill().bfill()
    for col in cont:
        df[col] = tmp[col]
    df["wind_dir"] = (np.rad2deg(np.arctan2(tmp["_wsin"], tmp["_wcos"])) + 360) % 360

    # physical bounds
    df["humidity"] = df["humidity"].clip(0, 100)
    df["uv_index"] = df["uv_index"].clip(lower=0)
    df["precipitation"] = df["precipitation"].clip(lower=0)
    df["wind_speed"] = df["wind_speed"].clip(lower=0)
    df["aqi"] = df["aqi"].clip(lower=0)

    for col in ("aqi_source", "weather_source"):
        if col in df:
            df[col] = df[col].fillna("imputed").astype(str)
    imputed = missing_before & df[config.OBS_COLUMNS].notna()
    df["imputed"] = imputed.apply(lambda r: ",".join(r.index[r.values]), axis=1).astype(str)
    df["n_imputed"] = imputed.sum(axis=1).astype("int64")
    return df

"""Feature engineering + 24-hour-ahead targets.

Each row describes the city at hour ``t`` and (once known) the observed values at
``t + 24h`` in ``target_*`` columns.  The newest 24 rows therefore have no target and
are used for forecasting only: row ``t`` forecasts hour ``t + 24``.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from . import config

DYNAMIC = ["aqi", "pm25", "temperature", "precipitation", "humidity", "uv_index", "wind_speed"]
LAGS = [1, 3, 6, 24]
DIFFS = [1, 3, 24]
ROLLS = [3, 6, 24]
TARGET_PREFIX = "target_"
ID_COLS = ["city", "timestamp"]


def _add_base(df: pd.DataFrame) -> pd.DataFrame:
    rad = np.deg2rad(df["wind_dir"])
    df["wind_dir_sin"] = np.sin(rad)
    df["wind_dir_cos"] = np.cos(rad)
    df["wind_u"] = -df["wind_speed"] * df["wind_dir_sin"]  # direction is "from"
    df["wind_v"] = -df["wind_speed"] * df["wind_dir_cos"]
    df["is_rain"] = (df["precipitation"] >= config.RAIN_THRESHOLD_MM).astype("float64")
    return df


def _add_time(df: pd.DataFrame) -> pd.DataFrame:
    local = df.index.tz_localize("UTC").tz_convert(config.TIMEZONE)
    df["hour"] = local.hour.astype("int64")
    df["day_of_week"] = local.day_of_week.astype("int64")
    df["day_of_month"] = local.day.astype("int64")
    df["month"] = local.month.astype("int64")
    df["day_of_year"] = local.day_of_year.astype("int64")
    df["is_weekend"] = (local.day_of_week >= 5).astype("int64")
    df["hour_sin"] = np.sin(2 * np.pi * df["hour"] / 24)
    df["hour_cos"] = np.cos(2 * np.pi * df["hour"] / 24)
    df["doy_sin"] = np.sin(2 * np.pi * df["day_of_year"] / 365.25)
    df["doy_cos"] = np.cos(2 * np.pi * df["day_of_year"] / 365.25)
    return df


def _add_dynamic(df: pd.DataFrame) -> pd.DataFrame:
    new = {}
    for c in DYNAMIC:
        s = df[c]
        for k in LAGS:
            new[f"{c}_lag{k}"] = s.shift(k)
        for k in DIFFS:
            new[f"{c}_diff{k}"] = s - s.shift(k)          # rate of change per k hours
        for w in ROLLS:
            new[f"{c}_rmean{w}"] = s.rolling(w, min_periods=1).mean()
        new[f"{c}_rstd24"] = s.rolling(24, min_periods=2).std()
        new[f"{c}_rmax24"] = s.rolling(24, min_periods=1).max()
    new["precipitation_rsum24"] = df["precipitation"].rolling(24, min_periods=1).sum()
    new["rain_hours24"] = df["is_rain"].rolling(24, min_periods=1).sum()
    new["wind_u_rmean6"] = df["wind_u"].rolling(6, min_periods=1).mean()
    new["wind_v_rmean6"] = df["wind_v"].rolling(6, min_periods=1).mean()
    new["pressure_diff3"] = df["pressure"] - df["pressure"].shift(3)
    return pd.concat([df, pd.DataFrame(new, index=df.index)], axis=1)


def _add_targets(df: pd.DataFrame) -> pd.DataFrame:
    for target, base in config.TARGETS.items():
        df[TARGET_PREFIX + target] = df[base].shift(-config.HORIZON)
    return df


def build_features(obs: pd.DataFrame) -> pd.DataFrame:
    """obs: imputed, gap-free hourly observations indexed by tz-naive UTC timestamp."""
    df = obs[config.OBS_COLUMNS].astype("float64").copy()
    df = df.asfreq("h")
    df = _add_base(df)
    df = _add_time(df)
    df = _add_dynamic(df)
    df = _add_targets(df)
    df = df.drop(columns=["wind_dir"])
    df.index.name = "timestamp"
    out = df.reset_index()
    out.insert(0, "city", config.CITY)
    return out


def feature_columns(df: pd.DataFrame) -> list[str]:
    return [c for c in df.columns if c not in ID_COLS and not c.startswith(TARGET_PREFIX)]


def target_columns() -> list[str]:
    return [TARGET_PREFIX + t for t in config.TARGETS]


# Compact feature set used by the sequence (LSTM) model.
SEQ_FEATURES = [
    "aqi", "pm25", "pm10", "no2", "o3", "co", "temperature", "humidity", "precipitation", "is_rain",
    "uv_index", "wind_speed", "wind_dir_sin", "wind_dir_cos", "pressure", "cloud_cover", "dew_point",
    "hour_sin", "hour_cos", "doy_sin", "doy_cos",
]

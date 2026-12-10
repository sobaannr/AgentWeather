"""Fixed, documented hazard rules for all six metrics.

Each rule: (metric, threshold, level, audiences, label).  For every metric the highest
level whose threshold is crossed anywhere in the next 24 hours becomes a hazard.
Thresholds follow US EPA AQI categories, NOAA heat-index bands, WHO UV index bands,
the Beaufort scale and common rainfall-intensity definitions.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

GP, SG, OW = "general_public", "sensitive_groups", "outdoor_workers"
AUDIENCES = [GP, SG, OW]
LEVEL_RANK = {"advisory": 1, "warning": 2, "danger": 3}

# metric, comparison, threshold, level, audiences, label
RULES = [
    ("aqi", ">", 100, "advisory", [SG], "Air quality unhealthy for sensitive groups"),
    ("aqi", ">", 150, "warning", [GP, SG, OW], "Unhealthy air quality"),
    ("aqi", ">", 200, "danger", [GP, SG, OW], "Very unhealthy / hazardous air quality"),
    ("heat_index", ">=", 32, "advisory", [SG, OW], "Heat - extreme caution"),
    ("heat_index", ">=", 41, "warning", [GP, SG, OW], "Dangerous heat"),
    ("heat_index", ">=", 54, "danger", [GP, SG, OW], "Extreme heat danger"),
    ("temperature", "<=", 5, "advisory", [SG, OW], "Cold conditions"),
    ("temperature", "<=", 0, "warning", [GP, SG, OW], "Freezing temperatures"),
    ("precipitation", ">=", 2.5, "advisory", [GP, OW], "Moderate rain"),
    ("precipitation", ">=", 7.6, "warning", [GP, SG, OW], "Heavy rain"),
    ("precipitation_24h", ">=", 50, "danger", [GP, SG, OW], "Flood-producing rainfall"),
    ("rain_probability", ">=", 70, "advisory", [GP, OW], "High chance of rain"),
    ("humidity", ">=", 90, "advisory", [SG], "Very humid air"),
    ("humidity", "<=", 20, "advisory", [SG], "Very dry air"),
    ("uv_index", ">=", 6, "advisory", [SG, OW], "High UV"),
    ("uv_index", ">=", 8, "warning", [GP, SG, OW], "Very high UV"),
    ("uv_index", ">=", 11, "danger", [GP, SG, OW], "Extreme UV"),
    ("wind_speed", ">=", 10.8, "advisory", [GP, OW], "Strong winds"),
    ("wind_speed", ">=", 17.2, "warning", [GP, SG, OW], "Gale-force winds"),
    ("wind_speed", ">=", 24.5, "danger", [GP, SG, OW], "Storm-force winds"),
]
# which public metric each rule belongs to (6 public metrics)
RULE_METRIC = {"aqi": "aqi", "heat_index": "temperature", "temperature": "temperature",
               "precipitation": "precipitation", "precipitation_24h": "precipitation",
               "rain_probability": "precipitation", "humidity": "humidity", "uv_index": "uv_index",
               "wind_speed": "wind"}


def heat_index_c(t_c: np.ndarray, rh: np.ndarray) -> np.ndarray:
    """NOAA Rothfusz heat index (input/output in °C). Below 27 °C returns the air temperature."""
    t = np.asarray(t_c, dtype=float) * 9 / 5 + 32
    r = np.asarray(rh, dtype=float)
    hi = (-42.379 + 2.04901523 * t + 10.14333127 * r - 0.22475541 * t * r - 6.83783e-3 * t ** 2
          - 5.481717e-2 * r ** 2 + 1.22874e-3 * t ** 2 * r + 8.5282e-4 * t * r ** 2 - 1.99e-6 * t ** 2 * r ** 2)
    hi_c = (hi - 32) * 5 / 9
    return np.where(np.asarray(t_c) >= 27, hi_c, np.asarray(t_c, dtype=float))


def compass(deg: float) -> str:
    dirs = ["N", "NNE", "NE", "ENE", "E", "ESE", "SE", "SSE", "S", "SSW", "SW", "WSW", "W", "WNW", "NW", "NNW"]
    return dirs[int((deg % 360) / 22.5 + 0.5) % 16]


def evaluate_hazards(fc: pd.DataFrame) -> list[dict]:
    """fc: public forecast indexed by target_time (next 24 h)."""
    if fc.empty:
        return []
    series = {
        "aqi": fc["aqi"], "temperature": fc["temperature"], "precipitation": fc["precipitation"],
        "rain_probability": fc["rain_probability"], "humidity": fc["humidity"], "uv_index": fc["uv_index"],
        "wind_speed": fc["wind_speed"],
        "heat_index": pd.Series(heat_index_c(fc["temperature"], fc["humidity"]), index=fc.index),
        "precipitation_24h": pd.Series(fc["precipitation"].sum(), index=fc.index),
    }
    best: dict[str, dict] = {}
    for var, op, thr, level, aud, label in RULES:
        s = series[var]
        hit = s > thr if op == ">" else (s >= thr if op == ">=" else s <= thr)
        if not hit.any():
            continue
        metric = RULE_METRIC[var]
        key = f"{metric}:{var}:{'low' if op == '<=' else 'high'}"
        peak_time = (s[hit].idxmin() if op == "<=" else s[hit].idxmax())
        hz = {
            "hazard_key": f"{key}:{level}", "metric": metric, "variable": var, "level": level,
            "label": label, "threshold": float(thr), "comparison": op,
            "peak_value": float(s[peak_time]), "peak_time": str(peak_time),
            "start_time": str(hit[hit].index.min()), "end_time": str(hit[hit].index.max()),
            "hours": int(hit.sum()), "audiences": list(aud),
        }
        if metric == "wind":
            hz["direction"] = compass(float(fc.loc[peak_time, "wind_dir"]))
        if key not in best or LEVEL_RANK[level] > LEVEL_RANK[best[key]["level"]]:
            best[key] = hz
    return sorted(best.values(), key=lambda h: -LEVEL_RANK[h["level"]])

"""US EPA AQI from pollutant concentrations (2024 PM2.5 breakpoints)."""
from __future__ import annotations

import math

# (C_lo, C_hi, I_lo, I_hi)
PM25_BP = [
    (0.0, 9.0, 0, 50), (9.0, 35.4, 51, 100), (35.4, 55.4, 101, 150),
    (55.4, 125.4, 151, 200), (125.4, 225.4, 201, 300), (225.4, 325.4, 301, 500),
]
PM10_BP = [
    (0, 54, 0, 50), (54, 154, 51, 100), (154, 254, 101, 150),
    (254, 354, 151, 200), (354, 424, 201, 300), (424, 604, 301, 500),
]


def _sub_index(conc: float | None, table) -> float | None:
    if conc is None or (isinstance(conc, float) and math.isnan(conc)) or conc < 0:
        return None
    for c_lo, c_hi, i_lo, i_hi in table:
        if conc <= c_hi:
            return i_lo + (i_hi - i_lo) * (conc - c_lo) / (c_hi - c_lo)
    return 500.0


def us_aqi(pm25: float | None, pm10: float | None) -> float | None:
    """AQI = max of the PM2.5 and PM10 sub-indices (None if neither is known)."""
    subs = [s for s in (_sub_index(pm25, PM25_BP), _sub_index(pm10, PM10_BP)) if s is not None]
    return round(max(subs), 1) if subs else None


AQI_CATEGORIES = [
    (50, "Good"), (100, "Moderate"), (150, "Unhealthy for Sensitive Groups"),
    (200, "Unhealthy"), (300, "Very Unhealthy"), (10_000, "Hazardous"),
]


def aqi_category(aqi: float) -> str:
    for upper, name in AQI_CATEGORIES:
        if aqi <= upper:
            return name
    return "Hazardous"

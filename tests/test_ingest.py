"""Hourly ingestion keeps AQI on one source when runs are missed."""
import types

import numpy as np
import pandas as pd
import pytest

from agentweather import config, ingest, sources

NOW = pd.Timestamp("2026-12-20 10:00")


def frame(idx, aqi, weather=True):
    df = pd.DataFrame(np.nan, index=pd.DatetimeIndex(idx, name="timestamp"), columns=config.OBS_COLUMNS)
    df[ingest.AIR_COLS] = float(aqi)
    if weather:
        df[[c for c in config.OBS_COLUMNS if c not in ingest.AIR_COLS]] = 5.0
    return df


@pytest.fixture
def run(monkeypatch):
    """Run hourly() on 20 stored days whose last 5 days came mostly from Open-Meteo."""
    idx = pd.date_range(NOW - pd.Timedelta(days=20), NOW - pd.Timedelta(hours=3), freq="h")
    stored = frame(idx, 250).assign(aqi_source="openweather", weather_source="openmeteo", imputed="")
    gap = stored.index > NOW - pd.Timedelta(days=5)
    stored.loc[gap, ingest.AIR_COLS] = 170.0
    stored.loc[gap, "aqi_source"] = "openmeteo"
    saved = {}

    class Store:
        def read(self, name, since=None, **k):
            df = stored.reset_index()
            return df[df["timestamp"] >= since].reset_index(drop=True)

        def insert(self, name, df, wait=True):
            saved[name] = df
    monkeypatch.setattr(ingest, "get_store", lambda: Store())
    monkeypatch.setattr(sources, "utc_now_hour", lambda: NOW)
    empty = lambda *a: sources._hourly_frame([])  # noqa: E731
    monkeypatch.setattr(sources, "aqicn_current", empty)
    monkeypatch.setattr(sources, "openweather_current", empty)
    monkeypatch.setattr(sources, "openweather_air_current", lambda: frame([NOW], 260, weather=False))
    monkeypatch.setattr(sources, "openmeteo", lambda a, b: frame(pd.date_range(a, NOW, freq="h"), 171))

    def go(recent):
        monkeypatch.setattr(sources, "openweather_air_recent", recent)
        ingest.hourly()
        return saved["weather_observations"].set_index("timestamp")
    return go


def test_missed_hours_use_openweather_history(run):
    out = run(lambda start: frame(pd.date_range(start, NOW, freq="h"), 255, weather=False))
    assert set(out["aqi_source"]) == {"openweather"}
    assert set(out["aqi"]) == {250.0, 255.0, 260.0}  # kept, repaired, current hour
    assert (out["pm25"] >= 250).all() and (out["temperature"] == 5.0).all()
    assert out.index.min() <= NOW - pd.Timedelta(days=5)  # the repaired hours are saved, not just used


def test_open_meteo_still_covers_an_openweather_outage(run):
    out = run(lambda start: sources._hourly_frame([]))
    recent = out[out.index > NOW - pd.Timedelta(days=5)]
    assert set(recent["aqi_source"]) == {"openmeteo", "openweather"}  # only the current hour is OpenWeather
    assert out["aqi"].notna().all()


def test_better_stored_values_are_never_replaced():
    idx = pd.date_range(NOW, periods=2, freq="h")
    stored = frame(idx, 250).assign(aqi_source=["aqicn", "openweather"])
    fresh = frame(idx, 100).assign(aqi_source=["openweather", "openmeteo"])
    assert (ingest._prefer_better_air(stored, fresh)["aqi"] == 250).all()


def test_recent_air_survives_failing_days_without_leaking_the_key(monkeypatch, caplog):
    monkeypatch.setattr(config, "OPENWEATHER_API_KEY", "SECRET")
    monkeypatch.setattr(sources, "utc_now_hour", lambda: NOW)

    def get(url, params, timeout):
        assert url.startswith("https://") and max(timeout) <= 20
        if params["start"] == int(pd.Timestamp("2026-12-19", tz="UTC").timestamp()):
            raise ConnectionError("https://x?appid=SECRET")
        items = [{"dt": params["start"] + 3600 * h, "components": {"pm2_5": 80, "pm10": 90}} for h in range(24)]
        return types.SimpleNamespace(status_code=200, json=lambda: {"list": items})
    monkeypatch.setattr(sources.requests, "get", get)
    out = sources.openweather_air_recent(NOW - pd.Timedelta(days=2))
    days = {str(d) for d in out.index.date}
    assert days == {"2026-12-18", "2026-12-20"} and out.index.max() == NOW
    assert out["aqi"].notna().all() and "SECRET" not in caplog.text

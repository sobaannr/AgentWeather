"""Hourly ingestion keeps AQI and weather on one source each when runs are missed or an API is down."""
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
    stored = frame(idx, 250).assign(aqi_source=["aqicn", "openweather"], weather_source="openmeteo")
    fresh = frame(idx, 100).assign(aqi_source=["openweather", "openmeteo"], weather_source="openweather")
    fresh["temperature"] = 9.0
    out = ingest._prefer_better_source(stored, fresh)
    assert (out["aqi"] == 250).all() and (out["temperature"] == 5.0).all()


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


@pytest.fixture
def run_weather(monkeypatch):
    """Run hourly() on 25 stored days in which some hours came from OpenWeather (9.0 instead of 5.0)."""
    def go(openmeteo_works, fallback_hours):
        idx = pd.date_range(NOW - pd.Timedelta(days=25), NOW - pd.Timedelta(hours=2), freq="h")
        stored = frame(idx, 250).assign(aqi_source="openweather", weather_source="openmeteo", imputed="")
        stored.loc[fallback_hours, ingest.WEATHER_COLS] = 9.0
        stored.loc[fallback_hours, "weather_source"] = "openweather"
        saved, asked = {}, []

        class Store:
            def read(self, name, since=None, **k):
                df = stored.reset_index()
                return df[df["timestamp"] >= since].reset_index(drop=True)

            def insert(self, name, df, wait=True):
                saved[name] = df.set_index("timestamp")

        def recent_air(start):
            asked.append(start)
            return sources._hourly_frame([])
        monkeypatch.setattr(ingest, "get_store", lambda: Store())
        monkeypatch.setattr(sources, "utc_now_hour", lambda: NOW)
        monkeypatch.setattr(sources, "aqicn_current", lambda: sources._hourly_frame([]))
        monkeypatch.setattr(sources, "openweather_current", lambda: frame([NOW], 260) + 4)
        monkeypatch.setattr(sources, "openweather_air_current", lambda: frame([NOW], 260, weather=False))
        monkeypatch.setattr(sources, "openweather_air_recent", recent_air)
        monkeypatch.setattr(sources, "openmeteo", lambda a, b: frame(pd.date_range(a, NOW, freq="h"), 171)
                            if openmeteo_works else sources._hourly_frame([]))
        ingest.hourly()
        return saved["weather_observations"], saved["weather_features"], asked
    return go


def test_weather_saved_from_the_fallback_is_replaced(run_weather):
    old = [NOW - pd.Timedelta(days=14, hours=3), NOW - pd.Timedelta(days=1)]
    obs, feats, asked = run_weather(True, old)
    assert (obs["temperature"] == 5.0).all() and (obs["humidity"] == 5.0).all()
    assert set(obs["weather_source"]) == {"openmeteo"}
    assert (obs["aqi"].drop([NOW, NOW - pd.Timedelta(hours=1)]) == 250).all()  # stored AQI is left alone
    assert obs.index.max() == NOW and old[0] in obs.index
    assert old[0] - pd.Timedelta(hours=24) in feats.index  # the row whose 24 h target was that hour
    assert asked == [NOW - pd.Timedelta(days=7)]  # the slow air history is not asked for more days


def test_weather_falls_back_to_openweather_and_keeps_stored_hours(run_weather):
    old = [NOW - pd.Timedelta(days=1)]
    obs, _, _ = run_weather(False, old)
    assert obs.loc[NOW, "weather_source"] == "openweather" and obs.loc[NOW, "temperature"] == 9.0
    assert obs.loc[old[0], "temperature"] == 9.0 and obs.loc[NOW - pd.Timedelta(days=2), "temperature"] == 5.0
    assert obs[config.OBS_COLUMNS].notna().all().all()


def test_a_normal_run_still_covers_seven_days(run_weather):
    obs, _, _ = run_weather(True, [])
    assert obs.index.min() == NOW - pd.Timedelta(days=6)

import numpy as np
import pandas as pd
import pytest

from agentweather import config
from agentweather.agents.rules import evaluate_hazards, heat_index_c
from agentweather.aqi import us_aqi
from agentweather.features import build_features
from agentweather.fusion import fuse, impute


def synthetic_obs(hours=24 * 40, seed=0):
    rng = np.random.default_rng(seed)
    idx = pd.date_range("2025-01-01", periods=hours, freq="h", name="timestamp")
    h = idx.hour.to_numpy()
    df = pd.DataFrame(index=idx)
    df["temperature"] = 20 + 8 * np.sin(2 * np.pi * (h - 9) / 24) + rng.normal(0, 1, hours)
    df["humidity"] = np.clip(60 - 20 * np.sin(2 * np.pi * (h - 9) / 24) + rng.normal(0, 5, hours), 5, 100)
    df["aqi"] = 120 + 30 * np.cos(2 * np.pi * h / 24) + rng.normal(0, 10, hours)
    df["pm25"] = df["aqi"] / 3
    df["pm10"] = df["aqi"] / 2
    for c in ("no2", "o3", "co", "so2"):
        df[c] = rng.uniform(1, 50, hours)
    df["precipitation"] = np.where(rng.random(hours) < 0.08, rng.exponential(2, hours), 0.0)
    df["uv_index"] = np.clip(8 * np.sin(np.pi * (h - 6) / 12), 0, None)
    df["wind_speed"] = np.abs(rng.normal(3, 1.5, hours))
    df["wind_dir"] = rng.uniform(0, 360, hours)
    df["pressure"] = 1005 + rng.normal(0, 2, hours)
    df["cloud_cover"] = rng.uniform(0, 100, hours)
    df["dew_point"] = df["temperature"] - 8
    return df[config.OBS_COLUMNS]


def test_us_aqi():
    assert us_aqi(9.0, None) == 50
    assert us_aqi(35.4, 10) == 100
    assert us_aqi(None, None) is None
    assert us_aqi(500, None) == 500


def test_fusion_priority_and_imputation():
    obs = synthetic_obs(72)
    a = obs.copy()
    b = obs.copy() + 1000  # lower-priority source with obviously different values
    a.loc[a.index[5:8], "temperature"] = np.nan  # primary missing -> filled from fallback
    a.loc[a.index[10:12], "aqi"] = np.nan
    b.loc[b.index[10:12], "aqi"] = np.nan  # missing everywhere -> interpolated
    air = ["aqi", "pm25", "pm10", "no2", "o3", "co", "so2"]
    ow, om = b.copy(), a.copy()  # weather: Open-Meteo first; pollution: OpenWeather first
    ow[air], om[air] = a[air], b[air]
    fused = fuse({"openweather": ow, "openmeteo": om})
    assert (fused["temperature"].iloc[5:8] > 900).all() and (fused["temperature"].iloc[8:] < 900).all()
    assert fused["weather_source"].iloc[5] == "openweather" and fused["weather_source"].iloc[8] == "openmeteo"
    assert (fused["aqi"].drop(fused.index[10:12]) < 900).all() and fused["aqi_source"].iloc[0] == "openweather"
    out = impute(fused.drop(index=fused.index[30]))  # a whole missing hour
    assert out["aqi"].notna().all() and len(out) == 72
    assert "aqi" in out["imputed"].iloc[10]
    assert out["n_imputed"].iloc[30] > 0


def test_targets_are_shifted_24h():
    obs = synthetic_obs(24 * 5)
    f = build_features(obs).set_index("timestamp")
    t0 = f.index[10]
    assert f.loc[t0, "target_temperature"] == pytest.approx(obs.loc[t0 + pd.Timedelta(hours=24), "temperature"])
    assert f["target_temperature"].iloc[-24:].isna().all()  # newest 24 h: forecast only
    assert f["target_temperature"].iloc[:-24].notna().all()


def test_sarimax_vectorised_forecast_matches_statsmodels():
    from statsmodels.tsa.statespace.sarimax import SARIMAX

    from agentweather.models import prepare_frame
    from agentweather.models.sarimax_model import ORDER, SarimaxFamily, fourier_exog

    frame = prepare_frame(build_features(synthetic_obs(24 * 30)))
    fam = SarimaxFamily()
    fam.fit(frame.iloc[: 24 * 25], ["temperature"])
    origin = 24 * 27
    pred = fam.predict(frame, np.array([origin]))["temperature"].iloc[0]
    y = frame["temperature"].to_numpy()[: origin + 1]
    X = fourier_exog(frame.index[: origin + 1]).to_numpy()
    res = SARIMAX(y, exog=X, order=ORDER, trend="n", enforce_stationarity=False,
                  enforce_invertibility=False).filter(fam.params["temperature"].to_numpy())
    future = fourier_exog(frame.index[origin] + pd.to_timedelta(np.arange(1, 25), "h")).to_numpy()
    assert pred == pytest.approx(res.forecast(24, exog=future)[-1], rel=1e-6, abs=1e-6)


def test_hazard_rules():
    idx = pd.date_range("2025-06-01", periods=24, freq="h")
    fc = pd.DataFrame({"aqi": 80.0, "temperature": 30.0, "precipitation": 0.0, "rain_probability": 10.0,
                       "humidity": 50.0, "uv_index": 3.0, "wind_speed": 2.0, "wind_dir": 90.0}, index=idx)
    assert evaluate_hazards(fc) == []
    fc.loc[idx[12], "aqi"] = 180
    fc.loc[idx[13], "uv_index"] = 11.5
    hz = {h["hazard_key"]: h for h in evaluate_hazards(fc)}
    assert set(hz) == {"aqi:aqi:high:warning", "uv_index:uv_index:high:danger"}  # highest level per metric only
    assert heat_index_c(np.array([40.0]), np.array([60.0]))[0] > 50


def test_one_family_per_metric():
    from agentweather.models import CANDIDATES, choose_per_metric

    base = {t: {"rmse": 1.0} for t in config.TARGETS}
    metrics = {"baseline": base,
               "sarimax": {t: {"rmse": 0.9} for t in config.TARGETS},
               "random_forest": {t: {"rmse": 0.8} for t in config.TARGETS},
               "lstm": {t: {"rmse": 0.7} for t in config.TARGETS if t != "wind_dir_cos"}}  # lstm missing a wind target
    metrics["sarimax"]["wind_speed"] = {"rmse": 0.1}
    metric_choice, target_choice, scores = choose_per_metric(metrics)
    assert set(metric_choice) == set(config.METRIC_TARGETS)
    assert metric_choice["aqi"] == "lstm"
    assert metric_choice["wind"] == "sarimax"  # (0.1+0.9+0.9)/3 beats random forest's 0.8; lstm is incomplete
    for metric, targets in config.METRIC_TARGETS.items():  # every target of a metric uses the same family
        assert {target_choice[t] for t in targets} == {metric_choice[metric]}
    assert set(scores["aqi"]) == set(CANDIDATES)


def test_sarimax_gives_rain_probability():
    from agentweather.models import prepare_frame
    from agentweather.models.sarimax_model import SarimaxFamily

    frame = prepare_frame(build_features(synthetic_obs(24 * 30)))
    fam = SarimaxFamily().fit(frame.iloc[: 24 * 25], ["precipitation", "rain"])
    out = fam.predict(frame, np.arange(24 * 26, 24 * 27))
    assert {"precipitation", "rain"} <= set(out.columns)
    assert out["rain"].between(0, 1).all()

    # closed-form 24 h-ahead variance must match statsmodels' own forecast variance
    from scipy.stats import norm
    from statsmodels.tsa.statespace.sarimax import SARIMAX

    from agentweather.models.sarimax_model import ORDER, fourier_exog

    o = 24 * 26
    y = frame["precipitation"].to_numpy()[: o + 1]
    X = fourier_exog(frame.index[: o + 1]).to_numpy()
    res = SARIMAX(y, exog=X, order=ORDER, trend="n", enforce_stationarity=False,
                  enforce_invertibility=False).filter(fam.params["precipitation"].to_numpy())
    f = res.get_forecast(24, exog=fourier_exog(frame.index[o] + pd.to_timedelta(np.arange(1, 25), "h")).to_numpy())
    ref = 1 - norm.cdf((config.RAIN_THRESHOLD_MM - f.predicted_mean[-1]) / np.sqrt(f.var_pred_mean[-1]))
    assert out["rain"].iloc[0] == pytest.approx(ref, abs=1e-6)
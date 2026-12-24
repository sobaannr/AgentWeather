"""Drift Agent.

* Data drift  - Population Stability Index of the last 7 days of live features against the
  training distribution stored with the model (decile bins).  Drift if PSI > PSI_THRESHOLD.
* Model drift - RMSE of the Forecast Ledger's 24 h-ahead forecasts against what was actually
  observed (last 72 h) divided by the model's validation RMSE.  Drift if ratio > MODEL_DRIFT_RATIO.

On drift: log the event, alert the team (GitHub issue / webhook) and trigger an extra
training run (with a cooldown so one episode does not cause a retraining storm).
"""
from __future__ import annotations

import logging
import uuid

import numpy as np
import pandas as pd

from .. import config
from ..store import get_store
from . import notify

log = logging.getLogger(__name__)
LEDGER_TO_TARGET = {"aqi": "aqi", "temperature": "temperature", "precipitation": "precipitation",
                    "humidity": "humidity", "uv_index": "uv_index", "wind_speed": "wind_speed"}


def psi(expected_props, actual: np.ndarray, edges) -> float:
    actual = actual[~np.isnan(actual)]
    if len(actual) == 0:
        return float("nan")
    e = np.asarray(edges, dtype=float).copy()
    e[0], e[-1] = -np.inf, np.inf
    counts, _ = np.histogram(actual, bins=e)
    a = np.clip(counts / counts.sum(), 1e-4, None)
    p = np.clip(np.asarray(expected_props, dtype=float), 1e-4, None)
    return float(np.sum((a - p) * np.log(a / p)))


def data_drift(reference: dict, now: pd.Timestamp) -> list[dict]:
    store = get_store()
    obs = store.read("weather_observations", since=now - pd.Timedelta(hours=config.DRIFT_WINDOW_HOURS))
    month = str(now.tz_localize("UTC").tz_convert(config.TIMEZONE).month)
    seasonal = (reference.get("by_month") or {}).get(month)
    refs, scope = (seasonal, f"training month {month}") if seasonal else (reference.get("overall", reference), "all training data")
    out = []
    for col, ref in refs.items():
        if obs.empty or col not in obs:
            continue
        score = psi(ref["props"], obs[col].to_numpy(dtype=float), ref["edges"])
        out.append({"metric": col, "drift_type": "data", "score": score, "threshold": config.PSI_THRESHOLD,
                    "detail": f"live mean {obs[col].mean():.2f} vs {scope} mean {ref['mean']:.2f} (n={len(obs)})"})
    return out


def model_drift(val_rmse: dict, now: pd.Timestamp) -> list[dict]:
    store = get_store()
    since = now - pd.Timedelta(hours=72)
    ledger = store.read("forecast_ledger", since=since - pd.Timedelta(hours=config.HORIZON))
    obs = store.read("weather_observations", since=since)
    if ledger.empty or obs.empty:
        return []
    ledger = ledger[(ledger["target_time"] >= since) & (ledger["target_time"] <= now)]
    ledger = ledger.sort_values("created_at").drop_duplicates(["feature_time", "metric"], keep="last")
    actual = obs.set_index("timestamp")
    out = []
    for metric, target in LEDGER_TO_TARGET.items():
        sub = ledger[ledger["metric"] == metric]
        if sub.empty or metric not in actual:
            continue
        y = actual[metric].reindex(sub["target_time"]).to_numpy(dtype=float)
        f = sub["forecast"].to_numpy(dtype=float)
        m = ~(np.isnan(y) | np.isnan(f))
        ref = (val_rmse or {}).get(target)
        if m.sum() < 24 or not ref:
            continue
        rmse = float(np.sqrt(np.mean((y[m] - f[m]) ** 2)))
        ratio = rmse / max(ref, 1e-6)
        out.append({"metric": metric, "drift_type": "model", "score": ratio, "threshold": config.MODEL_DRIFT_RATIO,
                    "detail": f"recent RMSE {rmse:.3f} vs validation RMSE {ref:.3f} over {int(m.sum())} forecasts"})
    return out


def _recent_action(now: pd.Timestamp, needle: str, hours: float) -> bool:
    log_df = get_store().read("drift_log", since=now - pd.Timedelta(hours=hours), strict=True)
    return (not log_df.empty) and log_df["action"].astype(str).str.contains(needle, regex=False).any()


def _recent_retrain(now: pd.Timestamp, trained_at: str | None) -> bool:
    if trained_at and now - pd.Timestamp(trained_at) < pd.Timedelta(hours=config.RETRAIN_COOLDOWN_HOURS):
        return True
    return (_recent_action(now, "retrain_triggered", config.RETRAIN_COOLDOWN_HOURS)
            or notify.training_run_since(config.RETRAIN_COOLDOWN_HOURS))


def run(state: dict) -> dict:
    now = state["now"]
    meta = state.get("model_meta") or {}
    checks = data_drift(state.get("reference") or {}, now) + model_drift(meta.get("val_rmse") or {}, now)
    drifted = [c for c in checks if not np.isnan(c["score"]) and c["score"] > c["threshold"]]
    # Retraining policy: any model drift, or data drift on at least two features at once
    # (a single noisy feature crossing the PSI threshold is logged and reported, but does not retrain).
    n_data = sum(c["drift_type"] == "data" for c in drifted)
    n_model = sum(c["drift_type"] == "model" for c in drifted)
    severe = n_model > 0 or n_data >= 2

    action = "none"
    retrain = False
    if drifted:
        lines = "\n".join(f"- **{c['drift_type']} drift** on `{c['metric']}`: score {c['score']:.3f} > "
                          f"{c['threshold']} ({c['detail']})" for c in drifted)
        if _recent_action(now, "alerted_team", config.ALERT_COOLDOWN_HOURS):
            action = "team_already_alerted"  # one notification per cooldown window, not every hour
        else:
            channels = notify.alert_team(f"[AgentWeather] Drift detected in {config.CITY}",
                                         f"Run `{state['run_id']}` at {now} UTC\n\n{lines}")
            action = "alerted_team(" + ",".join(channels or ["log_only"]) + ")"
        if not severe:
            action += "+below_retrain_policy"
        elif _recent_retrain(now, meta.get("trained_at")):
            action += "+retrain_skipped_cooldown"
        else:
            retrain = notify.trigger_training("drift: " + ", ".join(f"{c['drift_type']}:{c['metric']}" for c in drifted))
            action += "+retrain_triggered" if retrain else "+retrain_requested"
    events = []
    for c in checks:
        is_drift = c in drifted
        events.append({"event_id": uuid.uuid4().hex, "run_id": state["run_id"], "timestamp": now,
                       "metric": c["metric"], "drift_type": c["drift_type"], "score": c["score"],
                       "threshold": c["threshold"], "drift_detected": float(is_drift),
                       "action": action if is_drift else "none", "detail": c["detail"]})
    return {"drift_events": events, "drift_detected": bool(drifted), "retrain_triggered": retrain}

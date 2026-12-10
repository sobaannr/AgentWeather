"""Forecast Agent: latest features + production model -> 24 h forecast for every metric,
written to the Forecast Ledger (feature store) and handed to the other agents."""
from __future__ import annotations

import logging

import numpy as np
import pandas as pd

from .. import config
from ..models import prepare_frame, to_public
from ..store import get_store
from ..training import load_production_bundle

log = logging.getLogger(__name__)
PUBLIC_TO_TARGET = {"aqi": "aqi", "temperature": "temperature", "precipitation": "precipitation",
                    "rain_probability": "rain", "humidity": "humidity", "uv_index": "uv_index",
                    "wind_speed": "wind_speed", "wind_dir": "wind_dir_sin"}


def run(state: dict) -> dict:
    store = get_store()
    loaded = load_production_bundle()
    if loaded is None:
        raise RuntimeError("No model in the registry yet - the training pipeline must run first")
    bundle, reg = loaded
    feats = store.read("weather_features", since=state["now"] - pd.Timedelta(days=10))
    if feats.empty:
        raise RuntimeError("No recent features in the feature store")
    frame = prepare_frame(feats)
    rows = np.arange(max(0, len(frame) - config.HORIZON), len(frame))  # newest 24 rows: no target yet
    public = to_public(bundle.predict(frame, rows))
    public.index = public.index + pd.Timedelta(hours=config.HORIZON)  # feature time -> target time
    public.index.name = "target_time"

    ledger = public.reset_index().melt(id_vars="target_time", var_name="metric", value_name="forecast")
    ledger["feature_time"] = ledger["target_time"] - pd.Timedelta(hours=config.HORIZON)
    ledger["run_id"] = state["run_id"]
    ledger["created_at"] = state["started_at"]
    ledger["model"] = ledger["metric"].map(lambda m: bundle.choice.get(PUBLIC_TO_TARGET[m], "baseline"))
    ledger["model_version"] = float(reg.get("version") or 0)
    ledger["horizon_h"] = float(config.HORIZON)
    store.insert("forecast_ledger", ledger)

    latest = frame.iloc[-1]
    current = {k: float(latest[k]) for k in ("aqi", "temperature", "precipitation", "humidity", "uv_index",
                                             "wind_speed", "pm25") if k in latest}
    current["wind_dir"] = float((np.rad2deg(np.arctan2(latest["wind_dir_sin"], latest["wind_dir_cos"])) + 360) % 360)
    current["observed_at"] = str(frame.index[-1])
    fc_records = public.reset_index().assign(target_time=lambda d: d["target_time"].astype(str)).to_dict("records")
    return {"forecast": fc_records, "current": current, "model_version": reg.get("version"),
            "model_meta": {k: bundle.meta.get(k) for k in ("val_rmse", "baseline_rmse", "trained_at",
                                                           "relative_rmse", "choice")},
            "reference": bundle.meta.get("reference", {})}

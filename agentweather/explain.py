"""SHAP explanations for the tabular models (global importance + local, latest-row)."""
from __future__ import annotations

import logging

import numpy as np
import pandas as pd

from . import config

log = logging.getLogger(__name__)


def shap_records(bundle_families: dict, choice: dict, frame: pd.DataFrame, val_rows: np.ndarray,
                 run_id: str, trained_at: pd.Timestamp, top: int = 15) -> pd.DataFrame:
    """SHAP for the Random Forest of every target (TreeExplainer). When another family was selected
    for the metric, the Random Forest acts as an interpretable surrogate (``model`` says which).
    Returns long-format rows for the ``shap_importance`` feature group."""
    import shap

    rf = bundle_families.get("random_forest")
    rng = np.random.default_rng(0)
    sample = np.sort(rng.choice(val_rows, size=min(200, len(val_rows)), replace=False))
    latest = np.array([len(frame) - 1])
    recs = []
    for t in config.TARGETS:
        fam = rf
        if fam is None or t not in fam.models:
            continue
        label = "random_forest" if choice.get(t) == "random_forest" else f"random_forest (surrogate for {choice.get(t)})"
        model = fam.models[t]
        cols = fam.feature_cols
        Xs = pd.DataFrame(np.nan_to_num(frame[cols].to_numpy(dtype=float)[sample]), columns=cols)
        Xl = pd.DataFrame(np.nan_to_num(frame[cols].to_numpy(dtype=float)[latest]), columns=cols)
        try:
            expl = shap.TreeExplainer(model)
            sv, lv = expl.shap_values(Xs, check_additivity=False), expl.shap_values(Xl, check_additivity=False)
            sv, lv = _positive_class(sv), _positive_class(lv)
        except Exception as e:  # noqa: BLE001
            log.warning("SHAP failed for %s: %s", t, e)
            continue
        glob = pd.Series(np.abs(sv).mean(axis=0), index=cols).sort_values(ascending=False).head(top)
        for f, v in glob.items():
            recs.append({"training_run_id": run_id, "target": t, "feature": f, "kind": "global",
                         "value": float(v), "feature_value": np.nan, "model": label, "trained_at": trained_at})
        loc = pd.Series(lv.reshape(-1), index=cols)
        for f in loc.abs().sort_values(ascending=False).head(top).index:
            recs.append({"training_run_id": run_id, "target": t, "feature": f, "kind": "local",
                         "value": float(loc[f]), "feature_value": float(Xl[f].iloc[0]), "model": label,
                         "trained_at": trained_at})
    return pd.DataFrame(recs)


def _positive_class(v):
    """Classifier SHAP output -> values for class 1, as a 2-D array."""
    if isinstance(v, list):
        v = v[1]
    v = np.asarray(v)
    if v.ndim == 3:
        v = v[:, :, 1]
    return v

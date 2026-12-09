"""Model families, evaluation, selection and the deployable forecast bundle."""
from __future__ import annotations

import logging

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier, RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

from .. import config
from ..features import TARGET_PREFIX, feature_columns
from .lstm_model import LSTMFamily
from .sarimax_model import SarimaxFamily

log = logging.getLogger(__name__)
TARGETS = list(config.TARGETS)


# =========================================================================== data
def prepare_frame(feats: pd.DataFrame) -> pd.DataFrame:
    """Feature-group rows -> contiguous hourly frame indexed by timestamp."""
    df = feats.drop(columns=["updated_at"], errors="ignore").sort_values("timestamp")
    df = df.drop_duplicates("timestamp", keep="last").set_index("timestamp")
    df = df.asfreq("h")
    fcols = [c for c in df.columns if c != "city" and not c.startswith(TARGET_PREFIX)]
    df[fcols] = df[fcols].ffill()
    return df.copy()


def time_split(frame: pd.DataFrame, val_days: int = config.VALIDATION_DAYS):
    """Time-based split. Train rows are those whose *target time* falls before validation starts."""
    has_target = frame[[TARGET_PREFIX + t for t in TARGETS]].notna().all(axis=1)
    labelled = frame.index[has_target]
    val_start = labelled.max() - pd.Timedelta(days=val_days)
    warm = frame.index.min() + pd.Timedelta(hours=24)  # lag/rolling warm-up rows
    train_mask = has_target & (frame.index >= warm) & (frame.index + pd.Timedelta(hours=config.HORIZON) < val_start)
    val_mask = has_target & (frame.index >= val_start)
    return np.where(train_mask)[0], np.where(val_mask)[0], val_start


# ======================================================================= families
class BaselineFamily:
    """Naive persistence: forecast for t+24 is the value observed 24 hours earlier (at t)."""
    name = "baseline"

    def fit(self, frame, targets):
        self.targets = targets
        return self

    def predict(self, frame, rows):
        return pd.DataFrame({t: frame[config.TARGETS[t]].to_numpy()[rows] for t in self.targets},
                            index=frame.index[rows])


class _TabularFamily:
    name = "tabular"

    def _make(self, target):  # pragma: no cover - abstract
        raise NotImplementedError

    def fit(self, frame, targets, rows):
        self.feature_cols = feature_columns(frame.reset_index())
        X = np.nan_to_num(frame[self.feature_cols].to_numpy(dtype=float)[rows])
        self.models = {}
        self.residual = True  # stored on the instance so older pickled bundles keep their own behaviour
        for t in targets:
            y = frame[TARGET_PREFIX + t].to_numpy(dtype=float)[rows]
            m = self._make(t)
            if t in config.CLASSIFICATION_TARGETS:
                m.fit(X, y.astype(int))
            else:
                # residual learning: predict the 24 h change relative to persistence. Trees cannot
                # extrapolate levels across seasons, but changes are far more stationary.
                m.fit(X, y - frame[config.TARGETS[t]].to_numpy(dtype=float)[rows])
            self.models[t] = m
        return self

    def predict(self, frame, rows):
        X = np.nan_to_num(frame[self.feature_cols].to_numpy(dtype=float)[rows])
        out = {}
        for t, m in self.models.items():
            if t in config.CLASSIFICATION_TARGETS:
                out[t] = m.predict_proba(X)[:, 1]
            elif getattr(self, "residual", False):
                out[t] = frame[config.TARGETS[t]].to_numpy(dtype=float)[rows] + m.predict(X)
            else:
                out[t] = m.predict(X)
        return pd.DataFrame(out, index=frame.index[rows])



class RandomForestFamily(_TabularFamily):
    """Classical ensemble model (Random Forest regressor / classifier)."""
    name = "random_forest"

    def _make(self, target):
        kw = dict(n_estimators=150, max_depth=14, min_samples_leaf=3, max_features=0.4, n_jobs=-1, random_state=42)
        return RandomForestClassifier(**kw) if target in config.CLASSIFICATION_TARGETS else RandomForestRegressor(**kw)


FAMILIES = {"baseline": BaselineFamily, "sarimax": SarimaxFamily, "random_forest": RandomForestFamily,
            "lstm": LSTMFamily}
# The three candidate families trained for every metric (the baseline is only a reference).
CANDIDATES = ["sarimax", "random_forest", "lstm"]
FAMILY_TYPE = {"sarimax": "statistical", "random_forest": "classical ML", "lstm": "deep learning",
               "baseline": "naive reference"}


def fit_family(name: str, frame: pd.DataFrame, train_rows: np.ndarray):
    fam = FAMILIES[name]()
    if name == "random_forest":
        return fam.fit(frame, TARGETS, train_rows)
    if name == "baseline":
        return fam.fit(frame, TARGETS)
    # sequence/statistical models train on the contiguous history up to the end of training
    end = train_rows.max() + 1
    return fam.fit(frame.iloc[:end], TARGETS)


# ===================================================================== evaluation
def score(y_true, y_pred) -> dict:
    m = ~(np.isnan(y_true) | np.isnan(y_pred))
    if m.sum() < 2:
        return {"rmse": np.nan, "mae": np.nan, "r2": np.nan, "n": int(m.sum())}
    yt, yp = y_true[m], y_pred[m]
    return {"rmse": float(np.sqrt(mean_squared_error(yt, yp))), "mae": float(mean_absolute_error(yt, yp)),
            "r2": float(r2_score(yt, yp)), "n": int(m.sum())}


def evaluate(pred: pd.DataFrame, frame: pd.DataFrame, rows: np.ndarray) -> dict:
    res = {}
    for t in pred.columns:
        res[t] = score(frame[TARGET_PREFIX + t].to_numpy()[rows].astype(float), pred[t].to_numpy().astype(float))
    return res


def choose_per_metric(metrics: dict) -> tuple[dict, dict, dict]:
    """Pick ONE family per public metric among the three candidates.

    Score of a family for a metric = mean over that metric's targets of RMSE / baseline RMSE
    (so mm and probability, or speed and direction, are comparable). Returns
    (metric -> family, target -> family, metric -> {family: score})."""
    base = metrics.get("baseline", {})
    metric_choice, target_choice, scores = {}, {}, {}
    for metric, targets in config.METRIC_TARGETS.items():
        scores[metric] = {}
        for fam in CANDIDATES:
            ratios = []
            for t in targets:
                r = metrics.get(fam, {}).get(t, {}).get("rmse", np.nan)
                b = base.get(t, {}).get("rmse", np.nan)
                ratios.append(r / b if b and not np.isnan(b) and b > 0 else r)
            scores[metric][fam] = float(np.mean(ratios)) if not np.isnan(ratios).any() else float("inf")
        best = min(scores[metric], key=scores[metric].get)
        metric_choice[metric] = best
        for t in targets:
            target_choice[t] = best
    return metric_choice, target_choice, scores


def wind_direction_error(sin_pred, cos_pred, sin_true, cos_true) -> float:
    """Mean absolute circular error in degrees."""
    a = np.rad2deg(np.arctan2(sin_pred, cos_pred))
    b = np.rad2deg(np.arctan2(sin_true, cos_true))
    d = np.abs((a - b + 180) % 360 - 180)
    return float(np.nanmean(d))


# ========================================================================= bundle
class ForecastBundle:
    """Per-target choice of model family + the fitted families. This is what gets registered."""

    def __init__(self, families: dict, choice: dict[str, str], val_metrics: dict, meta: dict):
        self.families = {k: v for k, v in families.items() if k in set(choice.values())}
        self.choice, self.val_metrics, self.meta = choice, val_metrics, meta

    def predict(self, frame: pd.DataFrame, rows: np.ndarray) -> pd.DataFrame:
        preds = {name: fam.predict(frame, rows) for name, fam in self.families.items()}
        out = pd.DataFrame(index=frame.index[rows])
        for t, name in self.choice.items():
            col = preds[name][t] if t in preds[name] else preds.get("baseline", pd.DataFrame()).get(t)
            out[t] = pd.to_numeric(col, errors="coerce").to_numpy()
        # fall back to persistence wherever a model could not produce a value
        base = BaselineFamily().fit(frame, TARGETS).predict(frame, rows)
        out = out.fillna(base)
        out["rain"] = out["rain"].clip(0, 1)
        for c in ("precipitation", "uv_index", "wind_speed", "aqi"):
            out[c] = out[c].clip(lower=0)
        out["humidity"] = out["humidity"].clip(0, 100)
        return out


def relative_score(metrics_by_target: dict, baseline_by_target: dict) -> float:
    """Mean of RMSE / baseline RMSE over targets (lower is better; < 1 beats persistence)."""
    ratios = []
    for t in TARGETS:
        r, b = metrics_by_target.get(t, {}).get("rmse"), baseline_by_target.get(t, {}).get("rmse")
        if r is not None and b and not np.isnan(r) and not np.isnan(b) and b > 0:
            ratios.append(r / b)
    return float(np.mean(ratios)) if ratios else float("inf")


def to_public(pred: pd.DataFrame) -> pd.DataFrame:
    """Model targets -> the six public metrics (+ rain probability and wind direction)."""
    out = pd.DataFrame(index=pred.index)
    out["aqi"] = pred["aqi"]
    out["temperature"] = pred["temperature"]
    out["precipitation"] = pred["precipitation"]
    out["rain_probability"] = pred["rain"] * 100
    out["humidity"] = pred["humidity"]
    out["uv_index"] = pred["uv_index"]
    out["wind_speed"] = pred["wind_speed"]
    out["wind_dir"] = (np.rad2deg(np.arctan2(pred["wind_dir_sin"], pred["wind_dir_cos"])) + 360) % 360
    return out

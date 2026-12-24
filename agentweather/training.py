"""Training pipeline: fetch features+targets from the feature store, train every model family,
compare against the naive baseline, deploy one family per metric (of SARIMAX / Random Forest / LSTM), and promote the bundle
to the Model Registry only if it beats the current production bundle on the same validation set."""
from __future__ import annotations

import json
import logging
import tempfile
import uuid
from datetime import datetime, timezone
from functools import lru_cache
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

from . import config
from .explain import shap_records
from .features import TARGET_PREFIX
from .models import (CANDIDATES, FAMILIES, FAMILY_TYPE, TARGETS, ForecastBundle, choose_per_metric, evaluate,
                     fit_family, prepare_frame,
                     relative_score, time_split, wind_direction_error)
from .store import get_store

log = logging.getLogger(__name__)
DRIFT_COLUMNS = ["aqi", "pm25", "temperature", "humidity", "precipitation", "uv_index", "wind_speed", "pressure"]


def _deciles(x: np.ndarray) -> dict:
    x = x[~np.isnan(x)]
    edges = np.unique(np.quantile(x, np.linspace(0, 1, 11)))
    if len(edges) < 3:
        edges = np.array([x.min() - 1e-9, np.median(x), x.max() + 1e-9])
    counts, _ = np.histogram(x, bins=edges)
    return {"edges": edges.tolist(), "props": (counts / max(1, counts.sum())).tolist(),
            "mean": float(x.mean()), "std": float(x.std()), "n": int(len(x))}


def reference_stats(frame: pd.DataFrame, rows: np.ndarray) -> dict:
    """Decile bins of the training data for PSI data-drift checks: overall and per calendar month
    (live weeks are compared with the same season, otherwise seasonality alone looks like drift)."""
    months = frame["month"].to_numpy()[rows]
    ref = {"overall": {}, "by_month": {}}
    for c in DRIFT_COLUMNS:
        x = frame[c].to_numpy(dtype=float)[rows]
        ref["overall"][c] = _deciles(x)
        for m in np.unique(months):
            sel = x[months == m]
            if (~np.isnan(sel)).sum() >= 7 * 24:
                ref["by_month"].setdefault(str(int(m)), {})[c] = _deciles(sel)
    return ref


def _load_bundle_from(path: Path) -> ForecastBundle:
    return joblib.load(Path(path) / "bundle.joblib")


@lru_cache(maxsize=1)
def load_production_bundle() -> tuple[ForecastBundle, dict] | None:
    got = get_store().latest_model()
    if got is None:
        return None
    path, reg = got
    bundle = _load_bundle_from(path)
    return bundle, reg


def hours_since_training() -> float | None:
    """Age of the newest training run (promoted or not), or None when there has been none."""
    runs = get_store().read("model_metrics", since=pd.Timestamp.now("UTC").tz_localize(None) - pd.Timedelta(days=7),
                            strict=True)
    if runs.empty:
        return None
    return (pd.Timestamp.now("UTC").tz_localize(None) - runs["trained_at"].max()).total_seconds() / 3600


def run_training(reason: str = "scheduled") -> dict:
    store = get_store()
    run_id = f"train-{datetime.now(timezone.utc):%Y%m%dT%H%M%S}-{uuid.uuid4().hex[:6]}"
    trained_at = pd.Timestamp(datetime.now(timezone.utc)).tz_localize(None)
    feats = store.read("weather_features", strict=True)
    if feats.empty:
        raise RuntimeError("No features in the feature store - run the feature pipeline first")
    frame = prepare_frame(feats)
    train_rows, val_rows, val_start = time_split(frame)
    log.info("Training rows=%d validation rows=%d (validation starts %s)", len(train_rows), len(val_rows), val_start)
    if len(train_rows) < 24 * 7 or len(val_rows) < 24:
        raise RuntimeError("Not enough labelled history to train")

    families, metrics = {}, {}
    for name in FAMILIES:
        try:
            fam = fit_family(name, frame, train_rows)
            pred = fam.predict(frame, val_rows)
            families[name], metrics[name] = fam, evaluate(pred, frame, val_rows)
            if {"wind_dir_sin", "wind_dir_cos"} <= set(pred.columns):
                metrics[name]["wind_dir_deg"] = {"mae": wind_direction_error(
                    pred["wind_dir_sin"].to_numpy(float), pred["wind_dir_cos"].to_numpy(float),
                    frame[TARGET_PREFIX + "wind_dir_sin"].to_numpy(float)[val_rows],
                    frame[TARGET_PREFIX + "wind_dir_cos"].to_numpy(float)[val_rows])}
            log.info("%s: %s", name, {t: round(m.get("rmse", np.nan), 3) for t, m in metrics[name].items() if "rmse" in m})
        except Exception as e:  # noqa: BLE001
            log.exception("Model family %s failed: %s", name, e)

    # one family per metric, chosen among the three candidates (statistical / classical ML / deep learning)
    metric_choice, choice, metric_scores = choose_per_metric(metrics)
    for metric, fam in metric_choice.items():
        log.info("%-13s -> %-13s scores (RMSE / baseline): %s", metric, fam,
                 {f: round(s, 3) for f, s in metric_scores[metric].items()})
    selected = {t: metrics.get(choice[t], {}).get(t, metrics["baseline"][t]) for t in TARGETS}
    new_score = relative_score(selected, metrics["baseline"])

    # ---------- compare with the current production model on the SAME validation window
    old_score, old_version = None, None
    current = load_production_bundle()
    if current is not None:
        try:
            old_bundle, reg = current
            old_version = reg.get("version")
            old_metrics = evaluate(old_bundle.predict(frame, val_rows), frame, val_rows)
            old_score = relative_score(old_metrics, metrics["baseline"])
        except Exception as e:  # noqa: BLE001
            log.warning("Could not evaluate current production model (%s) - it will be replaced", e)
    promote = old_score is None or new_score < old_score
    log.info("New bundle score %.4f vs production %s -> promote=%s", new_score, old_score, promote)

    meta = {
        "training_run_id": run_id, "trained_at": str(trained_at), "reason": reason,
        "val_start": str(val_start), "train_rows": int(len(train_rows)), "val_rows": int(len(val_rows)),
        "relative_rmse": new_score, "choice": choice, "metric_choice": metric_choice,
        "metric_scores": metric_scores,
        "val_rmse": {t: selected[t]["rmse"] for t in TARGETS},
        "val_mae": {t: selected[t]["mae"] for t in TARGETS},
        "baseline_rmse": {t: metrics["baseline"][t]["rmse"] for t in TARGETS},
        "reference": reference_stats(frame, train_rows),
        "city": config.CITY,
    }
    bundle = ForecastBundle(families, choice, selected, meta)
    version = None
    if promote:
        with tempfile.TemporaryDirectory() as d:
            joblib.dump(bundle, Path(d) / "bundle.joblib", compress=3)
            (Path(d) / "metadata.json").write_text(json.dumps(meta, indent=2, default=str))
            reg_metrics = {"relative_rmse": new_score, **{f"rmse_{t}": selected[t]["rmse"] for t in TARGETS}}
            version = store.save_model(Path(d), reg_metrics,
                                       f"AgentWeather bundle ({config.CITY}); model per metric={json.dumps(metric_choice)}")
        load_production_bundle.cache_clear()

    # ---------- log metrics for every family + explanations
    rows = []
    for name, m in metrics.items():
        for t, s in m.items():
            rows.append({"training_run_id": run_id, "target": t, "model": name, "rmse": s.get("rmse", np.nan),
                         "mae": s.get("mae", np.nan), "r2": s.get("r2", np.nan),
                         "selected": float(choice.get(t) == name), "promoted": float(promote),
                         "registry_version": float(version) if version else np.nan, "trained_at": trained_at})
    for metric, fam_scores in metric_scores.items():
        for fam, sc in fam_scores.items():
            rows.append({"training_run_id": run_id, "target": f"_metric:{metric}", "model": fam,
                         "rmse": sc if np.isfinite(sc) else np.nan, "mae": np.nan, "r2": np.nan,
                         "selected": float(metric_choice[metric] == fam), "promoted": float(promote),
                         "registry_version": float(version) if version else np.nan, "trained_at": trained_at})
    rows.append({"training_run_id": run_id, "target": "_bundle", "model": "selected", "rmse": new_score,
                 "mae": np.nan, "r2": np.nan, "selected": 1.0, "promoted": float(promote),
                 "registry_version": float(version) if version else np.nan, "trained_at": trained_at})
    if old_score is not None:
        rows.append({"training_run_id": run_id, "target": "_bundle", "model": f"production_v{old_version}",
                     "rmse": old_score, "mae": np.nan, "r2": np.nan, "selected": 0.0, "promoted": float(promote),
                     "registry_version": float(old_version or 0), "trained_at": trained_at})
    store.insert("model_metrics", pd.DataFrame(rows))
    try:
        shap_df = shap_records(families, choice, frame, val_rows, run_id, trained_at)
        store.insert("shap_importance", shap_df)
    except Exception as e:  # noqa: BLE001
        log.warning("SHAP step failed: %s", e)

    write_metrics_report(metrics, choice, meta, promote, old_score, version)
    return {"training_run_id": run_id, "promoted": promote, "registry_version": version,
            "new_relative_rmse": new_score, "production_relative_rmse": old_score,
            "model_per_metric": metric_choice}


def write_metrics_report(metrics, choice, meta, promote, old_score, version) -> None:
    scores = meta["metric_scores"]
    per_metric = ["## Model per metric", "",
                  "Three candidate families are trained for every metric; the one with the lowest mean "
                  "RMSE / baseline RMSE over the metric's targets is deployed (lower is better, < 1 beats persistence).",
                  "", "| metric | " + " | ".join(f"{f} ({FAMILY_TYPE[f]})" for f in CANDIDATES) + " | selected |",
                  "|---|" + "---|" * (len(CANDIDATES) + 1)]
    for metric, fam in meta["metric_choice"].items():
        per_metric.append(f"| {metric} | " + " | ".join(f"{scores[metric][f]:.3f}" for f in CANDIDATES) + f" | **{fam}** |")
    config.REPORTS_DIR.mkdir(exist_ok=True)
    lines = [f"# Model metrics - {config.CITY}", "",
             f"Training run `{meta['training_run_id']}` at {meta['trained_at']} UTC ({meta['reason']}).",
             f"Train rows: {meta['train_rows']}, validation rows: {meta['val_rows']} (from {meta['val_start']}).",
             f"Bundle relative RMSE (RMSE / naive-baseline RMSE, mean over targets): **{meta['relative_rmse']:.3f}**",
             f"Production model score on the same validation window: {old_score if old_score is None else round(old_score, 3)}",
             f"Promoted to registry: **{promote}**" + (f" (version {version})" if version else ""), "",
             *per_metric, "", "## Every model on every target (validation set)", "",
             "| target | model | RMSE | MAE | R² | selected |", "|---|---|---|---|---|---|"]
    for t in TARGETS:
        for name, m in metrics.items():
            if t in m:
                s = m[t]
                lines.append(f"| {t} | {name} | {s['rmse']:.3f} | {s['mae']:.3f} | {s['r2']:.3f} | "
                             f"{'yes' if choice[t] == name else ''} |")
    lines += ["", "Wind direction circular MAE (degrees):", ""]
    for name, m in metrics.items():
        if "wind_dir_deg" in m:
            lines.append(f"- {name}: {m['wind_dir_deg']['mae']:.1f}°")
    (config.REPORTS_DIR / "model_metrics.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

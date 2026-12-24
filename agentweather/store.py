"""Storage abstraction: Hopsworks Feature Store + Model Registry, with a local
Parquet fallback (used for tests and when no Hopsworks key is configured).

All feature groups are declared in ``FEATURE_GROUPS`` so names / keys live in one place.
Every row written gets an ``updated_at`` column; reads de-duplicate on the primary key
keeping the newest ``updated_at`` (makes upserts safe on any backend).

Hopsworks tables exist in two versions:

* version 2 (DELTA) - written straight to storage by this process. No job runs on the
  Hopsworks cluster, so a save uses none of the free tier's compute. Needs the Linux-only
  ``deltalake`` package, which is what GitHub Actions has.
* version 1 (ICEBERG) - the original tables, where every insert starts a Spark job on the
  cluster. Still used for reading until a table has been copied to version 2, and for
  writing from Windows / macOS while no version 2 exists.

The first save from Linux copies the version 1 history into version 2.
"""
from __future__ import annotations

import importlib.util
import json
import logging
import shutil
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

from . import config

log = logging.getLogger(__name__)
JOB_VERSION, DIRECT_VERSION = 1, 2


class StoreReadError(RuntimeError):
    """A table exists but could not be read. Raised only for ``strict`` reads, so callers
    never mistake "the store is unreachable" for "the store is empty"."""


@dataclass(frozen=True)
class FG:
    primary_key: tuple[str, ...]
    event_time: str
    description: str


FEATURE_GROUPS: dict[str, FG] = {
    "weather_observations": FG(("city", "timestamp"), "timestamp",
                               "Fused + imputed hourly raw observations (OpenWeather, AQICN, Open-Meteo)"),
    "weather_features": FG(("city", "timestamp"), "timestamp",
                           "Engineered hourly features with 24h-ahead targets (target_* empty for newest 24h)"),
    "forecast_ledger": FG(("run_id", "metric", "target_time"), "created_at",
                          "Forecast Ledger: every model forecast produced by the Forecast Agent"),
    "agent_call_log": FG(("call_id",), "timestamp", "Every LLM call: prompt, response, latency, status"),
    "agent_failure_log": FG(("call_id",), "timestamp", "Failed LLM calls and agent errors"),
    "drift_log": FG(("event_id",), "timestamp", "Data and model drift checks and actions"),
    "weather_alerts": FG(("alert_id",), "created_at", "Hazard alerts written by the Alert Agent"),
    "weather_reports": FG(("report_id",), "created_at", "News-style weather reports"),
    "agent_runs": FG(("run_id",), "started_at", "One row per LangGraph run (shared state between runs)"),
    "model_metrics": FG(("training_run_id", "target", "model"), "trained_at",
                        "Validation RMSE / MAE / R2 for every model family and target"),
    "shap_importance": FG(("training_run_id", "target", "feature", "kind"), "trained_at",
                          "SHAP explanations (global mean |SHAP| and local latest-forecast SHAP)"),
}


def _now() -> pd.Timestamp:
    return pd.Timestamp(datetime.now(timezone.utc)).tz_localize(None)


def _prepare(df: pd.DataFrame) -> pd.DataFrame:
    """Normalise dtypes so every insert has an identical schema: datetimes -> naive UTC,
    all numbers -> float64, everything else -> str."""
    out = {}
    for col in df.columns:
        s = df[col].reset_index(drop=True)
        name = str(col).lower()
        if pd.api.types.is_datetime64_any_dtype(s):
            s = pd.to_datetime(s, utc=True).dt.tz_localize(None).astype("datetime64[ns]")
        elif pd.api.types.is_bool_dtype(s) or pd.api.types.is_numeric_dtype(s):
            s = s.astype("float64")
        else:
            s = s.astype(object).where(s.notna(), "").astype(str)
        out[name] = s
    out["updated_at"] = pd.Series([_now()] * len(df), dtype="datetime64[ns]")
    return pd.DataFrame(out)


def _normalise_read(df: pd.DataFrame, name: str) -> pd.DataFrame:
    if df is None or df.empty:
        return pd.DataFrame()
    for col in df.columns:
        if pd.api.types.is_datetime64_any_dtype(df[col]):
            df[col] = pd.to_datetime(df[col], utc=True).dt.tz_localize(None)
    pk = list(FEATURE_GROUPS[name].primary_key)
    if "updated_at" in df and all(k in df for k in pk):
        df = df.sort_values("updated_at").drop_duplicates(pk, keep="last")
    ev = FEATURE_GROUPS[name].event_time
    if ev in df:
        df = df.sort_values(ev)
    return df.reset_index(drop=True)


# ========================================================================== local
class LocalStore:
    backend = "local"

    def __init__(self, root: Path = config.LOCAL_DATA_DIR):
        self.root = Path(root)
        (self.root / "fg").mkdir(parents=True, exist_ok=True)
        (self.root / "models").mkdir(parents=True, exist_ok=True)

    def _path(self, name: str) -> Path:
        return self.root / "fg" / f"{name}.parquet"

    def exists(self, name: str) -> bool:
        return self._path(name).exists()

    def insert(self, name: str, df: pd.DataFrame, wait: bool = False) -> None:
        if df is None or df.empty:
            return
        new = _prepare(df)
        p = self._path(name)
        if p.exists():
            new = pd.concat([pd.read_parquet(p), new], ignore_index=True)
            new = _normalise_read(new, name)
        new.to_parquet(p, index=False)

    def read(self, name: str, since: pd.Timestamp | None = None, time_col: str | None = None,
             strict: bool = False) -> pd.DataFrame:
        p = self._path(name)
        if not p.exists():
            return pd.DataFrame()
        df = _normalise_read(pd.read_parquet(p), name)
        time_col = time_col or FEATURE_GROUPS[name].event_time
        if since is not None and time_col in df:
            df = df[df[time_col] >= since]
        return df.reset_index(drop=True)

    # ---- model registry
    def save_model(self, local_dir: Path, metrics: dict, description: str) -> int:
        base = self.root / "models" / config.MODEL_NAME
        base.mkdir(parents=True, exist_ok=True)
        versions = [int(p.name[1:]) for p in base.glob("v*") if p.name[1:].isdigit()]
        v = max(versions, default=0) + 1
        shutil.copytree(local_dir, base / f"v{v}")
        (base / f"v{v}" / "_registry.json").write_text(json.dumps(
            {"version": v, "metrics": metrics, "description": description}, indent=2))
        return v

    def latest_model(self) -> tuple[Path, dict] | None:
        base = self.root / "models" / config.MODEL_NAME
        versions = [int(p.name[1:]) for p in base.glob("v*") if p.name[1:].isdigit()] if base.exists() else []
        if not versions:
            return None
        d = base / f"v{max(versions)}"
        return d, json.loads((d / "_registry.json").read_text())


# ====================================================================== hopsworks
class HopsworksStore:
    backend = "hopsworks"

    def __init__(self):
        import hopsworks  # heavy import, only when needed

        kwargs = {"api_key_value": config.HOPSWORKS_API_KEY}
        if config.HOPSWORKS_PROJECT:
            kwargs["project"] = config.HOPSWORKS_PROJECT
        if config.HOPSWORKS_HOST:
            kwargs.update(host=config.HOPSWORKS_HOST, port=443)
        self.project = hopsworks.login(**kwargs)
        self.fs = self.project.get_feature_store()
        self._mr = None
        self._fgs: dict[str, object] = {}

    @property
    def mr(self):
        if self._mr is None:
            self._mr = self.project.get_model_registry()
        return self._mr

    def _get_fg(self, name: str):
        """The table to use: version 2 when it exists, else version 1, else None."""
        if name in self._fgs:
            return self._fgs[name]
        fg = self._lookup(name, DIRECT_VERSION)
        if fg is not None:
            self._fgs[name] = fg
            return fg
        # Not cached: a long-running reader (the dashboard) must notice when version 2 appears.
        return self._lookup(name, JOB_VERSION)

    def _lookup(self, name: str, version: int):
        try:
            return self.fs.get_feature_group(name, version=version)
        except Exception as e:  # noqa: BLE001 - raises when it does not exist
            if isinstance(e, OSError):  # no connection or a timeout says nothing about the table
                raise StoreReadError(f"Could not look up {name} v{version}: {type(e).__name__}") from e
            status = getattr(getattr(e, "response", None), "status_code", None)
            if status is not None and status not in (400, 404):
                raise StoreReadError(f"Could not look up {name} v{version}: HTTP {status}") from e
            return None

    @staticmethod
    def _can_write_direct() -> bool:
        return importlib.util.find_spec("deltalake") is not None

    def _create_direct(self, name: str, data: pd.DataFrame) -> None:
        """Create version 2 holding the version 1 history plus ``data``, in one commit."""
        spec = FEATURE_GROUPS[name]
        old = self._lookup(name, JOB_VERSION)
        if old is not None:
            history = self._read_fg(old, name)  # raises when unreadable: never start without the history
            log.info("Copying %d rows of %s to the direct-write table", len(history), name)
            if not history.empty:
                both = pd.concat([history, data], ignore_index=True).drop(columns=["updated_at"], errors="ignore")
                data = _prepare(both.drop_duplicates(list(spec.primary_key), keep="last"))
        fg = self.fs.create_feature_group(
            name=name, version=DIRECT_VERSION, primary_key=list(spec.primary_key), event_time=spec.event_time,
            description=spec.description, online_enabled=False, stream=False,
            time_travel_format="DELTA", statistics_config=False)
        try:
            fg.insert(data.reset_index(drop=True))
        except Exception:
            # Do not leave an empty version 2 behind: it would hide the version 1 history.
            half_made = self._lookup(name, DIRECT_VERSION)
            if half_made is not None:
                half_made.delete()
            raise
        self._fgs[name] = fg

    def _no_stats(self, fg) -> None:
        """Turn off automatic statistics: each insert would otherwise start a second Spark job,
        doubling the load on the free tier's CPU quota. EDA and drift are computed in pandas."""
        if getattr(fg, "_aw_stats_off", False):
            return
        try:
            cfg = fg.statistics_config
            if cfg is None or getattr(cfg, "enabled", True):
                fg.statistics_config = False
                fg.update_statistics_config()
        except Exception as e:  # noqa: BLE001 - never block a write on this
            log.warning("Could not disable statistics for %s: %s", fg.name, type(e).__name__)
        fg._aw_stats_off = True

    def exists(self, name: str) -> bool:
        return self._get_fg(name) is not None

    def insert(self, name: str, df: pd.DataFrame, wait: bool = False) -> None:
        if df is None or df.empty:
            return
        spec = FEATURE_GROUPS[name]
        data = _prepare(df)
        fg = self._get_fg(name)
        if fg is not None and fg.version == DIRECT_VERSION:
            if not self._can_write_direct():
                raise RuntimeError(f"{name} is saved directly, which needs Linux (the deltalake package). "
                                   "Run this pipeline from GitHub Actions instead.")
            fg.insert(data)
            return
        if self._can_write_direct():
            self._create_direct(name, data)
            return
        if fg is None:
            fg = self.fs.get_or_create_feature_group(
                name=name, version=JOB_VERSION, primary_key=list(spec.primary_key), event_time=spec.event_time,
                description=spec.description, online_enabled=False,
                time_travel_format=config.HOPSWORKS_TABLE_FORMAT, statistics_config=False)
        self._no_stats(fg)
        # Always wait: every insert starts a materialization job on the Hopsworks cluster, and the
        # free tier's CPU quota (6 cores) rejects jobs when several are launched at once. Waiting
        # runs them one after another. `wait` is kept for API compatibility with LocalStore.
        fg.insert(data, write_options={"wait_for_job": True})

    @staticmethod
    def _read_fg(fg, name: str) -> pd.DataFrame:
        return _normalise_read(fg.read(), name)

    def read(self, name: str, since: pd.Timestamp | None = None, time_col: str | None = None,
             strict: bool = False) -> pd.DataFrame:
        """Rows of a table (empty when it does not exist). With ``strict``, a table that exists
        but cannot be read raises StoreReadError instead of looking empty."""
        fg = self._get_fg(name)
        if fg is None:
            return pd.DataFrame()
        time_col = time_col or FEATURE_GROUPS[name].event_time
        try:
            if since is not None:
                df = fg.filter(fg.get_feature(time_col) >= since.to_pydatetime()).read()
            else:
                df = fg.read()
        except Exception as e:  # noqa: BLE001 - e.g. FG exists but has no committed data yet
            if strict:
                raise StoreReadError(f"Could not read {name}: {e}") from e
            log.warning("Reading %s failed: %s", name, e)
            return pd.DataFrame()
        df = _normalise_read(df, name)
        if since is not None and time_col in df:
            df = df[df[time_col] >= since]
        return df.reset_index(drop=True)

    def save_model(self, local_dir: Path, metrics: dict, description: str) -> int:
        clean = {k: float(v) for k, v in metrics.items() if isinstance(v, (int, float))}
        model = self.mr.python.create_model(name=config.MODEL_NAME, metrics=clean, description=description[:1000])
        model.save(str(local_dir))
        return int(model.version)

    def latest_model(self) -> tuple[Path, dict] | None:
        try:
            models = self.mr.get_models(config.MODEL_NAME)
        except Exception as e:  # noqa: BLE001
            # Only "not found" means there is no model. Anything else must not look like a
            # first run, which would retrain and promote whatever comes out.
            if getattr(getattr(e, "response", None), "status_code", None) == 404:
                return None
            raise StoreReadError(f"Could not read the model registry: {e}") from e
        if not models:
            return None
        m = max(models, key=lambda x: x.version)
        path = Path(m.download())
        return path, {"version": m.version, "metrics": m.training_metrics or {}, "description": m.description}


_STORE = None


def get_store():
    """Return the configured store (cached)."""
    global _STORE
    if _STORE is None:
        backend = config.STORE_BACKEND
        if backend == "auto":
            backend = "hopsworks" if config.HOPSWORKS_API_KEY else "local"
        _STORE = HopsworksStore() if backend == "hopsworks" else LocalStore()
        log.info("Using %s store", _STORE.backend)
    return _STORE

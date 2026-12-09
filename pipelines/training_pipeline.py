"""Training pipeline.  Usage: python -m pipelines.training_pipeline [--reason drift] [--if-missing]"""
import argparse

from pipelines._common import emit, setup_logging

setup_logging()

from agentweather.training import load_production_bundle, run_training  # noqa: E402

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--reason", default="scheduled")
    ap.add_argument("--if-missing", action="store_true", help="only train when the registry has no model")
    a = ap.parse_args()
    if a.if_missing and load_production_bundle() is not None:
        emit({"skipped": True, "why": "model already registered"})
    else:
        s = run_training(a.reason)
        emit(s, {"promoted": s["promoted"]})

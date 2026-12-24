"""Training pipeline.  Usage: python -m pipelines.training_pipeline [--reason drift] [--if-missing]

Scheduled and drift-triggered runs share one cooldown, so together they train about once a day.
A manual run always trains.
"""
import argparse

from pipelines._common import emit, setup_logging

setup_logging()

from agentweather import config  # noqa: E402
from agentweather.training import hours_since_training, load_production_bundle, run_training  # noqa: E402

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--reason", default="manual")
    ap.add_argument("--if-missing", action="store_true", help="only train when the registry has no model")
    a = ap.parse_args()
    if a.if_missing and load_production_bundle() is not None:
        emit({"skipped": True, "why": "model already registered"})
    elif not a.if_missing and a.reason != "manual" and (age := hours_since_training()) is not None \
            and age < config.RETRAIN_COOLDOWN_HOURS:
        emit({"skipped": True, "why": f"last training was {age:.1f} h ago (cooldown {config.RETRAIN_COOLDOWN_HOURS} h)"})
    else:
        s = run_training(a.reason)
        emit(s, {"promoted": s["promoted"]})

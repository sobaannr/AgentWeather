"""Run the LangGraph agent layer once.  Usage: python -m pipelines.run_agents [--force-report]"""
import argparse

from pipelines._common import emit, setup_logging

setup_logging()

from agentweather.agents.graph import run_once  # noqa: E402

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--force-report", action="store_true")
    s = run_once(force_report=ap.parse_args().force_report)
    emit(s, {"drift_detected": bool(s.get("drift_detected")), "retrain_triggered": bool(s.get("retrain_triggered"))})

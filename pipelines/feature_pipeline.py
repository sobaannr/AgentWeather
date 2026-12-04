"""Hourly feature pipeline (auto-backfills on first run).  Usage: python -m pipelines.feature_pipeline"""
from pipelines._common import emit, setup_logging

setup_logging()

from agentweather.ingest import hourly  # noqa: E402

if __name__ == "__main__":
    summary = hourly()
    emit(summary, {"mode": summary.get("mode")})

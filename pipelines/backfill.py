"""Historical backfill.  Usage: python -m pipelines.backfill [--days 730]"""
import argparse

from pipelines._common import emit, setup_logging

setup_logging()

from agentweather import config  # noqa: E402
from agentweather.ingest import backfill  # noqa: E402

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--days", type=int, default=config.BACKFILL_DAYS)
    emit(backfill(ap.parse_args().days))

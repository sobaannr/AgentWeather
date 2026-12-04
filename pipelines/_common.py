import json
import logging
import os
import sys


def setup_logging() -> None:
    logging.basicConfig(level=os.getenv("LOG_LEVEL", "INFO"),
                        format="%(asctime)s %(levelname)s %(name)s: %(message)s", stream=sys.stdout)
    for noisy in ("urllib3", "hsfs", "hopsworks", "matplotlib", "httpx"):
        logging.getLogger(noisy).setLevel(logging.WARNING)


def emit(summary: dict, outputs: dict | None = None) -> None:
    """Print a JSON summary and expose key values as GitHub Actions step outputs."""
    print(json.dumps(summary, indent=2, default=str))
    gh_out = os.getenv("GITHUB_OUTPUT")
    if gh_out and outputs:
        with open(gh_out, "a", encoding="utf-8") as f:
            for k, v in outputs.items():
                f.write(f"{k}={str(v).lower() if isinstance(v, bool) else v}\n")

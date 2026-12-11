"""Create/update the public dashboard on Hugging Face Spaces (Docker + Streamlit) - no clicks.

Needs HF_TOKEN (a *write* token).  Copies the dashboard + the small part of the package it
needs, sets the Hopsworks key as a Space secret and the city settings as Space variables.
"""
from __future__ import annotations

import os
import re
import shutil
import sys
import tempfile
from pathlib import Path

from huggingface_hub import HfApi

ROOT = Path(__file__).resolve().parents[1]

DOCKERFILE = """FROM python:3.11-slim
RUN useradd -m -u 1000 user
USER user
ENV HOME=/home/user PATH=/home/user/.local/bin:$PATH PYTHONUNBUFFERED=1
WORKDIR /home/user/app
COPY --chown=user app/requirements.txt requirements.txt
RUN pip install --no-cache-dir --user -r requirements.txt
COPY --chown=user . .
EXPOSE 7860
CMD ["streamlit", "run", "app/streamlit_app.py", "--server.port=7860", "--server.address=0.0.0.0", "--server.headless=true"]
"""

CARD = """---
title: AgentWeather
colorFrom: blue
colorTo: indigo
sdk: docker
app_port: 7860
pinned: false
---

AgentWeather dashboard - 24-hour weather & air-quality forecasts produced by an automated
ML pipeline and a LangGraph agent layer. Deployed automatically from GitHub Actions.
"""


def main() -> int:
    token = (os.getenv("HF_TOKEN") or "").strip().lstrip("﻿").strip()
    if not token:
        print("HF_TOKEN not set - skipping dashboard deployment")
        return 0
    api = HfApi(token=token)
    user = api.whoami()["name"]
    space = os.getenv("HF_SPACE_NAME") or "agentweather"
    repo_id = f"{user}/{space}"
    api.create_repo(repo_id, repo_type="space", space_sdk="docker", exist_ok=True, private=False)

    for key in ("HOPSWORKS_API_KEY", "HOPSWORKS_PROJECT", "HOPSWORKS_HOST"):
        if os.getenv(key):
            api.add_space_secret(repo_id, key, os.environ[key])
    for key in ("CITY", "CITY_LAT", "CITY_LON", "CITY_TZ"):
        if os.getenv(key):
            api.add_space_variable(repo_id, key, os.environ[key])
    api.add_space_variable(repo_id, "AW_STORE", "hopsworks")
    if os.getenv("GITHUB_REPOSITORY"):
        api.add_space_variable(repo_id, "GITHUB_REPOSITORY", os.environ["GITHUB_REPOSITORY"])

    with tempfile.TemporaryDirectory() as tmp:
        dst = Path(tmp)
        shutil.copytree(ROOT / "app", dst / "app", ignore=shutil.ignore_patterns("__pycache__"))
        (dst / "agentweather").mkdir()
        for f in ("__init__.py", "config.py", "store.py", "aqi.py"):
            shutil.copy(ROOT / "agentweather" / f, dst / "agentweather" / f)
        if (ROOT / "reports").exists():
            shutil.copytree(ROOT / "reports", dst / "reports")
        (dst / "Dockerfile").write_text(DOCKERFILE)
        (dst / "README.md").write_text(CARD, encoding="utf-8")
        api.upload_folder(folder_path=str(dst), repo_id=repo_id, repo_type="space",
                          commit_message="Deploy dashboard from GitHub Actions", delete_patterns=["*"])

    host = re.sub(r"[^a-z0-9-]", "-", f"{user}-{space}".lower())
    url = f"https://{host}.hf.space"
    print(f"Dashboard: {url}  (Space page: https://huggingface.co/spaces/{repo_id})")
    if os.getenv("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as fh:
            fh.write(f"### Dashboard deployed\n\n{url}\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())

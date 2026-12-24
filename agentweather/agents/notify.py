"""Team notifications and retraining triggers (GitHub API + optional webhook)."""
from __future__ import annotations

import logging

import pandas as pd
import requests

from .. import config

log = logging.getLogger(__name__)
API = "https://api.github.com"


def _gh_headers() -> dict:
    return {"Authorization": f"Bearer {config.GITHUB_TOKEN}", "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28"}


def github_available() -> bool:
    return bool(config.GITHUB_TOKEN and config.GITHUB_REPOSITORY)


def training_run_since(hours: float) -> bool:
    """Has GitHub started the training workflow in the last ``hours``? This does not depend on the
    feature store, so a storage outage cannot cause a retraining storm. If GitHub cannot say,
    assume yes: skipping one retraining is cheaper than starting many."""
    if not github_available():
        return False
    since = pd.Timestamp.now("UTC") - pd.Timedelta(hours=hours)
    try:
        r = requests.get(f"{API}/repos/{config.GITHUB_REPOSITORY}/actions/workflows/train.yml/runs",
                         headers=_gh_headers(), timeout=30,
                         params={"created": f">={since:%Y-%m-%dT%H:%M:%SZ}", "per_page": 1})
        r.raise_for_status()
        return r.json()["total_count"] > 0
    except Exception as e:  # noqa: BLE001
        log.warning("Could not check recent training runs: %s", e)
        return True


def trigger_training(reason: str) -> bool:
    """Dispatch the training workflow (workflow_dispatch is allowed from GITHUB_TOKEN)."""
    if not github_available():
        log.info("Retraining requested (%s) but no GitHub context - run pipelines/training_pipeline.py", reason)
        return False
    r = requests.post(f"{API}/repos/{config.GITHUB_REPOSITORY}/actions/workflows/train.yml/dispatches",
                      headers=_gh_headers(), json={"ref": config.GITHUB_REF_NAME, "inputs": {"reason": reason[:200]}},
                      timeout=30)
    ok = r.status_code == 204
    if not ok:
        log.warning("Workflow dispatch failed: %s %s", r.status_code, r.text[:300])
    return ok


def alert_team(title: str, body: str) -> list[str]:
    """Open (or comment on) a GitHub issue labelled 'drift' and post to TEAM_WEBHOOK_URL if set."""
    channels = []
    if github_available():
        try:
            repo = config.GITHUB_REPOSITORY
            r = requests.get(f"{API}/repos/{repo}/issues", headers=_gh_headers(),
                             params={"labels": "drift", "state": "open"}, timeout=30)
            open_issues = r.json() if r.ok else []
            if open_issues:
                requests.post(f"{API}/repos/{repo}/issues/{open_issues[0]['number']}/comments",
                              headers=_gh_headers(), json={"body": f"### {title}\n\n{body}"}, timeout=30).raise_for_status()
            else:
                requests.post(f"{API}/repos/{repo}/issues", headers=_gh_headers(),
                              json={"title": title, "body": body, "labels": ["drift"]}, timeout=30).raise_for_status()
            channels.append("github_issue")
        except Exception as e:  # noqa: BLE001
            log.warning("GitHub issue notification failed: %s", e)
    if config.TEAM_WEBHOOK_URL:
        try:
            text = f"**{title}**\n{body}"
            requests.post(config.TEAM_WEBHOOK_URL, json={"text": text, "content": text[:1900]}, timeout=15)
            channels.append("webhook")
        except Exception as e:  # noqa: BLE001
            log.warning("Webhook notification failed: %s", e)
    return channels

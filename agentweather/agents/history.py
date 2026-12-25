"""What the stored logs say about past agent runs: outcomes, retraining, and reports that were not saved."""
from __future__ import annotations

import json
import logging

import pandas as pd

from .report_agent import split_text, summarise

log = logging.getLogger(__name__)
RUNNING_MINUTES = 45  # a newer run without a final record may simply still be running


def run_outcomes(runs: pd.DataFrame, ledger: pd.DataFrame, now: pd.Timestamp) -> tuple[int, int]:
    """(runs started, runs finished without errors).

    ``agent_runs`` gets its row at the very end of a run, so a run that broke off is missing there.
    The Forecast Ledger is written first and shows that it had started."""
    finished = set(runs["run_id"]) if not runs.empty else set()
    ok = int((runs["status"] == "ok").sum()) if not runs.empty else 0
    if ledger.empty:
        return len(finished), ok
    old = ledger[ledger["created_at"] < now - pd.Timedelta(minutes=RUNNING_MINUTES)]
    return len(finished | set(old["run_id"])), ok


def retrain_count(drift: pd.DataFrame) -> int:
    """Training runs requested by the Drift Agent. Every metric of a check has its own row in the
    drift log, so rows must not be counted."""
    if drift.empty:
        return 0
    return int(drift.loc[drift["action"].astype(str).str.contains("retrain_triggered"), "run_id"].nunique())


def recover_reports(store) -> int:
    """Store reports that were written but never saved, from the text kept in the LLM call log.

    Until 24 December 2026 tables were saved by jobs on the Hopsworks cluster. A save was dropped
    without an error when the job of the same table was still busy."""
    calls = store.read("agent_call_log", strict=True)
    if calls.empty:
        return 0
    saved = store.read("weather_reports", strict=True)
    calls = calls[(calls["agent"] == "report_agent") & (calls["status"] == "ok")]
    calls = calls[~calls["run_id"].isin(saved["run_id"] if not saved.empty else [])]
    if calls.empty:
        return 0
    ledger, runs = store.read("forecast_ledger", strict=True), store.read("agent_runs", strict=True)
    rows = []
    for _, c in calls.sort_values("timestamp").drop_duplicates("run_id", keep="last").iterrows():
        text, fc = split_text(c["response"]), ledger[ledger["run_id"] == c["run_id"]]
        if text is None or fc.empty:
            continue  # the run used its template, or there is no forecast to describe
        run = runs[runs["run_id"] == c["run_id"]]
        wide = fc.pivot_table(index="target_time", columns="metric", values="forecast").reset_index()
        rows.append({"report_id": c["run_id"], "run_id": c["run_id"], "created_at": fc["created_at"].min(),
                     "headline": text[0], "body": text[1], "source": "llm",
                     "trigger": "new_alert" if not run.empty and run["new_alert"].iloc[0] > 0 else "daily",
                     "summary_json": json.dumps(summarise(wide))})
    if rows:
        store.insert("weather_reports", pd.DataFrame(rows))
        log.info("Recovered %d weather reports from the call log", len(rows))
    return len(rows)

"""One LangGraph graph with four agent nodes sharing state.

    load_state -> forecast_agent -> alert_agent -(new alert or daily)-> report_agent -> drift_agent -> persist
                                              \\-------(otherwise)------------------/

State that must survive between runs (active hazards, last report time, model version) is
read at the start from the ``agent_runs`` table and the Forecast Ledger and written back by
``persist``.  Each node is wrapped so an agent failure is logged and the graph continues.
"""
from __future__ import annotations

import json
import logging
import traceback
import uuid
from datetime import datetime, timezone
from typing import Any, TypedDict

import pandas as pd
from langgraph.graph import END, START, StateGraph

from .. import config
from ..llm import CallLogger
from ..store import get_store
from . import alert_agent, drift_agent, forecast_agent, report_agent

log = logging.getLogger(__name__)


class AgentState(TypedDict, total=False):
    run_id: str
    started_at: pd.Timestamp
    now: pd.Timestamp
    force_report: bool
    logger: Any
    previous: dict
    forecast: list
    current: dict
    model_version: Any
    model_meta: dict
    reference: dict
    hazards: list
    alerts: list
    new_alert: bool
    new_hazard_keys: list
    report: dict | None
    drift_events: list
    drift_detected: bool
    retrain_triggered: bool
    errors: list


def _safe(name: str, fn):
    def node(state: AgentState) -> dict:
        try:
            return fn(state) or {}
        except Exception as e:  # noqa: BLE001
            log.exception("%s failed", name)
            state["logger"].failure(name, f"{e}\n{traceback.format_exc()[-1500:]}")
            return {"errors": (state.get("errors") or []) + [f"{name}: {e}"]}
    return node


def load_state(state: AgentState) -> dict:
    runs = get_store().read("agent_runs", since=state["now"] - pd.Timedelta(days=30))
    if runs.empty:
        return {"previous": {}}
    last = runs.sort_values("started_at").iloc[-1]
    reports = runs[runs["report_generated"] > 0]
    return {"previous": {
        "run_id": last["run_id"],
        "active_hazards": json.loads(last.get("active_hazards") or "[]"),
        "last_report_at": str(reports["started_at"].max()) if not reports.empty else None,
    }}


def need_report(state: AgentState) -> str:
    if not state.get("forecast"):
        return "drift_agent"
    last = (state.get("previous") or {}).get("last_report_at")
    due = last is None or state["now"] - pd.Timestamp(last) >= pd.Timedelta(hours=config.REPORT_EVERY_HOURS - 0.5)
    return "report_agent" if (state.get("force_report") or state.get("new_alert") or due) else "drift_agent"


def persist(state: AgentState) -> dict:
    store = get_store()
    if state.get("alerts"):
        store.insert("weather_alerts", pd.DataFrame(state["alerts"]))
    if state.get("report"):
        store.insert("weather_reports", pd.DataFrame([state["report"]]))
    if state.get("drift_events"):
        store.insert("drift_log", pd.DataFrame(state["drift_events"]))
    state["logger"].flush(store)
    finished = pd.Timestamp(datetime.now(timezone.utc)).tz_localize(None)
    row = {
        "run_id": state["run_id"], "started_at": state["started_at"], "finished_at": finished,
        "duration_s": (finished - state["started_at"]).total_seconds(),
        "n_forecasts": float(len(state.get("forecast") or [])), "model_version": float(state.get("model_version") or 0),
        "n_hazards": float(len(state.get("hazards") or [])),
        "active_hazards": json.dumps([h["hazard_key"] for h in state.get("hazards") or []]),
        "new_alert": float(bool(state.get("new_alert"))), "report_generated": float(bool(state.get("report"))),
        "drift_detected": float(bool(state.get("drift_detected"))),
        "retrain_triggered": float(bool(state.get("retrain_triggered"))),
        "llm_calls": float(len(state["logger"].calls)), "llm_failures": float(len(state["logger"].failures)),
        "status": "error" if state.get("errors") else "ok", "errors": json.dumps(state.get("errors") or []),
    }
    store.insert("agent_runs", pd.DataFrame([row]))
    return {}


def build_graph():
    g = StateGraph(AgentState)
    g.add_node("load_state", _safe("load_state", load_state))
    g.add_node("forecast_agent", _safe("forecast_agent", forecast_agent.run))
    g.add_node("alert_agent", _safe("alert_agent", alert_agent.run))
    g.add_node("report_agent", _safe("report_agent", report_agent.run))
    g.add_node("drift_agent", _safe("drift_agent", drift_agent.run))
    g.add_node("persist", persist)
    g.add_edge(START, "load_state")
    g.add_edge("load_state", "forecast_agent")
    g.add_edge("forecast_agent", "alert_agent")
    g.add_conditional_edges("alert_agent", need_report, {"report_agent": "report_agent", "drift_agent": "drift_agent"})
    g.add_edge("report_agent", "drift_agent")
    g.add_edge("drift_agent", "persist")
    g.add_edge("persist", END)
    return g.compile()


def run_once(force_report: bool = False) -> dict:
    started = pd.Timestamp(datetime.now(timezone.utc)).tz_localize(None)
    run_id = f"run-{started:%Y%m%dT%H%M%S}-{uuid.uuid4().hex[:6]}"
    state: AgentState = {"run_id": run_id, "started_at": started, "now": started.floor("h"),
                         "force_report": force_report, "logger": CallLogger(run_id), "errors": []}
    final = build_graph().invoke(state)
    return {
        "run_id": run_id, "forecast_hours": len(final.get("forecast") or []),
        "hazards": [h["hazard_key"] for h in final.get("hazards") or []],
        "new_alert": final.get("new_alert"), "report": (final.get("report") or {}).get("headline"),
        "report_source": (final.get("report") or {}).get("source"),
        "drift_detected": final.get("drift_detected"), "retrain_triggered": final.get("retrain_triggered"),
        "llm_calls": len(final["logger"].calls), "llm_failures": len(final["logger"].failures),
        "errors": final.get("errors"),
    }

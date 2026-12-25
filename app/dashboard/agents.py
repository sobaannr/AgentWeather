"""Alerts and agent activity: active alerts per audience, alert timeline, runs and the LLM call log."""
from __future__ import annotations

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from agentweather.agents.history import run_outcomes

from . import data as D
from . import theme, ui

PERIODS = {"24 hours": 1, "7 days": 7, "30 days": 30}
AUDIENCES = {"General public": "general_public", "Sensitive groups": "sensitive_groups",
             "Outdoor workers": "outdoor_workers"}
LEVELS = ["danger", "warning", "advisory"]


def render() -> None:
    ui.page_header("Operations", "Alerts and agent activity",
                   "What the LangGraph agents decided, which alerts they raised, and every LLM call they made.")
    c1, c2, c3 = st.columns([2, 3, 3], vertical_alignment="bottom")
    period = c1.segmented_control("Period", list(PERIODS), default="7 days", key="ag_period") or "7 days"
    auds = c2.pills("Audience", list(AUDIENCES), selection_mode="multi", default=list(AUDIENCES), key="ag_aud")
    levels = c3.pills("Alert level", LEVELS, selection_mode="multi", default=LEVELS, key="ag_lvl",
                      format_func=lambda lv: theme.LEVEL_LABEL[lv])
    days = PERIODS[period]
    alerts = D.read("weather_alerts", days=days)
    runs = D.read("agent_runs", days=days)
    calls = D.read("agent_call_log", days=days)
    fails = D.read("agent_failure_log", days=max(days, 14))
    started, ok_runs = run_outcomes(runs, D.read("forecast_ledger", days=days), D.clock())
    aud_keys = [AUDIENCES[a] for a in (auds or [])]
    lv_keys = list(levels or [])

    # ---------------------------------------------------------------- tiles
    t = st.columns(6)
    t[0].metric("Agent runs", f"{started}", border=True, help="Runs that started in this period.")
    t[1].metric("Successful runs", f"{ok_runs / started:.0%}" if started else "-", border=True,
                help="Runs that finished without errors. Runs that broke off count as failed.")
    t[2].metric("Median run time", f"{runs['duration_s'].median():.0f} s" if len(runs) else "-", border=True)
    t[3].metric("LLM calls", f"{len(calls)}", border=True)
    t[4].metric("LLM success rate", f"{(calls['status'] == 'ok').mean():.0%}" if len(calls) else "-", border=True)
    t[5].metric("Retrains triggered", f"{int(runs['retrain_triggered'].sum())}" if len(runs) else "0", border=True)

    # ---------------------------------------------------------------- active alerts
    ui.section("Active alerts" if D.stale_since() is None else "Alerts from the last run",
               "Raised by the alert agent in its latest run; wording written per audience.")
    if runs.empty:
        ui.no_data("No agent runs in this period.")
    else:
        last_run = runs.sort_values("started_at")["run_id"].iloc[-1]
        cur = alerts[(alerts["run_id"] == last_run)] if not alerts.empty else alerts
        if not cur.empty:
            cur = cur[cur["audience"].isin(aud_keys) & cur["level"].isin(lv_keys)]
        if cur.empty:
            ui.empty("No hazards forecast for the next 24 hours for the selected audiences and levels.")
        else:
            shown = [a for a in AUDIENCES if AUDIENCES[a] in aud_keys]
            cols = st.columns(len(shown), gap="medium")
            for col, name in zip(cols, shown):
                with col:
                    st.markdown(f"<div class='aw-chart-title'>{ui.esc(name)}</div>", unsafe_allow_html=True)
                    sub = cur[cur["audience"] == AUDIENCES[name]]
                    sub = sub.assign(_o=sub["level"].map({lv: i for i, lv in enumerate(LEVELS)})).sort_values("_o")
                    if sub.empty:
                        st.markdown("<div class='aw-muted'>No alerts for this group.</div>", unsafe_allow_html=True)
                    for _, a in sub.iterrows():
                        meta = (f"Peak {a['peak_value']:.0f} at {D.to_display(a['peak_time']):%a %H:%M} · "
                                if pd.notna(a.get("peak_time")) else "") + f"written by {a['source']}"
                        ui.alert_card(a["level"], a["label"], a["message"], meta)

    # ---------------------------------------------------------------- alert timeline
    if not alerts.empty and {"start_time", "end_time"} <= set(alerts.columns):
        tl = alerts[alerts["level"].isin(lv_keys)].dropna(subset=["start_time", "end_time"])
        tl = tl.sort_values("created_at").drop_duplicates(["hazard_key", "start_time"], keep="last")
        if not tl.empty:
            tl = tl.assign(start=D.to_display(tl["start_time"]), end=D.to_display(tl["end_time"]),
                           level_name=tl["level"].map(theme.LEVEL_LABEL))
            tl.loc[tl["end"] <= tl["start"], "end"] = tl["start"] + pd.Timedelta(hours=1)
            f = px.timeline(tl, x_start="start", x_end="end", y="label", color="level_name",
                            color_discrete_map={theme.LEVEL_LABEL[k]: theme.STATUS[v]
                                                for k, v in theme.LEVEL_STATUS.items()},
                            category_orders={"level_name": [theme.LEVEL_LABEL[lv] for lv in LEVELS]},
                            hover_data={"peak_value": ":.0f", "start": "|%a %d %b %H:%M", "end": "|%a %d %b %H:%M",
                                        "label": False, "level_name": False})
            theme.style(f, height=120 + 34 * tl["label"].nunique(), hover="closest")
            f.update_yaxes(showgrid=False, title_text=None)
            f.update_traces(marker=dict(cornerradius=3))
            f.update_layout(legend_title_text="")
            ui.chart_title("Hazard windows", f"When each forecast hazard applies, times in {D.tz_label()}.")
            ui.show(f, key="ag_timeline", data=tl[["created_at", "level", "label", "peak_value", "start", "end"]])

    # ---------------------------------------------------------------- runs
    if not runs.empty:
        ui.section("Agent runs", "One run per hour: load state, forecast, alert, report (when due), drift, persist.")
        r = runs.sort_values("started_at").assign(time=lambda d: D.to_display(d["started_at"]))
        ok = r["status"] == "ok"
        f = go.Figure()
        p = theme.palette()
        f.add_trace(go.Bar(x=r["time"], y=r["duration_s"], name="Run time",
                           marker=dict(color=[p.series[0] if o else theme.STATUS["critical"] for o in ok],
                                       cornerradius=3),
                           customdata=r[["status", "n_hazards", "llm_calls", "report_generated"]].values,
                           hovertemplate="%{y:.0f} s · status %{customdata[0]} · hazards %{customdata[1]} · "
                                         "LLM calls %{customdata[2]}<extra></extra>"))
        theme.style(f, height=260, legend=False, hover="closest", ytitle="Run time (s)")
        ui.chart_title("Run duration", "Failed runs are shown in red.")
        cols = ["started_at", "status", "duration_s", "n_forecasts", "n_hazards", "new_alert", "report_generated",
                "drift_detected", "retrain_triggered", "llm_calls", "llm_failures", "model_version", "errors"]
        ui.show(f, key="ag_runs", data=r.sort_values("started_at", ascending=False)[[c for c in cols if c in r]])

    # ---------------------------------------------------------------- LLM call inspector
    ui.section("LLM call log", "Select a call to read the exact prompt and response.")
    if calls.empty:
        ui.empty("No LLM calls logged in this period.")
    else:
        cl = calls.sort_values("timestamp", ascending=False).reset_index(drop=True)
        view = pd.DataFrame({
            f"Time ({D.tz_label()})": D.to_display(cl["timestamp"]).dt.strftime("%d %b %H:%M:%S"),
            "Agent": cl["agent"], "Model": cl["model"], "Status": cl["status"],
            "Latency (s)": cl["latency_s"].round(2), "Attempt": cl["attempt"],
        })
        left, right = st.columns([1.15, 1], gap="large")
        with left:
            ev = st.dataframe(view, hide_index=True, width="stretch", height=320, on_select="rerun",
                              selection_mode="single-row", key="ag_calls_table")
            sel = ev.selection.rows[0] if ev and ev.selection and ev.selection.rows else 0
            p = theme.palette()
            models = list(dict.fromkeys(cl["model"]))[:8]
            f = go.Figure()
            for i, mdl in enumerate(models):
                d = cl[cl["model"] == mdl]
                f.add_trace(go.Box(y=d["latency_s"], name=mdl, marker_color=p.series[i % 8], boxpoints="all",
                                   jitter=0.4, pointpos=0, line=dict(width=1.5),
                                   hovertemplate="%{y:.2f} s<extra>" + mdl + "</extra>"))
            theme.style(f, height=240, legend=False, hover="closest", ytitle="Latency (s)")
            ui.chart_title("Latency by model")
            ui.show(f, key="ag_latency")
        with right:
            c = cl.iloc[sel]
            st.markdown(ui.pill(f"{c['status']}", "good" if c["status"] == "ok" else "critical")
                        + f"&nbsp; <span class='aw-muted'>{ui.esc(c['agent'])} · {ui.esc(c['model'])} · "
                          f"{c['latency_s']:.2f} s · attempt {int(c['attempt'])}</span>", unsafe_allow_html=True)
            st.markdown("<div class='aw-chart-title'>Prompt</div>", unsafe_allow_html=True)
            st.code(str(c["prompt"])[:6000], language=None, wrap_lines=True, height=260)
            st.markdown("<div class='aw-chart-title'>Response</div>", unsafe_allow_html=True)
            st.code(str(c["response"] or c["error"])[:6000], language=None, wrap_lines=True, height=220)

    # ---------------------------------------------------------------- failures
    ui.section("Failed calls", "LLM errors and agent exceptions. A failed LLM call falls back to the next model, "
               "then to a fixed template, so the pipeline never stops.")
    if fails.empty:
        ui.empty("No failed calls in the last 14 days.")
    else:
        st.dataframe(fails.sort_values("timestamp", ascending=False)[
            ["timestamp", "agent", "model", "status", "error", "latency_s", "attempt"]],
            hide_index=True, width="stretch")

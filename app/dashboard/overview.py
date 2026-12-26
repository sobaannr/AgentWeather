"""Overview: system health, current conditions with 24-hour outlook, report and active alerts."""
from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from plotly.subplots import make_subplots

from agentweather import config

from . import data as D
from . import theme, ui
from .nav import PAGES


def _health(obs, runs, mm, alerts_now, stale) -> list[tuple[str, str, str]]:
    items = []
    if not obs.empty:
        last = obs.iloc[-1]
        hours = D.age(last["timestamp"]).total_seconds() / 3600
        status = "good" if hours <= 2 else "warning" if hours <= 6 else "critical"
        items.append(("Latest observation", f"{D.to_display(last['timestamp']):%d %b %H:%M} · {D.age_text(last['timestamp'])}",
                      status))
        imputed = str(last.get("imputed") or "").strip(", ")
        items.append(("Sources, latest hour",
                      f"AQI {last.get('aqi_source', '-')} · weather {last.get('weather_source', '-')}",
                      "good" if not imputed else "warning"))
    if not runs.empty:
        r = runs.sort_values("started_at").iloc[-1]
        ok = r["status"] == "ok" and D.age(r["started_at"]).total_seconds() < 3 * 3600
        items.append(("Last agent run", f"{D.age_text(r['started_at'])} · {r['status']}", "good" if ok else "warning"))
    b = D.latest_promoted(mm)
    if b is not None:
        ver = b.get("registry_version")
        ver_txt = f"v{int(ver)}" if pd.notna(ver) else "local"
        items.append(("Deployed model bundle", f"{ver_txt} · trained {D.age_text(b['trained_at'])}", "good"))
    if alerts_now is not None:
        n = alerts_now["hazard_key"].nunique() if not alerts_now.empty else 0
        worst = "neutral"
        if n:
            order = ["advisory", "warning", "danger"]
            worst = theme.LEVEL_STATUS[max(alerts_now["level"], key=lambda lv: order.index(lv) if lv in order else -1)]
        items.append(("Hazards in the last run" if stale else "Active hazards, next 24 h", f"{n} hazard{'s' if n != 1 else ''}", worst if n else "good"))
    return items


def _tiles(obs: pd.DataFrame, fc: pd.DataFrame, stale: bool) -> None:
    when = "at last update" if stale else "now"
    last = obs.iloc[-1] if not obs.empty else None
    cols = st.columns(3) + st.columns(3)
    for col, m in zip(cols, D.PUBLIC_METRICS):
        hist = obs.set_index("timestamp")[m].iloc[-24:] if (not obs.empty and m in obs) else pd.Series(dtype=float)
        fut = fc[m] if m in fc else pd.Series(dtype=float)
        spark = [round(float(v), 2) for v in D.conv(m, pd.concat([hist, fut]).dropna())]
        now_v = float(last[m]) if last is not None and m in last and pd.notna(last[m]) else np.nan
        end_v = float(fut.iloc[-1]) if len(fut) else np.nan
        delta = None
        if m == "precipitation":
            total = float(fut.sum()) if len(fut) else np.nan
            chance = float(fc["rain_probability"].max()) if "rain_probability" in fc else np.nan
            label = "Rain, last forecast" if stale else "Rain, next 24 h"
            value = D.fmt(m, total)
            desc = f"chance of rain up to {chance:.0f}%" if not np.isnan(chance) else None
            col.metric(label, value, help="Forecast total precipitation over the next 24 hours.",
                       border=True, chart_data=spark or None, chart_type="bar", delta=desc, delta_arrow="off",
                       delta_color="off")
            continue
        if m == "aqi":
            label = f"AQI {when} · {D.aqi_category(now_v)}" if not np.isnan(now_v) else f"AQI {when}"
        elif m == "wind_speed" and last is not None and pd.notna(last.get("wind_dir")):
            label = f"Wind {when} · from {D.compass(last['wind_dir'])}"
        else:
            label = f"{D.SHORT[m]} {when}"
        if not np.isnan(now_v) and not np.isnan(end_v):
            d = D.conv(m, end_v) - D.conv(m, now_v)
            delta = f"{d:+.{D.decimals(m)}f} in 24 h"
        col.metric(label, D.fmt(m, now_v), delta=delta, delta_color="off", border=True,
                   chart_data=spark or None, chart_type="line",
                   help=f"Latest observation; sparkline shows the last 24 h observed and the next 24 h forecast.")


def _outlook(obs: pd.DataFrame, fc: pd.DataFrame) -> None:
    p = theme.palette()
    metrics = D.PUBLIC_METRICS
    fig = make_subplots(rows=3, cols=2, shared_xaxes=True, vertical_spacing=0.11, horizontal_spacing=0.08,
                        subplot_titles=[D.axis_title(m) for m in metrics])
    fx = D.to_display(pd.Series(fc.index))
    hist = obs.set_index("time") if not obs.empty else pd.DataFrame()
    now = D.to_display(D.clock())
    for i, m in enumerate(metrics):
        r, c = i // 2 + 1, i % 2 + 1
        if not hist.empty and m in hist:
            h = hist[m].iloc[-24:]
            fig.add_trace(go.Scatter(x=h.index, y=D.conv(m, h.values), name="Observed", legendgroup="obs",
                                     showlegend=i == 0, line=dict(color=p.observed, width=2),
                                     hovertemplate="%{y:.1f}"), row=r, col=c)
        if m in fc:
            y = D.conv(m, fc[m].values)
            if m == "precipitation":
                fig.add_trace(go.Bar(x=fx, y=y, name="Forecast", legendgroup="fc", showlegend=False,
                                     marker=dict(color=p.series[0], cornerradius=3), hovertemplate="%{y:.2f}"),
                              row=r, col=c)
            else:
                fig.add_trace(go.Scatter(x=fx, y=y, name="Forecast", legendgroup="fc", showlegend=i == 0,
                                         line=dict(color=p.series[0], width=2), hovertemplate="%{y:.1f}"),
                              row=r, col=c)
        theme.now_marker(fig, now, row=r, col=c)
    theme.style(fig, height=560, top=40)
    fig.update_annotations(font=dict(size=12.5, color=p.ink))
    fig.update_layout(legend=dict(y=1.06))
    table = fc.copy()
    if not table.empty:
        table.index = D.to_display(pd.Series(table.index)).dt.strftime("%a %d %b %H:%M")
        for m in table.columns:
            table[m] = D.conv(m, table[m]).round(D.decimals(m))
        table = table.reset_index().rename(columns={"target_time": f"Time ({D.tz_label()})"})
    ui.show(fig, key="overview_outlook", data=table, data_label="View forecast table")


def render() -> None:
    stale = D.stale_since() is not None
    obs = D.observations(days=3)
    ledger = D.read("forecast_ledger", days=2)
    runs = D.read("agent_runs", days=7)
    mm = D.read("model_metrics")
    reports = D.read("weather_reports", days=7)
    alerts = D.read("weather_alerts", days=2)

    now_disp = D.to_display(D.utcnow())
    ui.page_header("Overview", f"{config.CITY} weather and air quality",
                   "Observations, 24-hour forecasts and agent output, updated by each pipeline run.",
                   right=f"{now_disp:%A %d %B %Y, %H:%M}<br>{D.tz_label()}")
    if obs.empty and ledger.empty:
        ui.no_data("No data in the feature store yet. The hourly pipeline fills it automatically.")
        return

    fc = D.forecast_wide(ledger)
    alerts_now = None
    if not runs.empty:
        last_run = runs.sort_values("started_at")["run_id"].iloc[-1]
        alerts_now = alerts[alerts["run_id"] == last_run] if not alerts.empty else alerts
    ui.health_strip(_health(obs, runs, mm, alerts_now, stale))
    _tiles(obs, fc, stale)

    left, right = st.columns([1.65, 1], gap="large")
    with left:
        ui.section("Last saved forecast" if stale else "Next 24 hours",
                   "Grey: observed over the last 24 hours. Blue: latest forecast. "
                   "Hover for values; click a legend entry to hide a series.")
        if fc.empty:
            ui.empty("No forecast yet.")
        else:
            _outlook(obs, fc)
    with right:
        ui.section("Weather report", "Written by the report agent (Groq LLM, template fallback).")
        if reports.empty:
            ui.empty("The report agent publishes once a day and whenever a new alert is raised.")
        else:
            rep = reports.sort_values("created_at").iloc[-1]
            with st.container(border=True, height=470):
                st.markdown(f"#### {rep['headline']}")
                st.markdown(rep["body"])
                st.markdown(
                    f"<div class='aw-muted'>Published {D.to_display(rep['created_at']):%a %d %b, %H:%M} · "
                    f"trigger: {ui.esc(str(rep['trigger']).replace('_', ' '))} · "
                    f"{'LLM' if rep['source'] == 'llm' else 'template fallback'}</div>", unsafe_allow_html=True)
        ui.section("Alerts from the last run" if stale else "Active alerts")
        if alerts_now is None or alerts_now.empty:
            ui.empty("No hazards in the last forecast." if stale else "No hazards forecast for the next 24 hours.")
        else:
            pub = alerts_now[alerts_now["audience"] == "general_public"]
            for _, a in (pub if not pub.empty else alerts_now).head(4).iterrows():
                ui.alert_card(a["level"], a["label"], a["message"],
                              f"Peak {a['peak_value']:.0f} at {D.to_display(a['peak_time']):%a %H:%M}"
                              if pd.notna(a.get("peak_time")) else "")
            if "agents" in PAGES:
                st.page_link(PAGES["agents"], label="All alerts and agent activity", icon=":material/arrow_forward:")

"""Air quality: AQI history against EPA categories, category mix, daily/weekly pattern, pollutants."""
from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from plotly.subplots import make_subplots

from . import data as D
from . import theme, ui

PERIODS = {"7 days": 7, "30 days": 30, "90 days": 90, "1 year": 365, "2 years": 730}
WEEKDAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]


def _category(v: float) -> str:
    for lo, hi, name, _ in theme.AQI_BANDS:
        if v <= hi:
            return name
    return theme.AQI_BANDS[-1][2]


def render() -> None:
    ui.page_header("Air quality", "Air quality index and pollutants",
                   "US EPA AQI computed from the fused sources (AQICN where a nearby station is live, "
                   "otherwise OpenWeather pollutant concentrations).")
    c1, c2 = st.columns([3, 2], vertical_alignment="bottom")
    period = c1.segmented_control("Period", list(PERIODS), default="30 days", key="aq_period") or "30 days"
    smooth = c2.toggle("Daily means", value=PERIODS[period] > 30, key="aq_daily",
                       help="Average each day; recommended for periods longer than a month.")
    days = PERIODS[period]
    obs = D.observations(days=days)
    if obs.empty or "aqi" not in obs:
        ui.no_data("No air-quality observations yet.")
        return
    p = theme.palette()
    s = obs.set_index("time")["aqi"].astype(float)

    # ---------------------------------------------------------------- tiles
    cur = float(s.iloc[-1])
    daily = s.resample("D").mean()
    worst_day = daily.idxmax() if daily.notna().any() else None
    unhealthy = float((s > 150).mean())
    t1, t2, t3, t4 = st.columns(4)
    t1.metric("Current AQI" if D.stale_since() is None else "AQI at last update", f"{cur:.0f}", _category(cur), delta_arrow="off", delta_color="off", border=True)
    t2.metric(f"Mean, last {period}", f"{s.mean():.0f}", _category(s.mean()), delta_arrow="off",
              delta_color="off", border=True)
    t3.metric("Hours unhealthy or worse", f"{unhealthy:.0%}", "AQI above 150", delta_arrow="off",
              delta_color="off", border=True)
    if worst_day is not None:
        t4.metric("Worst day", f"{daily.max():.0f}", f"{worst_day:%a %d %b %Y}", delta_arrow="off",
                  delta_color="off", border=True)

    # ---------------------------------------------------------------- AQI timeline with bands
    series = s.resample("D").mean() if smooth else s
    fig = go.Figure()
    ymax = float(np.nanmax(series.values)) if len(series) else 100
    for lo, hi, name, color in theme.AQI_BANDS:
        if lo > ymax * 1.1:
            break
        top = min(hi, max(ymax * 1.1, lo + 1))
        fig.add_hrect(y0=lo, y1=top, fillcolor=color, opacity=0.10 if p.mode == "light" else 0.16, line_width=0,
                      layer="below")
        fig.add_annotation(x=1, xref="paper", y=(lo + top) / 2, text=name, showarrow=False, xanchor="right",
                           font=dict(size=10.5, color=p.ink2))
    fig.add_trace(go.Scatter(x=series.index, y=series.values, name="AQI", line=dict(color=p.series[0], width=2),
                             hovertemplate="AQI %{y:.0f}<extra></extra>"))
    theme.style(fig, height=380, legend=False, ytitle="US AQI")
    fig.update_yaxes(rangemode="tozero")
    ui.chart_title("AQI over time" + (" (daily mean)" if smooth else " (hourly)"),
                   "Background bands are the US EPA categories. Drag to zoom, double-click to reset.")
    tbl = series.round(1).reset_index()
    tbl.columns = [f"Time ({D.tz_label()})", "AQI"]
    ui.show(fig, key="aq_timeline", data=tbl)

    # ---------------------------------------------------------------- category mix + weekly pattern
    a, b = st.columns(2, gap="large")
    with a:
        cats = s.dropna().map(_category).value_counts(normalize=True)
        rows = [(name, float(cats.get(name, 0.0)), color) for _, _, name, color in theme.AQI_BANDS]
        rows = [r for r in rows if r[1] > 0]
        f2 = go.Figure(go.Bar(
            y=[r[0] for r in rows], x=[r[1] * 100 for r in rows], orientation="h",
            marker=dict(color=[r[2] for r in rows], cornerradius=3),
            text=[f"{r[1]:.0%}" for r in rows], textposition="outside", cliponaxis=False,
            textfont=dict(color=p.ink, size=12), hovertemplate="%{y}: %{x:.1f}% of hours<extra></extra>"))
        theme.style(f2, height=300, legend=False, hover="closest", xtitle="Share of hours (%)")
        f2.update_yaxes(autorange="reversed", showgrid=False)
        f2.update_xaxes(showspikes=False, range=[0, max(r[1] for r in rows) * 118 if rows else 100])
        ui.chart_title("Hours by AQI category", f"Share of hours in the last {period}.")
        ui.show(f2, key="aq_categories")
    with b:
        h = obs.assign(hour=obs["time"].dt.hour, wd=obs["time"].dt.dayofweek)
        grid = h.pivot_table(index="wd", columns="hour", values="aqi", aggfunc="mean").reindex(range(7))
        f3 = go.Figure(go.Heatmap(z=grid.values, x=list(grid.columns), y=WEEKDAYS, colorscale=theme.sequential_scale(),
                                  colorbar=dict(title=dict(text="AQI", side="right"), thickness=10, outlinewidth=0),
                                  xgap=2, ygap=2, hovertemplate="%{y} %{x}:00 - mean AQI %{z:.0f}<extra></extra>"))
        theme.style(f3, height=300, legend=False, hover="closest", xtitle=f"Hour of day ({D.tz_label()})")
        f3.update_yaxes(autorange="reversed", showgrid=False)
        f3.update_xaxes(showspikes=False, dtick=3)
        ui.chart_title("Weekly pattern", "Mean AQI by weekday and hour of day.")
        ui.show(f3, key="aq_weekly")

    # ---------------------------------------------------------------- pollutants
    pols = [c for c in D.POLLUTANTS if c in obs and obs[c].notna().any()]
    if pols:
        ui.section("Pollutant concentrations", "Daily means in µg/m³ (from OpenWeather air-pollution data). "
                   "Each panel has its own scale.")
        d = obs.set_index("time")[pols].resample("D").mean()
        rows_n = int(np.ceil(len(pols) / 3))
        f4 = make_subplots(rows=rows_n, cols=3, shared_xaxes=True, vertical_spacing=0.16, horizontal_spacing=0.06,
                           subplot_titles=[D.LABELS[c] for c in pols])
        for i, c in enumerate(pols):
            f4.add_trace(go.Scatter(x=d.index, y=d[c], name=D.LABELS[c], line=dict(color=p.series[0], width=1.8),
                                    hovertemplate=D.LABELS[c] + " %{y:.1f} µg/m³<extra></extra>"),
                         row=i // 3 + 1, col=i % 3 + 1)
        theme.style(f4, height=220 * rows_n + 40, legend=False, top=30)
        f4.update_annotations(font=dict(size=12.5, color=p.ink))
        ui.show(f4, key="aq_pollutants", data=d.round(1).reset_index().rename(columns={"time": "Date"}))

    # ---------------------------------------------------------------- source mix
    if "aqi_source" in obs:
        mix = obs["aqi_source"].fillna("unknown").value_counts(normalize=True)
        f5 = go.Figure(go.Bar(y=mix.index, x=mix.values * 100, orientation="h",
                              marker=dict(color=p.series[0], cornerradius=3), text=[f"{v:.0%}" for v in mix.values],
                              textposition="outside", cliponaxis=False, textfont=dict(color=p.ink),
                              hovertemplate="%{y}: %{x:.1f}% of hours<extra></extra>"))
        theme.style(f5, height=60 + 42 * len(mix), legend=False, hover="closest", xtitle="Share of hours (%)")
        f5.update_yaxes(showgrid=False)
        f5.update_xaxes(showspikes=False, range=[0, 118])
        ui.chart_title("Where the AQI value came from", "Source-priority fusion: AQICN, then OpenWeather, "
                       "then Open-Meteo. AQICN readings from stations more than 25 km away are ignored.")
        ui.show(f5, key="aq_sources")

"""Forecast explorer: one variable at a time, observed history, forecast evolution across runs."""
from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from . import data as D
from . import theme, ui

OPTIONS = {"AQI": "aqi", "Temperature": "temperature", "Precipitation": "precipitation",
           "Humidity": "humidity", "UV index": "uv_index", "Wind": "wind_speed"}
HISTORY = {12: "12 h", 24: "24 h", 48: "48 h", 72: "3 days", 168: "7 days"}


def _aqi_bands(fig: go.Figure, ymax: float) -> None:
    p = theme.palette()
    for lo, hi, name, color in theme.AQI_BANDS:
        if lo > ymax * 1.15:
            break
        fig.add_hrect(y0=lo, y1=min(hi, max(ymax * 1.15, lo + 1)), fillcolor=color,
                      opacity=0.10 if p.mode == "light" else 0.16, line_width=0, layer="below")
        fig.add_annotation(x=0, xref="paper", y=(lo + min(hi, ymax * 1.15)) / 2, text=name, showarrow=False,
                           xanchor="left", font=dict(size=10.5, color=p.ink2))


def render() -> None:
    ui.page_header("Forecast explorer", "Explore the 24-hour forecast",
                   "Choose a variable, compare with what was observed, and see how the forecast changed "
                   "from one hourly run to the next.")
    ledger = D.read("forecast_ledger", days=3)
    if ledger.empty:
        ui.no_data("No forecasts yet.")
        return
    runs = D.forecast_runs(ledger)

    c1, c2, c3, c4 = st.columns([3.2, 2.2, 2.2, 1.1], vertical_alignment="bottom")
    choice = c1.segmented_control("Variable", list(OPTIONS), default="Temperature", key="fx_var") or "Temperature"
    hist_h = c2.select_slider("Observed history", options=list(HISTORY), value=48, format_func=HISTORY.get,
                              key="fx_hist")
    max_prev = int(min(12, len(runs) - 1))
    n_prev = c3.slider("Earlier runs to overlay", 0, max(max_prev, 1), min(3, max_prev), key="fx_prev",
                       disabled=max_prev < 1,
                       help="Each hourly run re-forecasts the next 24 hours; overlaying earlier runs shows "
                            "how stable the forecast is.")
    show_table = c4.toggle("Table", key="fx_table")

    m = OPTIONS[choice]
    p = theme.palette()
    obs = D.observations(days=max(hist_h / 24, 1) + 1)
    fc = D.forecast_wide(ledger)
    stale = D.stale_since() is not None
    now = D.to_display(D.clock())
    fx = D.to_display(pd.Series(fc.index))

    # ---------------------------------------------------------------- summary tiles
    if m in fc:
        s = fc[m]
        t1, t2, t3, t4 = st.columns(4)
        if m == "precipitation":
            t1.metric("Total, last forecast" if stale else "Total, next 24 h", D.fmt(m, s.sum()), border=True)
            t2.metric("Wettest hour", D.fmt(m, s.max()), f"at {D.to_display(s.idxmax()):%a %H:%M}",
                      delta_arrow="off", delta_color="off", border=True)
            rp = fc.get("rain_probability", pd.Series(dtype=float))
            t3.metric("Peak chance of rain", f"{rp.max():.0f}%" if len(rp) else "-", border=True)
            t4.metric("Hours with rain expected", f"{int((s >= 0.1).sum())} of {len(s)}", border=True)
        else:
            t1.metric("Forecast peak", D.fmt(m, s.max()), f"at {D.to_display(s.idxmax()):%a %H:%M}",
                      delta_arrow="off", delta_color="off", border=True)
            t2.metric("Forecast low", D.fmt(m, s.min()), f"at {D.to_display(s.idxmin()):%a %H:%M}",
                      delta_arrow="off", delta_color="off", border=True)
            t3.metric("24-hour mean", D.fmt(m, s.mean()), border=True)
            if not obs.empty and m in obs:
                d = D.conv(m, float(s.iloc[-1])) - D.conv(m, float(obs[m].iloc[-1]))
                t4.metric("Change over the forecast" if stale else "Change from now to +24 h", f"{d:+.{D.decimals(m)}f} {D.unit(m)}".strip(), border=True)

    # ---------------------------------------------------------------- main chart
    fig = go.Figure()
    hist = obs[obs["timestamp"] >= D.clock() - pd.Timedelta(hours=hist_h)] if not obs.empty else obs
    ymax = 0.0
    if not hist.empty and m in hist:
        y = D.conv(m, hist[m].values)
        ymax = max(ymax, float(np.nanmax(y)))
        fig.add_trace(go.Scatter(x=hist["time"], y=y, name="Observed", line=dict(color=p.observed, width=2),
                                 hovertemplate="%{y:.1f}"))
    for i, rid in enumerate(runs["run_id"].iloc[1:n_prev + 1]):
        prev = D.forecast_wide(ledger, rid)
        if m not in prev:
            continue
        created = D.to_display(runs.loc[runs["run_id"] == rid, "created_at"].iloc[0])
        alpha = 0.55 - 0.4 * i / max(n_prev, 1)
        y = D.conv(m, prev[m].values)
        ymax = max(ymax, float(np.nanmax(y)))
        fig.add_trace(go.Scatter(x=D.to_display(pd.Series(prev.index)), y=y, name="Earlier runs",
                                 legendgroup="prev", showlegend=i == 0,
                                 line=dict(color=theme.hex_alpha(p.series[0], alpha), width=1.2),
                                 hovertemplate=f"run {created:%H:%M}: %{{y:.1f}}<extra></extra>"))
    if m in fc:
        y = D.conv(m, fc[m].values)
        ymax = max(ymax, float(np.nanmax(y)))
        if m == "precipitation":
            fig.add_trace(go.Bar(x=fx, y=y, name="Forecast", marker=dict(color=p.series[0], cornerradius=3),
                                 hovertemplate="%{y:.2f}"))
        else:
            fig.add_trace(go.Scatter(x=fx, y=y, name="Forecast, latest run", mode="lines+markers",
                                     line=dict(color=p.series[0], width=2), marker=dict(size=5),
                                     hovertemplate="%{y:.1f}"))
    if m == "aqi":
        _aqi_bands(fig, ymax)
    theme.now_marker(fig, now, label="last update" if stale else "now")
    theme.style(fig, height=430, ytitle=D.axis_title(m))
    if m in ("precipitation", "uv_index", "aqi"):
        fig.update_yaxes(rangemode="tozero")
    ui.chart_title(f"{D.LABELS[m]}: observed and forecast",
                   f"Times in {D.tz_label()}. The latest run is blue; earlier runs are fainter.")
    ui.show(fig, key=f"fx_main_{m}")

    # ---------------------------------------------------------------- variable-specific companions
    if m == "precipitation" and "rain_probability" in fc:
        f2 = go.Figure(go.Scatter(x=fx, y=fc["rain_probability"], name="Chance of rain", fill="tozeroy",
                                  line=dict(color=p.series[0], width=2),
                                  fillcolor=theme.hex_alpha(p.series[0], 0.12), hovertemplate="%{y:.0f}%"))
        theme.style(f2, height=240, legend=False, ytitle="Chance of rain (%)")
        f2.update_yaxes(range=[0, 100])
        ui.chart_title("Chance of rain", "Probability of at least 0.1 mm in the hour (from the deployed model).")
        ui.show(f2, key="fx_rainprob")
    if m == "wind_speed" and "wind_dir" in fc:
        a, b = st.columns([1.6, 1], gap="large")
        with a:
            spd = D.conv("wind_speed", fc["wind_speed"].values)
            f3 = go.Figure(go.Scatter(
                x=fx, y=spd, mode="markers", name="Wind",
                marker=dict(symbol="arrow", size=15, angle=((fc["wind_dir"].values + 180) % 360),
                            color=p.series[0], line=dict(width=0)),
                customdata=np.stack([fc["wind_dir"].values, [D.compass(d) for d in fc["wind_dir"].values]], axis=1),
                hovertemplate="%{y:.1f} " + D.unit("wind_speed") + ", from %{customdata[1]} (%{customdata[0]:.0f}°)"
                              "<extra></extra>"))
            theme.style(f3, height=300, legend=False, ytitle=D.axis_title("wind_speed"))
            f3.update_yaxes(rangemode="tozero")
            ui.chart_title("Wind direction by hour", "Arrows point where the wind blows to; height is speed.")
            ui.show(f3, key="fx_wind_arrows")
        with b:
            w = pd.DataFrame({"sector": [D.compass(d) for d in fc["wind_dir"]],
                              "speed": D.conv("wind_speed", fc["wind_speed"].values)})
            rose = w.groupby("sector")["speed"].agg(["mean", "size"]).reindex(D.COMPASS).fillna(0)
            f4 = go.Figure(go.Barpolar(r=rose["mean"], theta=rose.index, marker_color=p.series[0],
                                       customdata=rose["size"],
                                       hovertemplate="%{theta}: %{r:.1f} " + D.unit("wind_speed") +
                                                     " mean, %{customdata} h<extra></extra>"))
            theme.style(f4, height=300, legend=False, hover="closest")
            f4.update_layout(polar=dict(bgcolor=p.surface, angularaxis=dict(direction="clockwise", rotation=90,
                                                                            gridcolor=p.grid, linecolor=p.axis),
                                        radialaxis=dict(gridcolor=p.grid, linecolor=p.axis, angle=90,
                                                        tickfont=dict(size=10))))
            ui.chart_title("Wind rose, last forecast" if stale else "Wind rose, next 24 h", "Mean speed by direction the wind comes from.")
            ui.show(f4, key="fx_wind_rose")

    # ---------------------------------------------------------------- hourly table
    table = fc.copy()
    table.index = D.to_display(pd.Series(table.index)).dt.strftime("%a %d %b %H:%M")
    out = pd.DataFrame(index=table.index)
    for col in ["aqi", "temperature", "precipitation", "rain_probability", "humidity", "uv_index", "wind_speed"]:
        if col in table:
            name = f"{D.LABELS[col]} ({D.unit(col)})" if D.unit(col) else D.LABELS[col]
            out[name] = np.round(D.conv(col, table[col].values), D.decimals(col))
    if "wind_dir" in table:
        out["Wind from"] = [f"{D.compass(d)} ({d:.0f}°)" for d in table["wind_dir"]]
    out = out.reset_index().rename(columns={"index": f"Time ({D.tz_label()})", "target_time": f"Time ({D.tz_label()})"})
    if show_table:
        ui.section("Hourly forecast", f"Latest run, generated {D.age_text(runs['created_at'].iloc[0])}.")
        st.dataframe(out, hide_index=True, width="stretch")
    st.download_button("Download hourly forecast (CSV)", D.csv_bytes(out), file_name="agentweather_forecast.csv",
                       mime="text/csv", icon=":material/download:")

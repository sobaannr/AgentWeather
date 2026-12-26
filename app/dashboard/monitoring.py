"""Monitoring: data drift (PSI), model drift and live forecast accuracy."""
from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from agentweather import config
from agentweather.agents.history import retrain_count

from . import data as D
from . import theme, ui

ACC_METRICS = ["aqi", "temperature", "humidity", "uv_index", "wind_speed", "precipitation"]


def _drift(drift: pd.DataFrame) -> None:
    p = theme.palette()
    data = drift[drift["drift_type"] == "data"].copy()
    model = drift[drift["drift_type"] == "model"].copy()
    ev = drift[drift["drift_detected"] > 0]
    t = st.columns(4)
    t[0].metric("Drift checks", f"{len(drift)}", border=True)
    t[1].metric("Checks over threshold", f"{len(ev)}", border=True)
    now_rows = data.sort_values("timestamp").drop_duplicates("metric", keep="last")
    t[2].metric("Features drifting now", f"{int((now_rows['drift_detected'] > 0).sum())}", border=True)
    t[3].metric("Retraining triggered", f"{retrain_count(drift)}", border=True,
                help="Training runs requested by the Drift Agent in this period.")

    if not data.empty:
        a, b = st.columns([1, 1.35], gap="large")
        with a:
            thr = st.slider("PSI threshold (what-if)", 0.05, 1.0, float(config.PSI_THRESHOLD), 0.05, key="mon_thr",
                            help=f"The Drift Agent uses {config.PSI_THRESHOLD}. Move the slider to see which "
                                 "features would cross a different threshold. 0.1 = minor shift, 0.25 = major shift.")
            latest = (data.sort_values("timestamp").drop_duplicates("metric", keep="last")
                      .loc[lambda d: d["timestamp"] >= d["timestamp"].max() - pd.Timedelta(hours=2)]
                      .sort_values("score"))
            over = latest["score"] > thr
            f = go.Figure(go.Bar(
                y=[D.LABELS.get(m, m) for m in latest["metric"]], x=latest["score"], orientation="h",
                marker=dict(color=[theme.STATUS["critical"] if o else p.series[0] for o in over], cornerradius=3),
                text=["over threshold" if o else "" for o in over], textposition="outside", cliponaxis=False,
                textfont=dict(color=p.ink2, size=11),
                customdata=latest["detail"], hovertemplate="%{y}: PSI %{x:.3f}<br>%{customdata}<extra></extra>"))
            f.add_vline(x=thr, line_width=1, line_color=p.ink2)
            theme.style(f, height=90 + 30 * len(latest), legend=False, hover="closest", xtitle="PSI")
            f.update_yaxes(showgrid=False)
            f.update_xaxes(showspikes=False, range=[0, max(float(latest["score"].max()), thr) * 1.35])
            ui.chart_title("Latest data-drift check",
                           "Population stability index of the last 7 days vs the same calendar month in training.")
            ui.show(f, key="mon_psi_latest", data=latest[["metric", "score", "threshold", "detail"]])
        with b:
            hm = data.assign(time=D.to_display(data["timestamp"]).dt.strftime("%d %b %H:%M"))
            grid = hm.pivot_table(index="metric", columns="time", values="score", aggfunc="max")
            grid = grid[sorted(grid.columns, key=lambda s: pd.to_datetime(s, format="%d %b %H:%M"))]
            f2 = go.Figure(go.Heatmap(z=grid.values, x=list(grid.columns), y=[D.LABELS.get(m, m) for m in grid.index],
                                      colorscale=theme.sequential_scale(), xgap=2, ygap=2,
                                      colorbar=dict(title=dict(text="PSI", side="right"), thickness=10, outlinewidth=0),
                                      hovertemplate="%{y} at %{x}: PSI %{z:.3f}<extra></extra>"))
            theme.style(f2, height=90 + 30 * len(grid), legend=False, hover="closest")
            f2.update_yaxes(showgrid=False)
            f2.update_xaxes(showspikes=False, nticks=8)
            ui.chart_title("PSI history by feature", "One column per check. Darker means larger shift.")
            ui.show(f2, key="mon_psi_heatmap")

    ui.section("Model drift", "Recent 24-hour-ahead RMSE from the Forecast Ledger divided by the validation RMSE. "
               f"Above {config.MODEL_DRIFT_RATIO} the Drift Agent requests retraining.")
    if model.empty:
        ui.empty("Model drift needs at least 24 hours of forecasts that can be checked against observations.")
    else:
        f3 = go.Figure()
        for i, (m, d) in enumerate(model.sort_values("timestamp").groupby("metric", sort=False)):
            f3.add_trace(go.Scatter(x=D.to_display(d["timestamp"]), y=d["score"], name=D.LABELS.get(m, m),
                                    line=dict(color=p.series[i % 8], width=2), hovertemplate="%{y:.2f}"))
        f3.add_hline(y=config.MODEL_DRIFT_RATIO, line_width=1, line_color=p.ink2)
        f3.add_annotation(x=1, xref="paper", y=config.MODEL_DRIFT_RATIO, text="retraining threshold",
                          showarrow=False, xanchor="right", yanchor="bottom", font=dict(size=11, color=p.ink2))
        theme.style(f3, height=320, ytitle="Recent RMSE / validation RMSE")
        ui.show(f3, key="mon_model_drift", data=model[["timestamp", "metric", "score", "threshold", "detail"]])

    ui.section("Drift events")
    if ev.empty:
        ui.empty("No drift detected in this period.")
    else:
        st.dataframe(ev.sort_values("timestamp", ascending=False)[
            ["timestamp", "metric", "drift_type", "score", "threshold", "action", "detail"]],
            hide_index=True, width="stretch")


def _accuracy() -> None:
    p = theme.palette()
    led = D.read("forecast_ledger", days=15)
    obs = D.observations(days=15)
    if led.empty or obs.empty:
        ui.empty("Forecast accuracy needs at least a day of forecasts.")
        return
    c1, c2 = st.columns([3, 2], vertical_alignment="bottom")
    m = c1.segmented_control("Variable", ACC_METRICS, default="aqi", format_func=lambda x: D.SHORT.get(x, x),
                             key="mon_acc_var") or "aqi"
    horizon = c2.select_slider("Forecast lead time", options=list(range(1, 25)), value=24, key="mon_lead",
                               format_func=lambda h: f"{h} h ahead",
                               help="Compare forecasts made this many hours before the observation.")
    led = led[led["metric"] == m].copy()
    # Lead time = how long before the target hour the run that made the forecast started.
    lead = ((pd.to_datetime(led["target_time"]) - pd.to_datetime(led["created_at"])).dt.total_seconds() / 3600).round()
    led = led[lead == horizon]
    led = led.sort_values("created_at").drop_duplicates(["target_time"], keep="last").set_index("target_time")
    actual = obs.set_index("timestamp")[m] if m in obs else pd.Series(dtype=float)
    led["actual"] = actual.reindex(led.index)
    led = led.dropna(subset=["actual", "forecast"]).sort_index()
    if led.empty:
        ui.empty(f"No verified {horizon}-hour-ahead forecasts for this variable yet. "
                 "They appear once the forecast target times have been observed.")
        return
    fv, av = D.conv(m, led["forecast"].values), D.conv(m, led["actual"].values)
    err = fv - av
    t = st.columns(4)
    t[0].metric("MAE", f"{np.abs(err).mean():.{D.decimals(m)}f} {D.unit(m)}".strip(), border=True)
    t[1].metric("RMSE", f"{np.sqrt((err ** 2).mean()):.{D.decimals(m)}f} {D.unit(m)}".strip(), border=True)
    t[2].metric("Bias (forecast - observed)", f"{err.mean():+.{D.decimals(m)}f} {D.unit(m)}".strip(), border=True)
    t[3].metric("Verified forecasts", f"{len(led)}", border=True)

    x = D.to_display(pd.Series(led.index))
    a, b = st.columns([1.7, 1], gap="large")
    with a:
        f = go.Figure([
            go.Scatter(x=x, y=av, name="Observed", line=dict(color=p.observed, width=2), hovertemplate="%{y:.1f}"),
            go.Scatter(x=x, y=fv, name=f"Forecast made {horizon} h earlier", line=dict(color=p.series[0], width=2),
                       hovertemplate="%{y:.1f}"),
        ])
        theme.style(f, height=330, ytitle=D.axis_title(m))
        ui.chart_title("Forecast vs observed over time")
        tbl = pd.DataFrame({f"Time ({D.tz_label()})": x, "Observed": np.round(av, 2), "Forecast": np.round(fv, 2),
                            "Error": np.round(err, 2)})
        ui.show(f, key="mon_acc_ts", data=tbl)
    with b:
        lo, hi = float(min(av.min(), fv.min())), float(max(av.max(), fv.max()))
        f2 = go.Figure([
            go.Scatter(x=[lo, hi], y=[lo, hi], mode="lines", name="Perfect forecast",
                       line=dict(color=p.axis, width=1), hoverinfo="skip"),
            go.Scatter(x=av, y=fv, mode="markers", name="Hours",
                       marker=dict(size=8, color=p.series[0], opacity=0.75, line=dict(width=2, color=p.surface)),
                       hovertemplate="observed %{x:.1f}<br>forecast %{y:.1f}<extra></extra>"),
        ])
        theme.style(f2, height=330, legend=False, hover="closest", xtitle="Observed", ytitle="Forecast")
        ui.chart_title("Calibration", "Points on the diagonal are perfect forecasts.")
        ui.show(f2, key="mon_acc_scatter")


def render() -> None:
    ui.page_header("Operations", "Drift and forecast accuracy",
                   "The Drift Agent checks in each pipeline run whether live data or model errors have moved away "
                   "from training conditions.")
    drift = D.read("drift_log", days=14)
    if drift.empty:
        ui.no_data("The Drift Agent has not logged any checks yet.")
    else:
        _drift(drift)
    ui.section("Live forecast accuracy", "Forecasts from the ledger matched with what was later observed.")
    _accuracy()

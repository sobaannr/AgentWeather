"""Data explorer (EDA): two years of fused hourly observations, any variable, any period."""
from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from . import data as D
from . import theme, ui

VARIABLES = ["aqi", "pm25", "pm10", "temperature", "humidity", "precipitation", "uv_index", "wind_speed",
             "pressure", "cloud_cover", "dew_point", "no2", "o3", "co", "so2"]
RESOLUTION = {"Hourly": None, "Daily": "D", "Weekly": "W", "Monthly": "MS"}
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def render() -> None:
    ui.page_header("Models and data", "Data explorer",
                   "Two years of hourly observations after source fusion and imputation - the data the models "
                   "are trained on.")
    obs = D.observations(days=None)
    if obs.empty:
        ui.no_data("No observations yet.")
        return
    avail = [v for v in VARIABLES if v in obs and obs[v].notna().any()]
    lo, hi = obs["time"].min().to_pydatetime(), obs["time"].max().to_pydatetime()

    c1, c2, c3 = st.columns([2, 2, 3], vertical_alignment="bottom")
    var = c1.selectbox("Variable", avail, index=avail.index("aqi") if "aqi" in avail else 0,
                       format_func=lambda v: D.LABELS.get(v, v), key="ex_var")
    other_opts = [v for v in avail if v != var]
    other = c2.selectbox("Compare with", other_opts,
                         index=other_opts.index("temperature") if "temperature" in other_opts else 0,
                         format_func=lambda v: D.LABELS.get(v, v), key="ex_other")
    res = c3.segmented_control("Resolution", list(RESOLUTION), default="Daily", key="ex_res") or "Daily"
    start, end = st.slider("Period", min_value=lo, max_value=hi, value=(max(lo, hi - pd.Timedelta(days=365)), hi),
                           format="DD MMM YYYY", key="ex_range")
    df = obs[(obs["time"] >= pd.Timestamp(start)) & (obs["time"] <= pd.Timestamp(end))]
    if df.empty:
        ui.empty("No observations in this period.")
        return
    p = theme.palette()
    s = pd.Series(D.conv(var, df[var].astype(float).values), index=df["time"])

    t = st.columns(5)
    t[0].metric("Mean", D.fmt(var, df[var].mean()), border=True)
    t[1].metric("Standard deviation", f"{s.std():.{D.decimals(var)}f}", border=True)
    t[2].metric("Range", f"{s.min():.{D.decimals(var)}f} to {s.max():.{D.decimals(var)}f}", border=True)
    t[3].metric("24-hour autocorrelation", f"{s.autocorr(24):.2f}", border=True,
                help="Correlation with the value 24 hours earlier: how much the naive baseline already explains.")
    share = D.imputed_share(df, var)
    t[4].metric("Hours imputed", f"{share:.1%}" if not np.isnan(share) else "-", border=True,
                help="Hours where this variable was filled by the documented imputation chain.")

    # ---------------------------------------------------------------- time series
    rule = RESOLUTION[res]
    ts = s.resample(rule).mean() if rule else s
    fig = go.Figure()
    if rule:
        band = s.resample(rule).agg(["min", "max"])
        fig.add_trace(go.Scatter(x=band.index, y=band["max"], line=dict(width=0), showlegend=False, hoverinfo="skip"))
        fig.add_trace(go.Scatter(x=band.index, y=band["min"], fill="tonexty", line=dict(width=0),
                                 fillcolor=theme.hex_alpha(p.series[0], 0.13), name="Hourly range",
                                 hoverinfo="skip"))
    fig.add_trace(go.Scatter(x=ts.index, y=ts.values, name=f"{res} mean" if rule else "Hourly value",
                             line=dict(color=p.series[0], width=2 if rule else 1.2), hovertemplate="%{y:.2f}"))
    theme.style(fig, height=360, ytitle=D.axis_title(var))
    ui.chart_title(f"{D.LABELS.get(var, var)} over time",
                   "Line: mean per period. Shaded band: lowest to highest hourly value in the period.")
    ui.show(fig, key="ex_ts", data=ts.round(3).reset_index().rename(columns={"time": "Time", 0: var}))

    # ---------------------------------------------------------------- distribution + seasonal heatmap
    a, b = st.columns(2, gap="large")
    with a:
        f2 = go.Figure(go.Histogram(x=s.dropna(), nbinsx=50, marker=dict(color=p.series[0], line=dict(width=1, color=p.surface)),
                                    hovertemplate="%{x}: %{y} hours<extra></extra>"))
        f2.add_vline(x=float(s.median()), line_width=1, line_color=p.ink2)
        f2.add_annotation(x=float(s.median()), y=1, yref="paper", text="median", showarrow=False, xanchor="left",
                          yanchor="top", xshift=4, font=dict(size=11, color=p.ink2))
        theme.style(f2, height=320, legend=False, hover="closest", xtitle=D.axis_title(var), ytitle="Hours")
        f2.update_xaxes(showspikes=False)
        ui.chart_title("Distribution", "Hourly values in the selected period.")
        ui.show(f2, key="ex_hist")
    with b:
        h = pd.DataFrame({"v": s.values, "hour": s.index.hour, "month": s.index.month})
        grid = h.pivot_table(index="month", columns="hour", values="v", aggfunc="mean")
        f3 = go.Figure(go.Heatmap(z=grid.values, x=list(grid.columns), y=[MONTHS[m - 1] for m in grid.index],
                                  colorscale=theme.sequential_scale(), xgap=2, ygap=2,
                                  colorbar=dict(title=dict(text=D.unit(var), side="right"), thickness=10, outlinewidth=0),
                                  hovertemplate="%{y}, %{x}:00 - mean %{z:.2f}<extra></extra>"))
        theme.style(f3, height=320, legend=False, hover="closest", xtitle=f"Hour of day ({D.tz_label()})")
        f3.update_yaxes(autorange="reversed", showgrid=False)
        f3.update_xaxes(showspikes=False, dtick=3)
        ui.chart_title("Daily cycle by month", "Mean value by hour of day and month: diurnal and seasonal structure.")
        ui.show(f3, key="ex_heat")

    # ---------------------------------------------------------------- relationship + correlations
    a, b = st.columns(2, gap="large")
    with a:
        pair = pd.DataFrame({"x": D.conv(other, df[other].astype(float).values), "y": s.values}).dropna()
        if len(pair) > 3:
            r = float(np.corrcoef(pair["x"], pair["y"])[0, 1])
            slope, icpt = np.polyfit(pair["x"], pair["y"], 1)
            xs = np.linspace(pair["x"].min(), pair["x"].max(), 50)
            f4 = go.Figure([
                go.Histogram2d(x=pair["x"], y=pair["y"], nbinsx=40, nbinsy=40, colorscale=theme.sequential_scale(),
                               colorbar=dict(title=dict(text="Hours", side="right"), thickness=10, outlinewidth=0),
                               hovertemplate="x %{x}<br>y %{y}<br>%{z} hours<extra></extra>"),
                go.Scatter(x=xs, y=slope * xs + icpt, mode="lines", name="Linear fit",
                           line=dict(color=p.series[7], width=2), hoverinfo="skip"),
            ])
            theme.style(f4, height=340, hover="closest", xtitle=D.axis_title(other), ytitle=D.axis_title(var))
            f4.update_xaxes(showspikes=False)
            ui.chart_title(f"{D.LABELS.get(var, var)} vs {D.LABELS.get(other, other)}",
                           f"Density of hourly pairs. Pearson r = {r:.2f}.")
            ui.show(f4, key="ex_pair")
    with b:
        cols = [c for c in ["aqi", "pm25", "temperature", "humidity", "precipitation", "uv_index", "wind_speed",
                            "pressure", "cloud_cover", "dew_point"] if c in df]
        corr = df[cols].astype(float).corr()
        names = [D.LABELS.get(c, c) for c in cols]
        f5 = go.Figure(go.Heatmap(z=corr.values, x=names, y=names, zmin=-1, zmax=1, colorscale=theme.diverging_scale(),
                                  xgap=2, ygap=2, text=np.round(corr.values, 2), texttemplate="%{text}",
                                  textfont=dict(size=10),
                                  colorbar=dict(title=dict(text="r", side="right"), thickness=10, outlinewidth=0),
                                  hovertemplate="%{y} vs %{x}: r = %{z:.2f}<extra></extra>"))
        theme.style(f5, height=340, legend=False, hover="closest")
        f5.update_yaxes(autorange="reversed", showgrid=False)
        f5.update_xaxes(showspikes=False, tickangle=-35)
        ui.chart_title("Correlation matrix", "Blue: move in opposite directions. Red: move together.")
        ui.show(f5, key="ex_corr")

    # ---------------------------------------------------------------- data quality
    ui.section("Data quality", "Share of hours where each variable was imputed, and which source supplied the "
               "weather fields.")
    a, b = st.columns(2, gap="large")
    with a:
        q = pd.Series({D.LABELS.get(c, c): D.imputed_share(df, c) for c in avail}).dropna().sort_values()
        f6 = go.Figure(go.Bar(y=q.index, x=q.values * 100, orientation="h", marker=dict(color=p.series[0], cornerradius=3),
                              hovertemplate="%{y}: %{x:.2f}% of hours imputed<extra></extra>"))
        theme.style(f6, height=80 + 22 * len(q), legend=False, hover="closest", xtitle="Hours imputed (%)")
        f6.update_yaxes(showgrid=False)
        f6.update_xaxes(showspikes=False)
        ui.show(f6, key="ex_quality")
    with b:
        if "weather_source" in df:
            mix = df["weather_source"].fillna("unknown").value_counts(normalize=True)
            f7 = go.Figure(go.Bar(y=mix.index, x=mix.values * 100, orientation="h",
                                  marker=dict(color=p.series[0], cornerradius=3), text=[f"{v:.0%}" for v in mix.values],
                                  textposition="outside", cliponaxis=False, textfont=dict(color=p.ink),
                                  hovertemplate="%{y}: %{x:.1f}% of hours<extra></extra>"))
            theme.style(f7, height=80 + 40 * len(mix), legend=False, hover="closest", xtitle="Share of hours (%)")
            f7.update_yaxes(showgrid=False)
            f7.update_xaxes(showspikes=False, range=[0, 118])
            ui.show(f7, key="ex_sources")

    export = df.drop(columns=["time"]).copy()
    st.download_button("Download selected period (CSV)", D.csv_bytes(export),
                       file_name=f"agentweather_observations_{start:%Y%m%d}_{end:%Y%m%d}.csv", mime="text/csv",
                       icon=":material/download:")

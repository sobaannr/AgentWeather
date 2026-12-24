"""Models: per-metric leaderboard of the three families, registry history and SHAP explanations."""
from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from . import data as D
from . import theme, ui

METRIC_ORDER = ["aqi", "temperature", "precipitation", "humidity", "uv_index", "wind"]
METRIC_NAME = {"aqi": "AQI", "temperature": "Temperature", "precipitation": "Precipitation",
               "humidity": "Humidity", "uv_index": "UV index", "wind": "Wind"}


def _leaderboard(mm: pd.DataFrame, run_id: str) -> None:
    p = theme.palette()
    pm = mm[(mm["training_run_id"] == run_id) & (mm["target"].str.startswith("_metric:"))].copy()
    if pm.empty:
        ui.empty("This training run did not log per-metric scores.")
        return
    pm["metric"] = pm["target"].str.replace("_metric:", "", regex=False)
    order = [m for m in METRIC_ORDER if m in set(pm["metric"])]
    deployed = pm[pm["selected"] > 0].set_index("metric")["model"].to_dict()
    fig = go.Figure()
    for fam in theme.FAMILY_ORDER:
        d = pm[pm["model"] == fam].set_index("metric").reindex(order)
        if d["rmse"].isna().all():
            continue
        fig.add_trace(go.Bar(
            x=[METRIC_NAME[m] for m in order], y=d["rmse"], name=theme.FAMILY_LABEL[fam],
            marker=dict(color=theme.family_color(fam), cornerradius=3),
            text=["deployed" if deployed.get(m) == fam else "" for m in order], textposition="outside",
            textfont=dict(color=p.ink, size=11), cliponaxis=False,
            hovertemplate="%{x} · " + theme.FAMILY_LABEL[fam] + ": %{y:.3f}<extra></extra>"))
    fig.add_hline(y=1.0, line_width=1, line_color=p.ink2)
    fig.add_annotation(x=1, xref="paper", y=1.0, text="naive baseline = 1.0", showarrow=False, xanchor="right",
                       yanchor="bottom", font=dict(size=11, color=p.ink2))
    theme.style(fig, height=380, hover="closest", ytitle="RMSE relative to the naive baseline")
    fig.update_layout(barmode="group")
    fig.update_xaxes(showspikes=False)
    ui.chart_title("Three model families per metric",
                   "Lower is better; below 1.0 beats repeating the value from 24 hours earlier. "
                   "The lowest bar for each metric is deployed.")
    tbl = pm.pivot_table(index="metric", columns="model", values="rmse").reindex(order).round(3)
    tbl.columns = [theme.FAMILY_LABEL.get(c, c) for c in tbl.columns]
    tbl.insert(0, "Deployed", [theme.FAMILY_LABEL.get(deployed.get(m, ""), "-") for m in order])
    tbl.index = [METRIC_NAME[m] for m in tbl.index]
    ui.show(fig, key="mdl_leaderboard", data=tbl.reset_index().rename(columns={"index": "Metric"}))


def _targets(mm: pd.DataFrame, run_id: str) -> None:
    cur = mm[(mm["training_run_id"] == run_id) & (~mm["target"].str.startswith("_"))]
    if cur.empty:
        return
    ui.section("Every model on every target", "Validation scores on the held-out last 30 days (time-based split).")
    score = st.segmented_control("Score", ["rmse", "mae", "r2"], default="rmse", key="mdl_score",
                                 format_func={"rmse": "RMSE", "mae": "MAE", "r2": "R²"}.get) or "rmse"
    piv = cur[cur["target"] != "wind_dir_deg"].pivot_table(index="target", columns="model", values=score)
    sel = cur[cur["selected"] > 0].set_index("target")["model"]
    cols = [c for c in ["baseline"] + theme.FAMILY_ORDER if c in piv.columns]
    piv = piv[cols].round(3)
    piv.columns = [theme.FAMILY_LABEL.get(c, c) for c in cols]
    piv.insert(0, "Deployed", sel.reindex(piv.index).map(lambda f: theme.FAMILY_LABEL.get(f, f)))
    better = "lower" if score in ("rmse", "mae") else "higher"
    st.dataframe(piv.reset_index().rename(columns={"target": "Target"}), hide_index=True, width="stretch")
    wd = cur[cur["target"] == "wind_dir_deg"]
    note = f"{'Lower' if better == 'lower' else 'Higher'} is better."
    if not wd.empty:
        note += " Wind direction circular MAE: " + ", ".join(
            f"{theme.FAMILY_LABEL.get(r.model, r.model)} {r.mae:.0f}°" for r in wd.itertuples()) + "."
    st.markdown(f"<div class='aw-muted'>{ui.esc(note)}</div>", unsafe_allow_html=True)


def _history(mm: pd.DataFrame) -> None:
    p = theme.palette()
    hist = mm[(mm["target"] == "_bundle")].sort_values("trained_at")
    if hist.empty:
        return
    ui.section("Training history", "Each daily or drift-triggered training run. A new bundle is promoted to the "
               "Model Registry only if it beats the current one on the same validation window.")
    sel = hist[hist["model"] == "selected"] if (hist["model"] == "selected").any() else hist
    x = D.to_display(sel["trained_at"])
    promoted = sel["promoted"] > 0
    fig = go.Figure([
        go.Scatter(x=x, y=sel["rmse"], mode="lines+markers", name="Relative RMSE of the trained bundle",
                   line=dict(color=p.series[0], width=2),
                   marker=dict(size=9, color=[p.series[0] if pr else p.surface for pr in promoted],
                               line=dict(width=2, color=p.series[0])),
                   customdata=np.stack([promoted.map({True: "promoted", False: "kept previous"}),
                                        sel["registry_version"].fillna(-1)], axis=1),
                   hovertemplate="%{y:.3f} · %{customdata[0]}<extra></extra>"),
    ])
    theme.style(fig, height=280, legend=False, hover="closest", ytitle="RMSE / baseline")
    ui.chart_title("Bundle score per training run", "Filled markers were promoted to the registry.")
    ui.show(fig, key="mdl_history", data=sel[["trained_at", "rmse", "promoted", "registry_version"]])


def _shap() -> None:
    p = theme.palette()
    sh = D.read("shap_importance")
    ui.section("Explainability (SHAP)", "Computed with a tree explainer on the Random Forest of each target. "
               "For metrics where another family is deployed, the forest acts as a surrogate explanation.")
    if sh.empty:
        ui.empty("SHAP values are computed after each training run.")
        return
    last = sh.sort_values("trained_at")["training_run_id"].iloc[-1]
    sh = sh[sh["training_run_id"] == last]
    c1, c2 = st.columns([2, 2], vertical_alignment="bottom")
    targets = sorted(sh["target"].unique())
    t = c1.selectbox("Target", targets, index=targets.index("aqi") if "aqi" in targets else 0, key="mdl_shap_t")
    top = c2.slider("Features shown", 5, 25, 12, key="mdl_shap_n")
    g = sh[(sh["target"] == t) & (sh["kind"] == "global")].nlargest(top, "value").sort_values("value")
    loc = sh[(sh["target"] == t) & (sh["kind"] == "local")]
    loc = loc.reindex(loc["value"].abs().sort_values(ascending=False).index).head(top).sort_values("value")
    a, b = st.columns(2, gap="large")
    with a:
        f = go.Figure(go.Bar(y=g["feature"], x=g["value"], orientation="h",
                             marker=dict(color=p.series[0], cornerradius=3),
                             hovertemplate="%{y}: mean |SHAP| %{x:.3f}<extra></extra>"))
        theme.style(f, height=120 + 24 * len(g), legend=False, hover="closest", xtitle="Mean |SHAP value|")
        f.update_yaxes(showgrid=False)
        f.update_xaxes(showspikes=False)
        ui.chart_title("Global importance", "Average impact of each feature on the forecast.")
        ui.show(f, key="mdl_shap_global", data=g[["feature", "value"]].sort_values("value", ascending=False))
    with b:
        if loc.empty:
            ui.empty("No local explanation stored for this target.")
        else:
            raises = loc["value"] > 0
            f2 = go.Figure()
            for flag, name, color in ((True, "Raises the forecast", p.series[7]),
                                      (False, "Lowers the forecast", p.series[0])):
                d = loc[raises == flag]
                f2.add_trace(go.Bar(
                    y=d["feature"] + " = " + d["feature_value"].round(2).astype(str), x=d["value"], orientation="h",
                    name=name, marker=dict(color=color, cornerradius=3),
                    hovertemplate="%{y}: %{x:+.3f}<extra></extra>"))
            theme.style(f2, height=120 + 24 * len(loc), hover="closest", xtitle="SHAP value")
            f2.update_layout(barmode="relative")
            f2.update_yaxes(showgrid=False, categoryorder="array",
                            categoryarray=list(loc["feature"] + " = " + loc["feature_value"].round(2).astype(str)))
            f2.update_xaxes(showspikes=False, zeroline=True, zerolinecolor=p.axis, zerolinewidth=1)
            ui.chart_title("Local explanation", "Why the model forecast what it did for the most recent hour at "
                           "training time.")
            ui.show(f2, key="mdl_shap_local", data=loc[["feature", "feature_value", "value"]])


def render() -> None:
    ui.page_header("Models and data", "Models",
                   "Three model families are trained for every metric each day; one is deployed per metric.")
    mm = D.read("model_metrics")
    if mm.empty:
        ui.no_data("No training run logged yet.")
        return
    run_id = mm.sort_values("trained_at")["training_run_id"].iloc[-1]
    b = mm[(mm["training_run_id"] == run_id) & (mm["target"] == "_bundle")]
    promoted = bool((b["promoted"] > 0).any()) if not b.empty else False
    trained_at = mm[mm["training_run_id"] == run_id]["trained_at"].max()
    reg = D.latest_promoted(mm)
    t = st.columns(4)
    t[0].metric("Latest training run", f"{D.to_display(trained_at):%d %b %H:%M}", D.age_text(trained_at),
                delta_arrow="off", delta_color="off", border=True)
    t[1].metric("Models trained", f"{mm[(mm['training_run_id'] == run_id) & mm['target'].str.startswith('_metric:')].shape[0]}",
                "3 families x 6 metrics", delta_arrow="off", delta_color="off", border=True)
    t[2].metric("Promoted to registry", "Yes" if promoted else "No",
                "beat the deployed bundle" if promoted else "current bundle still better", delta_arrow="off",
                delta_color="off", border=True)
    ver = reg.get("registry_version") if reg is not None else None
    t[3].metric("Deployed registry version", f"v{int(ver)}" if ver is not None and pd.notna(ver) else "-",
                border=True)
    _leaderboard(mm, run_id)
    _targets(mm, run_id)
    _history(mm)
    _shap()

"""AgentWeather dashboard (Streamlit). Reads everything from the Hopsworks Feature Store."""
from __future__ import annotations

import json
import os
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from plotly.subplots import make_subplots

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


def _secrets_to_env() -> bool:
    """On Streamlit Community Cloud the keys live in the app's Secrets box (st.secrets).
    Copy them into the environment before the package reads its configuration.
    Accepts top-level keys or keys inside one [section]. Returns True if anything new was set."""
    try:
        items = dict(st.secrets)
    except Exception:  # noqa: BLE001 - no secrets file locally: .env is used instead
        return False
    flat = {}
    for key, val in items.items():
        if hasattr(val, "items"):  # e.g. [hopsworks] section
            flat.update({k: v for k, v in val.items() if not hasattr(v, "items")})
        else:
            flat[key] = val
    changed = False
    for key, val in flat.items():
        key, val = str(key).strip().upper(), str(val).strip()
        if val and os.getenv(key) != val:
            os.environ[key] = val
            changed = True
    return changed


if _secrets_to_env() and "agentweather.config" in sys.modules:
    # Secrets were added or changed while the app was running: rebuild the configuration and
    # the store connection instead of keeping the one made without keys.
    import importlib

    for _mod in ("agentweather.config", "agentweather.store"):
        importlib.reload(sys.modules[_mod])
    st.cache_resource.clear()
    st.cache_data.clear()
from agentweather import config  # noqa: E402
from agentweather.aqi import aqi_category  # noqa: E402
from agentweather.store import get_store  # noqa: E402

st.set_page_config(page_title=f"AgentWeather - {config.CITY}", layout="wide")

LEVEL_COLOR = {"advisory": "#d9a400", "warning": "#e8590c", "danger": "#c92a2a"}
METRIC_INFO = {
    "aqi": ("Air Quality Index", "US AQI", "#7048e8"),
    "temperature": ("Temperature", "°C", "#e8590c"),
    "precipitation": ("Precipitation", "mm/h", "#1c7ed6"),
    "humidity": ("Humidity", "%", "#0ca678"),
    "uv_index": ("UV Index", "", "#f59f00"),
    "wind_speed": ("Wind speed", "m/s", "#495057"),
}
COMPASS = ["N", "NNE", "NE", "ENE", "E", "ESE", "SE", "SSE", "S", "SSW", "SW", "WSW", "W", "WNW", "NW", "NNW"]


# ----------------------------------------------------------------------------- data
@st.cache_resource(show_spinner="Connecting to the feature store...")
def store():
    return get_store()


@st.cache_data(ttl=600, show_spinner=False)
def read(name: str, days: float | None = None) -> pd.DataFrame:
    since = None
    if days is not None:
        since = pd.Timestamp(datetime.now(timezone.utc)).tz_localize(None) - pd.Timedelta(days=days)
    try:
        return store().read(name, since=since)
    except Exception as e:  # noqa: BLE001
        st.warning(f"Could not read `{name}`: {e}")
        return pd.DataFrame()


def local(ts) -> pd.Series:
    s = pd.to_datetime(ts)
    if isinstance(s, pd.Series):
        return s.dt.tz_localize("UTC").dt.tz_convert(config.TIMEZONE).dt.tz_localize(None)
    return s.tz_localize("UTC").tz_convert(config.TIMEZONE).tz_localize(None)


def compass(deg: float) -> str:
    return COMPASS[int((deg % 360) / 22.5 + 0.5) % 16]


def latest_forecast(ledger: pd.DataFrame) -> pd.DataFrame:
    if ledger.empty:
        return pd.DataFrame()
    run = ledger.sort_values("created_at")["run_id"].iloc[-1]
    wide = ledger[ledger["run_id"] == run].pivot_table(index="target_time", columns="metric", values="forecast")
    return wide.sort_index()


# ----------------------------------------------------------------------------- header
st.title(f"AgentWeather — {config.CITY}")
if store().backend != "hopsworks":
    st.error("Not connected to Hopsworks: no `HOPSWORKS_API_KEY` was found. On Streamlit Community Cloud add "
             "it under *Manage app → Settings → Secrets* as a top-level line, e.g. "
             '`HOPSWORKS_API_KEY = "..."`, then reboot the app.')
obs = read("weather_observations", days=3)
ledger = read("forecast_ledger", days=2)
fc = latest_forecast(ledger)
if obs.empty and fc.empty:
    st.info("No data yet. The hourly GitHub Action fills the feature store automatically - check back after "
            "its first run (about 15-30 minutes after the repository is pushed).")
    st.stop()

now_local = local(pd.Timestamp(datetime.now(timezone.utc)).tz_localize(None))
last_obs = obs.sort_values("timestamp").iloc[-1] if not obs.empty else None
st.caption(f"Local time {now_local:%a %d %b %Y %H:%M} ({config.TIMEZONE}) · latest observation "
           f"{local(last_obs['timestamp']):%H:%M} · forecasts generated hourly by the Forecast Agent"
           if last_obs is not None else "")

tabs = st.tabs(["Forecast & report", "Agent activity", "Drift & monitoring", "Models & SHAP", "EDA"])

# ============================================================== TAB 1: forecast & report
with tabs[0]:
    if not fc.empty:
        cols = st.columns(7)
        cards = [("aqi", "AQI"), ("temperature", "Temp °C"), ("precipitation", "Rain mm (24h)"),
                 ("rain_probability", "Rain chance"), ("humidity", "Humidity %"), ("uv_index", "UV max"),
                 ("wind_speed", "Wind m/s")]
        for col, (m, label) in zip(cols, cards):
            if m not in fc:
                continue
            s = fc[m]
            if m == "precipitation":
                col.metric(label, f"{s.sum():.1f}")
            elif m == "rain_probability":
                col.metric(label, f"{s.max():.0f}%")
            elif m == "temperature":
                col.metric(label, f"{s.max():.0f}° / {s.min():.0f}°",
                           delta=None if last_obs is None else f"now {last_obs['temperature']:.1f}°", delta_color="off")
            elif m == "wind_speed":
                col.metric(label, f"{s.max():.1f}", delta=f"from {compass(float(fc['wind_dir'].median()))}",
                           delta_color="off")
            elif m == "aqi":
                col.metric(label, f"{s.max():.0f}", delta=aqi_category(float(s.max())), delta_color="off")
            else:
                col.metric(label, f"{s.max():.0f}")

    reports = read("weather_reports", days=7)
    left, right = st.columns([3, 2])
    with right:
        st.subheader("Weather report")
        if reports.empty:
            st.info("The Weather Report Agent publishes daily and after new alerts.")
        else:
            r = reports.sort_values("created_at").iloc[-1]
            st.markdown(f"### {r['headline']}")
            st.markdown(r["body"])
            st.caption(f"Published {local(r['created_at']):%a %d %b %H:%M} · trigger: {r['trigger']} · "
                       f"written by: {'LLM' if r['source'] == 'llm' else 'template fallback'}")
    with left:
        st.subheader("Next 24 hours")
        if fc.empty:
            st.info("No forecast yet.")
        else:
            hist = obs.set_index("timestamp").sort_index() if not obs.empty else pd.DataFrame()
            fig = make_subplots(rows=3, cols=2, shared_xaxes=True, vertical_spacing=0.08,
                                subplot_titles=[METRIC_INFO[m][0] + (f" ({METRIC_INFO[m][1]})" if METRIC_INFO[m][1] else "")
                                                for m in METRIC_INFO],
                                specs=[[{}, {}], [{"secondary_y": True}, {}], [{}, {}]])
            pos = {"aqi": (1, 1), "temperature": (1, 2), "precipitation": (2, 1), "humidity": (2, 2),
                   "uv_index": (3, 1), "wind_speed": (3, 2)}
            fx = local(pd.Series(fc.index)).to_numpy()
            for m, (r_, c_) in pos.items():
                color = METRIC_INFO[m][2]
                if not hist.empty and m in hist:
                    h = hist[m].iloc[-36:]
                    fig.add_trace(go.Scatter(x=local(pd.Series(h.index)), y=h.values, name=f"{m} observed",
                                             line=dict(color="#adb5bd"), showlegend=False), row=r_, col=c_)
                if m == "precipitation":
                    fig.add_trace(go.Bar(x=fx, y=fc[m], name="rain mm", marker_color=color, showlegend=False),
                                  row=r_, col=c_)
                    fig.add_trace(go.Scatter(x=fx, y=fc["rain_probability"], name="rain %", showlegend=False,
                                             line=dict(color="#74c0fc", dash="dot")), row=r_, col=c_, secondary_y=True)
                else:
                    fig.add_trace(go.Scatter(x=fx, y=fc[m], name=f"{m} forecast", showlegend=False,
                                             line=dict(color=color, width=3)), row=r_, col=c_)
            fig.add_vline(x=now_local, line_dash="dash", line_color="#868e96")
            fig.update_layout(height=720, margin=dict(l=10, r=10, t=40, b=10))
            st.plotly_chart(fig, use_container_width=True)

            wc1, wc2 = st.columns(2)
            with wc1:
                wind = fc[["wind_speed", "wind_dir"]].copy()
                wind["dir"] = wind["wind_dir"].map(compass)
                rose = wind.groupby("dir", as_index=False)["wind_speed"].mean()
                f2 = px.bar_polar(rose, r="wind_speed", theta="dir", color="wind_speed",
                                  color_continuous_scale="Blues", title="Wind direction (next 24 h, mean speed m/s)",
                                  category_orders={"dir": COMPASS})
                f2.update_layout(height=340, margin=dict(l=10, r=10, t=50, b=10))
                st.plotly_chart(f2, use_container_width=True)
            with wc2:
                tbl = fc.copy()
                tbl.index = local(pd.Series(tbl.index)).dt.strftime("%a %H:%M")
                tbl["wind_dir"] = tbl["wind_dir"].map(lambda d: f"{d:.0f}° {compass(d)}")
                st.dataframe(tbl.round(1), height=340, use_container_width=True)

# ============================================================== TAB 2: agent activity
with tabs[1]:
    alerts = read("weather_alerts", days=7)
    runs = read("agent_runs", days=7)
    st.subheader("Active alerts")
    if alerts.empty or runs.empty:
        st.success("No alerts in the last 7 days.")
    else:
        last_run = runs.sort_values("started_at")["run_id"].iloc[-1]
        cur = alerts[alerts["run_id"] == last_run]
        if cur.empty:
            st.success("No hazards forecast for the next 24 hours.")
        else:
            cols = st.columns(3)
            for col, (aud, label) in zip(cols, [("general_public", "General public"),
                                                ("sensitive_groups", "Sensitive groups"),
                                                ("outdoor_workers", "Outdoor workers")]):
                col.markdown(f"**{label}**")
                sub = cur[cur["audience"] == aud]
                if sub.empty:
                    col.caption("No alerts for this group.")
                for _, a in sub.iterrows():
                    col.markdown(
                        f"<div style='border-left:5px solid {LEVEL_COLOR.get(a['level'], '#999')};padding:6px 10px;"
                        f"margin-bottom:8px;background:rgba(0,0,0,0.03)'><b>{a['level'].upper()} · {a['label']}</b>"
                        f"<br>{a['message']}<br><small>source: {a['source']}</small></div>", unsafe_allow_html=True)
        with st.expander("Alert history (7 days)"):
            h = alerts.sort_values("created_at", ascending=False)
            st.dataframe(h[["created_at", "level", "label", "audience", "peak_value", "peak_time", "source", "message"]],
                         use_container_width=True, hide_index=True)

    st.subheader("Agent runs")
    if not runs.empty:
        r = runs.sort_values("started_at", ascending=False)
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Runs (7 days)", len(r))
        c2.metric("Successful", f"{(r['status'] == 'ok').mean():.0%}")
        c3.metric("Reports published", int(r["report_generated"].sum()))
        c4.metric("Retrains triggered", int(r["retrain_triggered"].sum()))
        st.dataframe(r[["started_at", "status", "duration_s", "n_forecasts", "n_hazards", "new_alert",
                        "report_generated", "drift_detected", "retrain_triggered", "llm_calls", "llm_failures",
                        "model_version", "errors"]].head(48), use_container_width=True, hide_index=True)

    calls = read("agent_call_log", days=7)
    st.subheader("LLM calls")
    if calls.empty:
        st.info("No LLM calls logged yet.")
    else:
        c1, c2, c3 = st.columns(3)
        c1.metric("Calls (7 days)", len(calls))
        c2.metric("Success rate", f"{(calls['status'] == 'ok').mean():.0%}")
        ok = calls[calls["status"] == "ok"]
        c3.metric("Median latency", f"{ok['latency_s'].median():.2f}s" if not ok.empty else "-")
        st.plotly_chart(px.scatter(calls, x="timestamp", y="latency_s", color="status", symbol="agent",
                                   title="LLM call latency", height=300), use_container_width=True)
        for _, c in calls.sort_values("timestamp", ascending=False).head(10).iterrows():
            with st.expander(f"{c['timestamp']:%d %b %H:%M} · {c['agent']} · {c['model']} · {c['status']} · "
                             f"{c['latency_s']:.2f}s"):
                st.markdown("**Prompt**")
                st.code(c["prompt"][:4000])
                st.markdown("**Response**")
                st.code(c["response"][:4000] or c["error"])

    st.subheader("Failed agent calls")
    fails = read("agent_failure_log", days=14)
    if fails.empty:
        st.success("No failed calls in the last 14 days.")
    else:
        st.dataframe(fails.sort_values("timestamp", ascending=False)[["timestamp", "agent", "model", "status", "error",
                                                                     "latency_s", "attempt"]],
                     use_container_width=True, hide_index=True)

# ============================================================== TAB 3: drift & monitoring
with tabs[2]:
    drift = read("drift_log", days=14)
    st.subheader("Drift checks")
    if drift.empty:
        st.info("The Drift Agent has not logged any checks yet.")
    else:
        ev = drift[drift["drift_detected"] > 0]
        c1, c2, c3 = st.columns(3)
        c1.metric("Checks (14 days)", len(drift))
        c2.metric("Drift events", len(ev))
        c3.metric("Retraining triggered", int(ev["action"].str.contains("retrain_triggered").sum()) if not ev.empty else 0)
        for kind, title in (("data", "Data drift - PSI (live 7 days vs training)"),
                            ("model", "Model drift - recent RMSE / validation RMSE")):
            d = drift[drift["drift_type"] == kind]
            if d.empty:
                st.caption(f"No {kind}-drift checks yet" + (" (needs 24 h of verified forecasts)." if kind == "model" else "."))
                continue
            f = px.line(d, x="timestamp", y="score", color="metric", title=title, height=330)
            f.add_hline(y=float(d["threshold"].iloc[0]), line_dash="dash", line_color="red",
                        annotation_text="threshold")
            st.plotly_chart(f, use_container_width=True)
        st.markdown("**Drift events**")
        if ev.empty:
            st.success("No drift detected.")
        else:
            st.dataframe(ev.sort_values("timestamp", ascending=False)[["timestamp", "metric", "drift_type", "score",
                                                                      "threshold", "action", "detail"]],
                         use_container_width=True, hide_index=True)

    st.subheader("Forecast vs actual (24 h-ahead)")
    led = read("forecast_ledger", days=8)
    obs7 = read("weather_observations", days=8)
    if led.empty or obs7.empty:
        st.info("Needs at least a day of forecasts.")
    else:
        led = led.sort_values("created_at").drop_duplicates(["feature_time", "metric"], keep="last")
        act = obs7.set_index("timestamp")
        m = st.selectbox("Metric", ["aqi", "temperature", "humidity", "uv_index", "wind_speed", "precipitation"])
        sub = led[led["metric"] == m].set_index("target_time").sort_index()
        sub["actual"] = act[m].reindex(sub.index)
        sub = sub.dropna(subset=["actual"])
        if sub.empty:
            st.caption("No verified forecasts yet for this metric.")
        else:
            f = go.Figure([go.Scatter(x=local(pd.Series(sub.index)), y=sub["actual"], name="observed"),
                           go.Scatter(x=local(pd.Series(sub.index)), y=sub["forecast"], name="forecast (24 h ahead)")])
            f.update_layout(height=330, margin=dict(t=30))
            st.plotly_chart(f, use_container_width=True)
            err = sub["forecast"] - sub["actual"]
            c1, c2, c3 = st.columns(3)
            c1.metric("MAE", f"{err.abs().mean():.2f}")
            c2.metric("RMSE", f"{np.sqrt((err ** 2).mean()):.2f}")
            c3.metric("Bias", f"{err.mean():+.2f}")

# ============================================================== TAB 4: models & SHAP
with tabs[3]:
    mm = read("model_metrics")
    if mm.empty:
        st.info("No training run logged yet.")
    else:
        last = mm.sort_values("trained_at")["training_run_id"].iloc[-1]
        cur = mm[(mm["training_run_id"] == last) & (~mm["target"].str.startswith("_"))]
        info = mm[(mm["training_run_id"] == last) & (mm["target"] == "_bundle")]
        st.subheader("Validation metrics (time-based split, last 30 days held out)")
        st.caption(f"Training run `{last}` · promoted to registry: "
                   f"{'yes' if (info['promoted'] > 0).any() else 'no (current model is still better)'}")
        pm = mm[(mm["training_run_id"] == last) & (mm["target"].str.startswith("_metric:"))]
        if not pm.empty:
            st.markdown("**Model per metric** - three families trained per metric (SARIMAX = statistical, "
                        "Random Forest = classical ML, LSTM = deep learning); the lowest RMSE / baseline RMSE "
                        "is deployed. Below 1 means it beats the naive 24 h-ago baseline.")
            pm = pm.assign(metric=pm["target"].str.replace("_metric:", "", regex=False))
            ptab = pm.pivot_table(index="metric", columns="model", values="rmse")
            ptab["deployed model"] = pm[pm["selected"] > 0].set_index("metric")["model"].reindex(ptab.index)
            st.dataframe(ptab.round(3), use_container_width=True)
        st.markdown("**Every model on every target**")
        metric = st.radio("Metric", ["rmse", "mae", "r2"], horizontal=True)
        piv = cur[cur["target"] != "wind_dir_deg"].pivot_table(index="target", columns="model", values=metric)
        sel = cur[cur["selected"] > 0].set_index("target")["model"]
        piv["selected model"] = sel.reindex(piv.index)
        st.dataframe(piv.round(3), use_container_width=True)
        wd = cur[cur["target"] == "wind_dir_deg"]
        if not wd.empty:
            st.caption("Wind direction circular MAE (°): " +
                       ", ".join(f"{r.model} {r.mae:.0f}°" for r in wd.itertuples()))
        hist = mm[(mm["target"] == "_bundle") & (mm["model"] == "selected")].sort_values("trained_at")
        if len(hist) > 1:
            st.plotly_chart(px.line(hist, x="trained_at", y="rmse", markers=True, height=280,
                                    title="Relative RMSE of each new bundle (RMSE / naive baseline; lower is better)"),
                            use_container_width=True)

    st.subheader("Explainability (SHAP)")
    sh = read("shap_importance")
    if sh.empty:
        st.info("SHAP values are computed after each training run.")
    else:
        last = sh.sort_values("trained_at")["training_run_id"].iloc[-1]
        sh = sh[sh["training_run_id"] == last]
        t = st.selectbox("Target", sorted(sh["target"].unique()))
        c1, c2 = st.columns(2)
        g = sh[(sh["target"] == t) & (sh["kind"] == "global")].sort_values("value")
        l_ = sh[(sh["target"] == t) & (sh["kind"] == "local")].sort_values("value")
        c1.plotly_chart(px.bar(g, x="value", y="feature", orientation="h", height=480,
                               title=f"Global importance: mean |SHAP| ({g['model'].iloc[0] if len(g) else ''})"),
                        use_container_width=True)
        if not l_.empty:
            l_ = l_.assign(label=l_["feature"] + " = " + l_["feature_value"].round(2).astype(str),
                           sign=np.where(l_["value"] > 0, "raises forecast", "lowers forecast"))
            c2.plotly_chart(px.bar(l_, x="value", y="label", color="sign", orientation="h", height=480,
                                   title="Local explanation: latest hour at training time",
                                   color_discrete_map={"raises forecast": "#e8590c", "lowers forecast": "#1c7ed6"}),
                            use_container_width=True)

# ============================================================== TAB 5: EDA
with tabs[4]:
    full = read("weather_observations", days=400)
    if full.empty:
        st.info("No observations yet.")
    else:
        full = full.set_index("timestamp").sort_index()
        full.index = local(pd.Series(full.index)).to_numpy()
        m = st.selectbox("Metric ", ["aqi", "temperature", "precipitation", "humidity", "uv_index", "wind_speed",
                                     "wind_dir", "pm25"])
        s = full[m].astype(float)
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Mean", f"{s.mean():.2f}")
        c2.metric("Std", f"{s.std():.2f}")
        c3.metric("Lag-24h autocorr.", f"{s.autocorr(24):.2f}")
        c4.metric("Rows imputed", f"{(full['n_imputed'] > 0).mean():.1%}")
        a, b = st.columns(2)
        a.plotly_chart(px.line(s.resample("D").mean(), title="Daily mean", height=300), use_container_width=True)
        b.plotly_chart(px.histogram(s, nbins=60, title="Distribution", height=300), use_container_width=True)
        prof = full.assign(hour=full.index.hour, month=full.index.month)
        a.plotly_chart(px.box(prof, x="hour", y=m, title="Diurnal profile (local hour)", points=False, height=300),
                       use_container_width=True)
        b.plotly_chart(px.box(prof, x="month", y=m, title="Seasonal profile (month)", points=False, height=300),
                       use_container_width=True)
        corr = full[["aqi", "pm25", "temperature", "precipitation", "humidity", "uv_index", "wind_speed",
                     "pressure", "cloud_cover"]].corr()
        st.plotly_chart(px.imshow(corr, text_auto=".2f", color_continuous_scale="RdBu_r", zmin=-1, zmax=1,
                                  title="Correlation matrix", height=520), use_container_width=True)
        st.markdown("**Data sources & imputation**")
        c1, c2 = st.columns(2)
        c1.plotly_chart(px.pie(full, names="aqi_source", title="AQI source (source-priority fusion)", height=300),
                        use_container_width=True)
        c2.plotly_chart(px.pie(full, names="weather_source", title="Weather source", height=300),
                        use_container_width=True)

st.sidebar.markdown(f"### AgentWeather\n**City:** {config.CITY}  \n**Location:** {config.LAT:.3f}, {config.LON:.3f}")
st.sidebar.markdown("Fully automated: hourly ingestion + agents, daily training, drift-triggered retraining "
                    "(GitHub Actions) · Hopsworks feature store & model registry · LangGraph agents.")
repo = __import__("os").getenv("GITHUB_REPOSITORY")
if repo:
    st.sidebar.markdown(f"[Source code on GitHub](https://github.com/{repo})")

"""AgentWeather dashboard (Streamlit). Reads everything from the Hopsworks Feature Store.

Pages live in app/dashboard/; this file loads secrets, applies the theme, draws the sidebar and routes.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
for _p in (str(ROOT), str(Path(__file__).resolve().parent)):
    if _p not in sys.path:
        sys.path.insert(0, _p)


def _code_stamp() -> tuple:
    files = [*(ROOT / "app" / "dashboard").glob("*.py"), *(ROOT / "agentweather").rglob("*.py")]
    return tuple(sorted((str(f), f.stat().st_mtime_ns, f.stat().st_size) for f in files))


def _drop_outdated_code(stamp: tuple) -> None:
    """After a push Streamlit Community Cloud reruns this file but can keep the old versions of the
    modules it imports, which breaks the page until someone restarts the app. Forget them when any
    file has changed, so that they are imported again."""
    loaded = sys.modules.get("dashboard")
    if loaded is None or getattr(loaded, "code_stamp", None) == stamp:
        return
    for name in list(sys.modules):
        if name.split(".")[0] in ("dashboard", "agentweather"):
            sys.modules.pop(name, None)
    st.cache_resource.clear()
    st.cache_data.clear()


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


_stamp = _code_stamp()
_drop_outdated_code(_stamp)

if _secrets_to_env() and "agentweather.config" in sys.modules:
    # Secrets were added or changed while the app was running: rebuild the configuration and
    # the store connection instead of keeping the one made without keys.
    import importlib

    for _mod in ("agentweather.config", "agentweather.store"):
        importlib.reload(sys.modules[_mod])
    st.cache_resource.clear()
    st.cache_data.clear()

from agentweather import config  # noqa: E402

st.set_page_config(page_title=f"AgentWeather - {config.CITY}", layout="wide", initial_sidebar_state="expanded")

from dashboard import agents, air_quality, explorer, forecast, models, monitoring, overview  # noqa: E402
from dashboard import data as D  # noqa: E402
from dashboard import ui  # noqa: E402
from dashboard.nav import PAGES  # noqa: E402

sys.modules["dashboard"].code_stamp = _stamp

ui.inject_css()

PAGES.update({
    "overview": st.Page(overview.render, title="Overview", icon=":material/space_dashboard:", url_path="overview",
                        default=True),
    "forecast": st.Page(forecast.render, title="Forecast explorer", icon=":material/timeline:", url_path="forecast"),
    "air": st.Page(air_quality.render, title="Air quality", icon=":material/airwave:", url_path="air-quality"),
    "agents": st.Page(agents.render, title="Alerts and agents", icon=":material/notifications:", url_path="agents"),
    "monitoring": st.Page(monitoring.render, title="Drift and accuracy", icon=":material/monitor_heart:",
                          url_path="monitoring"),
    "models": st.Page(models.render, title="Models", icon=":material/model_training:", url_path="models"),
    "explorer": st.Page(explorer.render, title="Data explorer", icon=":material/query_stats:", url_path="explorer"),
})

with st.sidebar:
    st.markdown(f"<div class='aw-brand'>AgentWeather</div>"
                f"<div class='aw-brand-sub'>{ui.esc(config.CITY)} · {config.LAT:.3f}, {config.LON:.3f}</div>",
                unsafe_allow_html=True)

nav = st.navigation({
    "Forecasts": [PAGES["overview"], PAGES["forecast"], PAGES["air"]],
    "Operations": [PAGES["agents"], PAGES["monitoring"]],
    "Models and data": [PAGES["models"], PAGES["explorer"]],
}, position="top")

with st.sidebar:
    st.divider()
    st.segmented_control("Units", ["Metric", "Imperial"], default="Metric", key="units", width="stretch")
    st.segmented_control("Time zone", ["Local", "UTC"], default="Local", key="tz", width="stretch",
                         help=f"Local time is {config.TIMEZONE}.")
    if st.button("Refresh data", icon=":material/refresh:", width="stretch",
                 help="Data is cached for 5 minutes; refresh to load the latest hourly run now."):
        st.cache_data.clear()
        st.rerun()
    st.divider()
    st.markdown(
        "<div class='aw-muted' style='font-size:12.5px;line-height:1.5'>"
        "Ingestion and agents (scheduled hourly, though GitHub skips some runs), daily training and drift-triggered retraining run on GitHub Actions. "
        "Features, logs and models are stored in Hopsworks; agents are orchestrated with LangGraph.</div>",
        unsafe_allow_html=True)
    repo = os.getenv("GITHUB_REPOSITORY") or "sobaannr/AgentWeather"
    st.markdown(f"<div style='margin-top:10px;font-size:12.5px'><a href='https://github.com/{repo}' "
                f"target='_blank'>Source code</a> · <a href='https://github.com/{repo}/actions' "
                f"target='_blank'>Pipeline runs</a></div>", unsafe_allow_html=True)

if D.connected_backend() == "local":
    st.error("Not connected to Hopsworks: no `HOPSWORKS_API_KEY` was found. On Streamlit Community Cloud add "
             "it under Manage app, Settings, Secrets as a top-level line, for example "
             '`HOPSWORKS_API_KEY = "..."`.')

ui.stale_notice()
nav.run()

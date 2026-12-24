"""The dashboard stays useful when new data stops or the feature store cannot be reached."""
import os
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

pytest.importorskip("streamlit")
import streamlit as st  # noqa: E402
from streamlit.testing.v1 import AppTest  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "app"))
from dashboard import data as D  # noqa: E402

from agentweather import config  # noqa: E402
from agentweather.store import FEATURE_GROUPS, StoreReadError  # noqa: E402

PAGES = ["overview", "forecast", "air_quality", "agents", "monitoring", "models", "explorer"]


def tables(end: pd.Timestamp) -> dict[str, pd.DataFrame]:
    """Ten days of data that stop at ``end``."""
    hours = pd.date_range(end - pd.Timedelta(days=10), end, freq="h")
    rng = np.random.default_rng(0)
    obs = pd.DataFrame({c: rng.uniform(1, 90, len(hours)) for c in config.OBS_COLUMNS})
    obs = obs.assign(timestamp=hours, city="Lahore", aqi_source="openweather", weather_source="openmeteo", imputed="")
    metrics = D.PUBLIC_METRICS + ["rain_probability", "wind_dir"]
    ledger = pd.DataFrame([{"run_id": f"r{k}", "metric": m, "created_at": end - pd.Timedelta(hours=k),
                            "target_time": end + pd.Timedelta(hours=h - k), "forecast": 10.0 + h}
                           for k in (0, 5) for m in metrics for h in range(1, 25)])
    runs = pd.DataFrame({"run_id": ["r5", "r0"], "started_at": [end - pd.Timedelta(hours=5), end], "status": "ok",
                         "duration_s": 100.0, "retrain_triggered": 0.0, "n_hazards": 1.0, "llm_calls": 1.0,
                         "report_generated": 1.0})
    alerts = pd.DataFrame([{"alert_id": a, "run_id": "r0", "created_at": end, "audience": a, "level": "danger",
                            "label": "Hazardous air", "message": "Stay indoors", "peak_value": 400.0,
                            "peak_time": end, "start_time": end, "end_time": end + pd.Timedelta(hours=3),
                            "hazard_key": "aqi", "source": "llm"}
                           for a in ("general_public", "sensitive_groups", "outdoor_workers")])
    reports = pd.DataFrame([{"report_id": "p", "created_at": end, "headline": "Headline", "body": "Body",
                             "trigger": "daily", "source": "llm"}])
    return {"weather_observations": obs, "forecast_ledger": ledger, "agent_runs": runs, "weather_alerts": alerts,
            "weather_reports": reports}


class FakeStore:
    backend = "hopsworks"

    def __init__(self, data):
        self.data, self.down = data, False

    def read(self, name, since=None, strict=False):
        if self.down:
            raise StoreReadError("down")
        df = self.data.get(name, pd.DataFrame())
        return df if since is None or df.empty else df[df[FEATURE_GROUPS[name].event_time] >= since]


@pytest.fixture
def use(monkeypatch):
    def go(age: pd.Timedelta | None):
        st.cache_data.clear()
        st.cache_resource.clear()
        s = FakeStore({} if age is None else tables(D.utcnow().floor("h") - age))
        monkeypatch.setattr(D, "store", lambda: s)
        return s
    yield go
    st.cache_data.clear()
    st.cache_resource.clear()


def page(name: str) -> str:
    """Render one page the way the app does; return everything it wrote."""
    at = AppTest.from_string(f"from dashboard import ui, {name}\nui.stale_notice()\n{name}.render()",
                             default_timeout=40).run()
    assert not at.exception, at.exception
    return " ".join([str(m.value) for m in at.markdown] + [f"{m.label} {m.value}" for m in at.metric])


@pytest.mark.parametrize("name", PAGES)
def test_pages_with_live_data(use, name):
    use(pd.Timedelta(hours=1))
    assert D.stale_since() is None
    text = page(name)
    assert "Not live" not in text and "last update" not in text


@pytest.mark.parametrize("name", PAGES)
def test_pages_show_last_saved_data_with_a_notice(use, name):
    use(pd.Timedelta(days=6))
    text = page(name)
    assert "Not live" in text and "6 days ago" in text and "has not saved new data" in text
    if name in ("overview", "forecast", "air_quality", "agents"):
        assert "No data" not in text and "No forecasts yet" not in text and "No agent runs" not in text
    if name == "overview":
        assert "AQI at last update" in text and "AQI now" not in text
        assert "Last saved forecast" in text and "Next 24 hours" not in text
        assert "Alerts from the last run" in text and "Stay indoors" in text and "Headline" in text


def test_long_gaps_between_runs_are_still_live(use):
    use(pd.Timedelta(hours=D.STALE_HOURS - 2))
    assert D.stale_since() is None and not D.read("forecast_ledger", days=2).empty


def test_dead_agents_are_noticed_while_ingestion_works(use):
    s = use(pd.Timedelta(hours=1))
    s.data["agent_runs"] = tables(D.utcnow().floor("h") - pd.Timedelta(days=4))["agent_runs"]
    assert D.age(D.stale_since()) > pd.Timedelta(days=3)


@pytest.mark.parametrize("name", PAGES)
def test_unreachable_store_without_earlier_data(use, name):
    use(pd.Timedelta(hours=1)).down = True
    assert "cannot be reached" in page(name) or name in ("agents", "models")


def test_unreachable_store_keeps_the_last_good_read(use):
    s = use(pd.Timedelta(days=6))
    assert "Stay indoors" in page("overview")
    s.down = True
    st.cache_data.clear()  # what happens after five minutes
    text = page("overview")
    assert "Stay indoors" in text and "cannot be reached" in text


def test_an_empty_store_is_not_called_unreachable(use):
    use(None)
    text = page("overview")
    assert "No data in the feature store yet" in text and "Not live" not in text


def test_failed_login_is_explained_and_not_repeated_for_every_table(use, monkeypatch):
    use(None)
    tries = []

    def fail():
        tries.append(1)
        raise RuntimeError("login failed")
    monkeypatch.setattr(D, "store", fail)
    assert "cannot be reached" in page("overview")
    assert len(tries) == 1


def test_app_reloads_its_modules_when_the_code_changes(tmp_path):
    """Streamlit Cloud reruns the main file after a push but can keep the old modules in memory."""
    root = Path(__file__).resolve().parents[1]
    code = f"""
import os
import subprocess
import sys
from streamlit.testing.v1 import AppTest
at = AppTest.from_file(r"{root / 'app' / 'streamlit_app.py'}", default_timeout=60).run()
assert not at.exception, at.exception
first = sys.modules["dashboard.data"]
at.run()
assert sys.modules["dashboard.data"] is first  # unchanged code is kept
del first.connected_backend, sys.modules["dashboard"].code_stamp  # what an old version looks like
at.run()
assert not at.exception, at.exception
assert sys.modules["dashboard.data"] is not first
"""
    env = {**os.environ, "AW_STORE": "local", "AW_LOCAL_DATA_DIR": str(tmp_path)}
    r = subprocess.run([sys.executable, "-c", code], env=env, cwd=root, capture_output=True, text=True, timeout=150)
    assert r.returncode == 0, r.stderr[-2000:]

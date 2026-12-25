"""Counting agent runs and restoring reports from the logs."""
import json

import pandas as pd

from agentweather import config
from agentweather.agents import alert_agent, history

NOW = pd.Timestamp("2026-12-20 12:00")
TEXT = "**Clear skies**\n\n" + " ".join(["word"] * 80)


def tables():
    metrics = ["aqi", "temperature", "precipitation", "rain_probability", "humidity", "uv_index", "wind_speed", "wind_dir"]
    starts = {"kept": NOW - pd.Timedelta(days=3), "lost": NOW - pd.Timedelta(days=2),
              "broken": NOW - pd.Timedelta(days=1), "running": NOW - pd.Timedelta(minutes=5)}
    ledger = pd.DataFrame([{"run_id": r, "created_at": t, "metric": m, "forecast": 10.0 + h,
                            "target_time": t.floor("h") + pd.Timedelta(hours=h)}
                           for r, t in starts.items() for m in metrics for h in range(1, 25)])
    runs = pd.DataFrame({"run_id": ["kept", "lost"], "started_at": [starts["kept"], starts["lost"]],
                         "status": ["ok", "ok"], "new_alert": [0.0, 1.0]})
    calls = pd.DataFrame([
        {"run_id": "kept", "agent": "report_agent", "status": "ok", "response": TEXT, "timestamp": starts["kept"]},
        {"run_id": "lost", "agent": "report_agent", "status": "error", "response": "", "timestamp": starts["lost"]},
        {"run_id": "lost", "agent": "report_agent", "status": "ok", "response": TEXT, "timestamp": starts["lost"]},
        {"run_id": "lost", "agent": "alert_agent", "status": "ok", "response": "{}", "timestamp": starts["lost"]},
        {"run_id": "broken", "agent": "report_agent", "status": "ok", "response": "too short", "timestamp": NOW}])
    return {"forecast_ledger": ledger, "agent_runs": runs, "agent_call_log": calls,
            "weather_reports": pd.DataFrame({"run_id": ["kept"], "report_id": ["kept"]})}


class Store:
    def __init__(self, data):
        self.data, self.inserted = data, []

    def read(self, name, **k):
        return self.data[name]

    def insert(self, name, df, **k):
        self.inserted.append((name, df))
        self.data[name] = pd.concat([self.data[name], df], ignore_index=True)


def test_runs_that_broke_off_count_as_started():
    t = tables()
    assert history.run_outcomes(t["agent_runs"], t["forecast_ledger"], NOW) == (3, 2)  # not the one still running
    assert history.run_outcomes(pd.DataFrame(), pd.DataFrame(), NOW) == (0, 0)


def test_retraining_is_counted_once_per_run():
    drift = pd.DataFrame({"run_id": ["a", "a", "b", "c"], "action": ["x+retrain_triggered"] * 3 + ["none"]})
    assert history.retrain_count(drift) == 2 and history.retrain_count(pd.DataFrame()) == 0


def test_unsaved_reports_are_restored_once():
    s = Store(tables())
    assert history.recover_reports(s) == 1
    name, df = s.inserted[0]
    r = df.iloc[0]
    assert name == "weather_reports" and r["report_id"] == "lost" and r["trigger"] == "new_alert"
    assert r["headline"] == "Clear skies" and r["body"].startswith("word") and r["created_at"] == NOW - pd.Timedelta(days=2)
    assert json.loads(r["summary_json"])["temperature_c"]["max"] == 34.0
    assert history.recover_reports(s) == 0 and len(s.inserted) == 1


def test_units_are_readable():
    assert config.UNITS["temperature"] == "\u00b0C"
    h = {"level": "warning", "label": "Freezing temperatures", "metric": "temperature", "peak_value": -1.0,
         "start_time": str(NOW), "end_time": str(NOW)}
    assert "-1.0 \u00b0C" in alert_agent._template(h, "general_public")

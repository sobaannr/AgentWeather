"""Agent performance report (alert quality, drift detection, LLM failures, forecast skill)
-> reports/agent_performance.md.  Runs daily in CI.  Usage: python -m pipelines.agent_report"""
from pipelines._common import setup_logging

setup_logging()

from datetime import datetime, timezone  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from agentweather import config  # noqa: E402
from agentweather.agents.history import recover_reports, retrain_count, run_outcomes  # noqa: E402
from agentweather.agents.rules import heat_index_c  # noqa: E402
from agentweather.store import get_store  # noqa: E402

DAYS = 30


def verify_alerts(alerts: pd.DataFrame, obs: pd.DataFrame) -> pd.DataFrame:
    """An alert is 'verified' if the observed values crossed its threshold inside its window."""
    if alerts.empty or obs.empty:
        return pd.DataFrame()
    o = obs.set_index("timestamp").sort_index()
    o["heat_index"] = heat_index_c(o["temperature"], o["humidity"])
    a = alerts.drop_duplicates(["run_id", "hazard_key"]).copy()
    now = o.index.max()
    rows = []
    for _, r in a.iterrows():
        if r["end_time"] > now:
            continue  # window not finished yet
        win = o.loc[r["start_time"] - pd.Timedelta(hours=2): r["end_time"] + pd.Timedelta(hours=2)]
        var = r["hazard_key"].split(":")[1]
        col = {"precipitation_24h": "precipitation", "rain_probability": "precipitation"}.get(var, var)
        if win.empty or col not in win:
            continue
        s = win[col]
        if var == "precipitation_24h":
            hit = s.sum() >= r["threshold"]
        elif var == "rain_probability":
            hit = (s >= config.RAIN_THRESHOLD_MM).any()
        elif ":low:" in r["hazard_key"]:
            hit = (s <= r["threshold"]).any()
        else:
            hit = (s >= r["threshold"]).any()
        rows.append({"hazard_key": r["hazard_key"], "level": r["level"], "verified": bool(hit)})
    return pd.DataFrame(rows)


def main() -> None:
    store = get_store()
    try:
        recover_reports(store)
    except Exception as e:  # noqa: BLE001 - the performance report must not depend on this
        print(f"Could not recover unsaved weather reports: {type(e).__name__}: {e}")
    since = pd.Timestamp(datetime.now(timezone.utc)).tz_localize(None) - pd.Timedelta(days=DAYS)
    runs, alerts = store.read("agent_runs", since=since), store.read("weather_alerts", since=since)
    calls, fails = store.read("agent_call_log", since=since), store.read("agent_failure_log", since=since)
    drift, obs = store.read("drift_log", since=since), store.read("weather_observations", since=since)
    ledger, reports = store.read("forecast_ledger", since=since), store.read("weather_reports", since=since)

    md = [f"# Agent performance - last {DAYS} days ({config.CITY})", "",
          f"_Generated automatically {datetime.now(timezone.utc):%Y-%m-%d %H:%M} UTC._", ""]
    md += ["## Agent runs", ""]
    if runs.empty:
        md += ["No runs yet.", ""]
    else:
        started, ok_runs = run_outcomes(runs, ledger, pd.Timestamp(datetime.now(timezone.utc)).tz_localize(None))
        md += [f"- Runs: {started} started, {ok_runs} finished without errors ({ok_runs / started:.1%}), "
               f"{started - len(runs)} broke off before the end; median duration {runs['duration_s'].median():.1f}s",
               f"- Reports published: {len(reports)} "
               f"({len(reports[reports['trigger'] == 'new_alert']) if not reports.empty else 0} triggered by new alerts)", ""]

    md += ["## Alert quality", ""]
    if alerts.empty:
        md += ["No alerts were raised.", ""]
    else:
        md += [f"- Alert messages: {len(alerts)} ({alerts['hazard_key'].nunique()} distinct hazards); "
               f"LLM-written {(alerts['source'] == 'llm').mean():.1%}, template fallback {(alerts['source'] == 'template').mean():.1%}",
               "- By level: " + ", ".join(f"{k}: {v}" for k, v in alerts["level"].value_counts().items())]
        ver = verify_alerts(alerts, obs)
        if not ver.empty:
            md.append(f"- **Verification (precision)**: {ver['verified'].mean():.1%} of {len(ver)} finished alert "
                      f"windows saw the hazard actually observed.")
            for lvl, g in ver.groupby("level"):
                md.append(f"  - {lvl}: {g['verified'].mean():.1%} of {len(g)}")
        md.append("")

    md += ["## Drift detection", ""]
    if drift.empty:
        md += ["No drift checks logged.", ""]
    else:
        ev = drift[drift["drift_detected"] > 0]
        md += [f"- Checks (one per metric and run): {len(drift)}; drift events: {len(ev)} "
               f"(data {int((ev['drift_type'] == 'data').sum())}, model {int((ev['drift_type'] == 'model').sum())})",
               f"- Retraining runs triggered: {retrain_count(drift)}"]
        for (t, m), g in drift.groupby(["drift_type", "metric"]):
            md.append(f"  - {t}/{m}: latest score {g.sort_values('timestamp')['score'].iloc[-1]:.3f} "
                      f"(threshold {g['threshold'].iloc[0]}), max {g['score'].max():.3f}")
        md.append("")

    md += ["## LLM calls and failures", ""]
    if calls.empty:
        md += ["No LLM calls logged.", ""]
    else:
        ok = calls[calls["status"] == "ok"]
        md += [f"- Calls: {len(calls)}; success {len(ok) / len(calls):.1%}; failures {len(fails)}",
               f"- Latency (successful): median {ok['latency_s'].median():.2f}s, p95 {ok['latency_s'].quantile(.95):.2f}s"
               if not ok.empty else "- No successful calls",
               "- Calls by agent: " + ", ".join(f"{k}: {v}" for k, v in calls["agent"].value_counts().items())]
        if not fails.empty:
            md.append("- Failure reasons: " + "; ".join(
                f"{e[:80]} ({n})" for e, n in fails["error"].str.split("\n").str[0].value_counts().head(5).items()))
        md.append("")

    md += ["## Live forecast skill (24 h ahead, verified against observations)", ""]
    if ledger.empty or obs.empty:
        md += ["Not enough data yet.", ""]
    else:
        led = ledger.sort_values("created_at").drop_duplicates(["feature_time", "metric"], keep="last")
        act = obs.set_index("timestamp")
        md += ["| metric | n | MAE | RMSE | bias |", "|---|---|---|---|---|"]
        for m in ["aqi", "temperature", "precipitation", "humidity", "uv_index", "wind_speed"]:
            s = led[led["metric"] == m].set_index("target_time")
            y = act[m].reindex(s.index) if m in act else pd.Series(dtype=float)
            e = (s["forecast"] - y).dropna()
            if len(e):
                md.append(f"| {m} | {len(e)} | {e.abs().mean():.2f} | {np.sqrt((e ** 2).mean()):.2f} | {e.mean():+.2f} |")
        md.append("")
    config.REPORTS_DIR.mkdir(exist_ok=True)
    (config.REPORTS_DIR / "agent_performance.md").write_text("\n".join(md), encoding="utf-8")
    print("\n".join(md))


if __name__ == "__main__":
    main()

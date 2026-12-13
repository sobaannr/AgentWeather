# Agent performance - last 30 days (Lahore)

_Generated automatically 2026-12-13 02:17 UTC._

## Agent runs

- Runs: 5; successful: 100.0%; median duration 463.5s
- Reports published: 2 (1 triggered by new alerts)

## Alert quality

- Alert messages: 20 (2 distinct hazards); LLM-written 100.0%, template fallback 0.0%
- By level: danger: 15, advisory: 5
- **Verification (precision)**: 50.0% of 6 finished alert windows saw the hazard actually observed.
  - advisory: 100.0% of 3
  - danger: 0.0% of 3

## Drift detection

- Checks: 46; drift events: 30 (data 29, model 1)
- Retraining runs triggered: 12
  - data/aqi: latest score 8.392 (threshold 0.25), max 8.392
  - data/humidity: latest score 0.234 (threshold 0.25), max 0.344
  - data/pm25: latest score 7.296 (threshold 0.25), max 7.738
  - data/precipitation: latest score 0.000 (threshold 0.25), max 0.000
  - data/pressure: latest score 3.008 (threshold 0.25), max 3.023
  - data/temperature: latest score 0.616 (threshold 0.25), max 1.706
  - data/uv_index: latest score 0.051 (threshold 0.25), max 0.070
  - data/wind_speed: latest score 0.673 (threshold 0.25), max 0.695
  - model/aqi: latest score 0.749 (threshold 1.5), max 0.749
  - model/humidity: latest score 0.392 (threshold 1.5), max 0.392
  - model/precipitation: latest score 1.121 (threshold 1.5), max 1.121
  - model/temperature: latest score 2.234 (threshold 1.5), max 2.234
  - model/uv_index: latest score 0.825 (threshold 1.5), max 0.825
  - model/wind_speed: latest score 0.875 (threshold 1.5), max 0.875

## LLM calls and failures

- Calls: 9; success 100.0%; failures 0
- Latency (successful): median 1.36s, p95 1.75s
- Calls by agent: alert_agent: 6, report_agent: 3

## Live forecast skill (24 h ahead, verified against observations)

| metric | n | MAE | RMSE | bias |
|---|---|---|---|---|
| aqi | 31 | 49.57 | 52.03 | +47.78 |
| temperature | 31 | 1.71 | 2.36 | +1.47 |
| precipitation | 31 | 0.09 | 0.16 | +0.09 |
| humidity | 31 | 2.29 | 2.72 | -0.35 |
| uv_index | 31 | 0.10 | 0.22 | +0.08 |
| wind_speed | 31 | 0.37 | 0.50 | +0.06 |

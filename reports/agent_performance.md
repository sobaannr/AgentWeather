# Agent performance - last 30 days (Lahore)

_Generated automatically 2026-12-12 10:25 UTC._

## Agent runs

- Runs: 4; successful: 100.0%; median duration 365.0s
- Reports published: 1 (1 triggered by new alerts)

## Alert quality

- Alert messages: 16 (2 distinct hazards); LLM-written 100.0%, template fallback 0.0%
- By level: danger: 12, advisory: 4
- **Verification (precision)**: 100.0% of 3 finished alert windows saw the hazard actually observed.
  - advisory: 100.0% of 3

## Drift detection

- Checks: 32; drift events: 24 (data 24, model 0)
- Retraining runs triggered: 6
  - data/aqi: latest score 8.299 (threshold 0.25), max 8.299
  - data/humidity: latest score 0.267 (threshold 0.25), max 0.344
  - data/pm25: latest score 7.738 (threshold 0.25), max 7.738
  - data/precipitation: latest score 0.000 (threshold 0.25), max 0.000
  - data/pressure: latest score 3.023 (threshold 0.25), max 3.023
  - data/temperature: latest score 1.051 (threshold 0.25), max 1.706
  - data/uv_index: latest score 0.051 (threshold 0.25), max 0.070
  - data/wind_speed: latest score 0.617 (threshold 0.25), max 0.695

## LLM calls and failures

- Calls: 7; success 100.0%; failures 0
- Latency (successful): median 1.36s, p95 1.76s
- Calls by agent: alert_agent: 5, report_agent: 2

## Live forecast skill (24 h ahead, verified against observations)

| metric | n | MAE | RMSE | bias |
|---|---|---|---|---|
| aqi | 16 | 50.97 | 54.37 | +50.97 |
| temperature | 16 | 2.78 | 3.18 | +2.73 |
| precipitation | 16 | 0.13 | 0.21 | +0.13 |
| humidity | 16 | 2.88 | 3.24 | -1.50 |
| uv_index | 16 | 0.18 | 0.30 | +0.15 |
| wind_speed | 16 | 0.48 | 0.63 | +0.36 |

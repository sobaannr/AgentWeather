# Agent performance - last 30 days (Lahore)

_Generated automatically 2026-12-18 07:06 UTC._

## Agent runs

- Runs: 15; successful: 100.0%; median duration 505.7s
- Reports published: 6 (1 triggered by new alerts)

## Alert quality

- Alert messages: 59 (2 distinct hazards); LLM-written 100.0%, template fallback 0.0%
- By level: danger: 48, advisory: 11
- **Verification (precision)**: 66.7% of 21 finished alert windows saw the hazard actually observed.
  - advisory: 55.6% of 9
  - danger: 75.0% of 12

## Drift detection

- Checks: 186; drift events: 86 (data 83, model 3)
- Retraining runs triggered: 40
  - data/aqi: latest score 6.719 (threshold 0.25), max 8.393
  - data/humidity: latest score 0.474 (threshold 0.25), max 1.089
  - data/pm25: latest score 5.965 (threshold 0.25), max 7.738
  - data/precipitation: latest score 0.000 (threshold 0.25), max 0.000
  - data/pressure: latest score 1.402 (threshold 0.25), max 3.099
  - data/temperature: latest score 0.807 (threshold 0.25), max 1.706
  - data/uv_index: latest score 0.009 (threshold 0.25), max 0.070
  - data/wind_speed: latest score 0.234 (threshold 0.25), max 0.695
  - model/aqi: latest score 1.052 (threshold 1.5), max 1.089
  - model/humidity: latest score 0.985 (threshold 1.5), max 0.985
  - model/precipitation: latest score 0.595 (threshold 1.5), max 1.121
  - model/temperature: latest score 1.364 (threshold 1.5), max 2.234
  - model/uv_index: latest score 1.429 (threshold 1.5), max 1.432
  - model/wind_speed: latest score 1.263 (threshold 1.5), max 1.282

## LLM calls and failures

- Calls: 23; success 100.0%; failures 0
- Latency (successful): median 1.03s, p95 1.80s
- Calls by agent: alert_agent: 16, report_agent: 7

## Live forecast skill (24 h ahead, verified against observations)

| metric | n | MAE | RMSE | bias |
|---|---|---|---|---|
| aqi | 156 | 60.47 | 66.75 | +56.62 |
| temperature | 156 | 1.12 | 1.55 | +0.30 |
| precipitation | 156 | 0.05 | 0.09 | +0.04 |
| humidity | 156 | 4.06 | 5.42 | +0.42 |
| uv_index | 156 | 0.12 | 0.28 | +0.00 |
| wind_speed | 156 | 0.47 | 0.61 | -0.05 |

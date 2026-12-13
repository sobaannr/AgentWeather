# Agent performance - last 30 days (Lahore)

_Generated automatically 2026-12-13 16:10 UTC._

## Agent runs

- Runs: 7; successful: 100.0%; median duration 471.4s
- Reports published: 2 (1 triggered by new alerts)

## Alert quality

- Alert messages: 28 (2 distinct hazards); LLM-written 100.0%, template fallback 0.0%
- By level: danger: 21, advisory: 7
- **Verification (precision)**: 62.5% of 8 finished alert windows saw the hazard actually observed.
  - advisory: 100.0% of 4
  - danger: 25.0% of 4

## Drift detection

- Checks: 74; drift events: 42 (data 39, model 3)
- Retraining runs triggered: 18
  - data/aqi: latest score 8.393 (threshold 0.25), max 8.393
  - data/humidity: latest score 0.243 (threshold 0.25), max 0.344
  - data/pm25: latest score 7.297 (threshold 0.25), max 7.738
  - data/precipitation: latest score 0.000 (threshold 0.25), max 0.000
  - data/pressure: latest score 3.081 (threshold 0.25), max 3.099
  - data/temperature: latest score 0.622 (threshold 0.25), max 1.706
  - data/uv_index: latest score 0.061 (threshold 0.25), max 0.070
  - data/wind_speed: latest score 0.559 (threshold 0.25), max 0.695
  - model/aqi: latest score 0.870 (threshold 1.5), max 0.877
  - model/humidity: latest score 0.500 (threshold 1.5), max 0.500
  - model/precipitation: latest score 0.924 (threshold 1.5), max 1.121
  - model/temperature: latest score 1.859 (threshold 1.5), max 2.234
  - model/uv_index: latest score 0.810 (threshold 1.5), max 0.829
  - model/wind_speed: latest score 1.055 (threshold 1.5), max 1.055

## LLM calls and failures

- Calls: 11; success 100.0%; failures 0
- Latency (successful): median 1.36s, p95 1.86s
- Calls by agent: alert_agent: 8, report_agent: 3

## Live forecast skill (24 h ahead, verified against observations)

| metric | n | MAE | RMSE | bias |
|---|---|---|---|---|
| aqi | 45 | 55.32 | 57.93 | +54.09 |
| temperature | 45 | 1.34 | 1.99 | +0.96 |
| precipitation | 45 | 0.08 | 0.13 | +0.08 |
| humidity | 45 | 2.55 | 3.48 | +0.24 |
| uv_index | 45 | 0.11 | 0.21 | +0.02 |
| wind_speed | 45 | 0.44 | 0.57 | +0.05 |

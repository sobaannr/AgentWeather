# Agent performance - last 30 days (Lahore)

_Generated automatically 2026-12-13 14:55 UTC._

## Agent runs

- Runs: 6; successful: 100.0%; median duration 467.4s
- Reports published: 2 (1 triggered by new alerts)

## Alert quality

- Alert messages: 24 (2 distinct hazards); LLM-written 100.0%, template fallback 0.0%
- By level: danger: 18, advisory: 6
- **Verification (precision)**: 62.5% of 8 finished alert windows saw the hazard actually observed.
  - advisory: 100.0% of 4
  - danger: 25.0% of 4

## Drift detection

- Checks: 60; drift events: 36 (data 34, model 2)
- Retraining runs triggered: 12
  - data/aqi: latest score 8.393 (threshold 0.25), max 8.393
  - data/humidity: latest score 0.233 (threshold 0.25), max 0.344
  - data/pm25: latest score 7.297 (threshold 0.25), max 7.738
  - data/precipitation: latest score 0.000 (threshold 0.25), max 0.000
  - data/pressure: latest score 3.099 (threshold 0.25), max 3.099
  - data/temperature: latest score 0.616 (threshold 0.25), max 1.706
  - data/uv_index: latest score 0.061 (threshold 0.25), max 0.070
  - data/wind_speed: latest score 0.598 (threshold 0.25), max 0.695
  - model/aqi: latest score 0.877 (threshold 1.5), max 0.877
  - model/humidity: latest score 0.479 (threshold 1.5), max 0.479
  - model/precipitation: latest score 0.946 (threshold 1.5), max 1.121
  - model/temperature: latest score 1.894 (threshold 1.5), max 2.234
  - model/uv_index: latest score 0.829 (threshold 1.5), max 0.829
  - model/wind_speed: latest score 1.035 (threshold 1.5), max 1.035

## LLM calls and failures

- Calls: 10; success 100.0%; failures 0
- Latency (successful): median 1.36s, p95 1.86s
- Calls by agent: alert_agent: 7, report_agent: 3

## Live forecast skill (24 h ahead, verified against observations)

| metric | n | MAE | RMSE | bias |
|---|---|---|---|---|
| aqi | 43 | 55.73 | 58.40 | +54.44 |
| temperature | 43 | 1.36 | 2.03 | +0.97 |
| precipitation | 43 | 0.08 | 0.14 | +0.08 |
| humidity | 43 | 2.40 | 3.33 | +0.25 |
| uv_index | 43 | 0.11 | 0.21 | +0.02 |
| wind_speed | 43 | 0.44 | 0.56 | +0.02 |

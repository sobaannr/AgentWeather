# Agent performance - last 30 days (Lahore)

_Generated automatically 2026-12-17 21:28 UTC._

## Agent runs

- Runs: 13; successful: 100.0%; median duration 528.6s
- Reports published: 5 (1 triggered by new alerts)

## Alert quality

- Alert messages: 51 (2 distinct hazards); LLM-written 100.0%, template fallback 0.0%
- By level: danger: 42, advisory: 9
- **Verification (precision)**: 66.7% of 21 finished alert windows saw the hazard actually observed.
  - advisory: 55.6% of 9
  - danger: 75.0% of 12

## Drift detection

- Checks: 158; drift events: 76 (data 73, model 3)
- Retraining runs triggered: 40
  - data/aqi: latest score 6.866 (threshold 0.25), max 8.393
  - data/humidity: latest score 0.461 (threshold 0.25), max 1.089
  - data/pm25: latest score 6.083 (threshold 0.25), max 7.738
  - data/precipitation: latest score 0.000 (threshold 0.25), max 0.000
  - data/pressure: latest score 1.455 (threshold 0.25), max 3.099
  - data/temperature: latest score 0.828 (threshold 0.25), max 1.706
  - data/uv_index: latest score 0.015 (threshold 0.25), max 0.070
  - data/wind_speed: latest score 0.244 (threshold 0.25), max 0.695
  - model/aqi: latest score 0.952 (threshold 1.5), max 1.089
  - model/humidity: latest score 0.948 (threshold 1.5), max 0.948
  - model/precipitation: latest score 0.599 (threshold 1.5), max 1.121
  - model/temperature: latest score 1.403 (threshold 1.5), max 2.234
  - model/uv_index: latest score 1.432 (threshold 1.5), max 1.432
  - model/wind_speed: latest score 1.279 (threshold 1.5), max 1.279

## LLM calls and failures

- Calls: 20; success 100.0%; failures 0
- Latency (successful): median 1.05s, p95 1.81s
- Calls by agent: alert_agent: 14, report_agent: 6

## Live forecast skill (24 h ahead, verified against observations)

| metric | n | MAE | RMSE | bias |
|---|---|---|---|---|
| aqi | 147 | 58.53 | 64.06 | +56.21 |
| temperature | 147 | 1.13 | 1.58 | +0.28 |
| precipitation | 147 | 0.05 | 0.10 | +0.04 |
| humidity | 147 | 4.02 | 5.37 | +0.17 |
| uv_index | 147 | 0.12 | 0.29 | +0.01 |
| wind_speed | 147 | 0.47 | 0.61 | -0.05 |

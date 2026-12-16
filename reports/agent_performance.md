# Agent performance - last 30 days (Lahore)

_Generated automatically 2026-12-16 00:33 UTC._

## Agent runs

- Runs: 9; successful: 100.0%; median duration 472.2s
- Reports published: 3 (1 triggered by new alerts)

## Alert quality

- Alert messages: 39 (2 distinct hazards); LLM-written 100.0%, template fallback 0.0%
- By level: danger: 30, advisory: 9
- **Verification (precision)**: 66.7% of 15 finished alert windows saw the hazard actually observed.
  - advisory: 71.4% of 7
  - danger: 62.5% of 8

## Drift detection

- Checks: 102; drift events: 54 (data 51, model 3)
- Retraining runs triggered: 30
  - data/aqi: latest score 7.856 (threshold 0.25), max 8.393
  - data/humidity: latest score 0.379 (threshold 0.25), max 0.379
  - data/pm25: latest score 6.746 (threshold 0.25), max 7.738
  - data/precipitation: latest score 0.000 (threshold 0.25), max 0.000
  - data/pressure: latest score 1.878 (threshold 0.25), max 3.099
  - data/temperature: latest score 0.347 (threshold 0.25), max 1.706
  - data/uv_index: latest score 0.061 (threshold 0.25), max 0.070
  - data/wind_speed: latest score 0.299 (threshold 0.25), max 0.695
  - model/aqi: latest score 1.089 (threshold 1.5), max 1.089
  - model/humidity: latest score 0.590 (threshold 1.5), max 0.590
  - model/precipitation: latest score 0.243 (threshold 1.5), max 1.121
  - model/temperature: latest score 1.019 (threshold 1.5), max 2.234
  - model/uv_index: latest score 0.531 (threshold 1.5), max 0.829
  - model/wind_speed: latest score 1.012 (threshold 1.5), max 1.055

## LLM calls and failures

- Calls: 14; success 100.0%; failures 0
- Latency (successful): median 1.24s, p95 1.84s
- Calls by agent: alert_agent: 10, report_agent: 4

## Live forecast skill (24 h ahead, verified against observations)

| metric | n | MAE | RMSE | bias |
|---|---|---|---|---|
| aqi | 102 | 62.23 | 67.36 | +61.09 |
| temperature | 102 | 1.11 | 1.58 | +0.48 |
| precipitation | 102 | 0.05 | 0.09 | +0.05 |
| humidity | 102 | 2.84 | 3.78 | +0.86 |
| uv_index | 102 | 0.08 | 0.17 | -0.02 |
| wind_speed | 102 | 0.43 | 0.54 | +0.06 |

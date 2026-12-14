# Agent performance - last 30 days (Lahore)

_Generated automatically 2026-12-14 06:40 UTC._

## Agent runs

- Runs: 7; successful: 100.0%; median duration 471.4s
- Reports published: 2 (1 triggered by new alerts)

## Alert quality

- Alert messages: 31 (2 distinct hazards); LLM-written 100.0%, template fallback 0.0%
- By level: danger: 24, advisory: 7
- **Verification (precision)**: 58.3% of 12 finished alert windows saw the hazard actually observed.
  - advisory: 71.4% of 7
  - danger: 40.0% of 5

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
| aqi | 60 | 61.50 | 66.03 | +60.40 |
| temperature | 60 | 1.19 | 1.80 | +0.77 |
| precipitation | 60 | 0.06 | 0.12 | +0.06 |
| humidity | 60 | 2.95 | 3.87 | +1.03 |
| uv_index | 60 | 0.09 | 0.19 | +0.00 |
| wind_speed | 60 | 0.42 | 0.53 | -0.04 |

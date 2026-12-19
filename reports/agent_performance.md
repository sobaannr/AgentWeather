# Agent performance - last 30 days (Lahore)

_Generated automatically 2026-12-19 06:52 UTC._

## Agent runs

- Runs: 19; successful: 100.0%; median duration 528.6s
- Reports published: 7 (1 triggered by new alerts)

## Alert quality

- Alert messages: 75 (2 distinct hazards); LLM-written 100.0%, template fallback 0.0%
- By level: danger: 60, advisory: 15
- **Verification (precision)**: 68.0% of 25 finished alert windows saw the hazard actually observed.
  - advisory: 50.0% of 10
  - danger: 80.0% of 15

## Drift detection

- Checks: 242; drift events: 108 (data 103, model 5)
- Retraining runs triggered: 51
  - data/aqi: latest score 6.582 (threshold 0.25), max 8.393
  - data/humidity: latest score 0.528 (threshold 0.25), max 1.089
  - data/pm25: latest score 5.795 (threshold 0.25), max 7.738
  - data/precipitation: latest score 0.000 (threshold 0.25), max 0.000
  - data/pressure: latest score 1.121 (threshold 0.25), max 3.099
  - data/temperature: latest score 0.795 (threshold 0.25), max 1.706
  - data/uv_index: latest score 0.004 (threshold 0.25), max 0.070
  - data/wind_speed: latest score 0.185 (threshold 0.25), max 0.695
  - model/aqi: latest score 1.176 (threshold 1.5), max 1.176
  - model/humidity: latest score 1.121 (threshold 1.5), max 1.121
  - model/precipitation: latest score 0.599 (threshold 1.5), max 1.121
  - model/temperature: latest score 1.580 (threshold 1.5), max 2.234
  - model/uv_index: latest score 1.406 (threshold 1.5), max 1.432
  - model/wind_speed: latest score 1.349 (threshold 1.5), max 1.349

## LLM calls and failures

- Calls: 28; success 100.0%; failures 0
- Latency (successful): median 0.96s, p95 1.80s
- Calls by agent: alert_agent: 20, report_agent: 8

## Live forecast skill (24 h ahead, verified against observations)

| metric | n | MAE | RMSE | bias |
|---|---|---|---|---|
| aqi | 175 | 63.78 | 72.02 | +59.01 |
| temperature | 175 | 1.21 | 1.64 | +0.13 |
| precipitation | 175 | 0.04 | 0.09 | +0.04 |
| humidity | 175 | 4.40 | 5.78 | +0.84 |
| uv_index | 175 | 0.11 | 0.27 | +0.00 |
| wind_speed | 175 | 0.49 | 0.63 | +0.03 |

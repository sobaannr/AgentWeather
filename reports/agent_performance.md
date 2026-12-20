# Agent performance - last 30 days (Lahore)

_Generated automatically 2026-12-20 07:01 UTC._

## Agent runs

- Runs: 25; successful: 100.0%; median duration 534.5s
- Reports published: 8 (1 triggered by new alerts)

## Alert quality

- Alert messages: 93 (2 distinct hazards); LLM-written 100.0%, template fallback 0.0%
- By level: danger: 78, advisory: 15
- **Verification (precision)**: 62.9% of 35 finished alert windows saw the hazard actually observed.
  - advisory: 33.3% of 15
  - danger: 85.0% of 20

## Drift detection

- Checks: 326; drift events: 144 (data 133, model 11)
- Retraining runs triggered: 57
  - data/aqi: latest score 6.410 (threshold 0.25), max 8.393
  - data/humidity: latest score 0.744 (threshold 0.25), max 1.089
  - data/pm25: latest score 5.566 (threshold 0.25), max 7.738
  - data/precipitation: latest score 0.000 (threshold 0.25), max 0.000
  - data/pressure: latest score 0.892 (threshold 0.25), max 3.099
  - data/temperature: latest score 0.789 (threshold 0.25), max 1.706
  - data/uv_index: latest score 0.004 (threshold 0.25), max 0.070
  - data/wind_speed: latest score 0.173 (threshold 0.25), max 0.695
  - model/aqi: latest score 1.262 (threshold 1.5), max 1.262
  - model/humidity: latest score 1.048 (threshold 1.5), max 1.133
  - model/precipitation: latest score 0.310 (threshold 1.5), max 1.121
  - model/temperature: latest score 1.658 (threshold 1.5), max 2.234
  - model/uv_index: latest score 0.717 (threshold 1.5), max 1.432
  - model/wind_speed: latest score 1.296 (threshold 1.5), max 1.349

## LLM calls and failures

- Calls: 35; success 100.0%; failures 0
- Latency (successful): median 0.82s, p95 1.80s
- Calls by agent: alert_agent: 26, report_agent: 9

## Live forecast skill (24 h ahead, verified against observations)

| metric | n | MAE | RMSE | bias |
|---|---|---|---|---|
| aqi | 204 | 63.50 | 72.52 | +57.29 |
| temperature | 204 | 1.21 | 1.62 | +0.02 |
| precipitation | 204 | 0.04 | 0.08 | +0.03 |
| humidity | 204 | 4.36 | 5.67 | +0.74 |
| uv_index | 204 | 0.10 | 0.25 | +0.00 |
| wind_speed | 204 | 0.48 | 0.61 | +0.07 |

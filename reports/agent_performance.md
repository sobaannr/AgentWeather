# Agent performance - last 30 days (Lahore)

_Generated automatically 2026-12-18 14:26 UTC._

## Agent runs

- Runs: 16; successful: 100.0%; median duration 517.2s
- Reports published: 6 (1 triggered by new alerts)

## Alert quality

- Alert messages: 63 (2 distinct hazards); LLM-written 100.0%, template fallback 0.0%
- By level: danger: 51, advisory: 12
- **Verification (precision)**: 68.2% of 22 finished alert windows saw the hazard actually observed.
  - advisory: 55.6% of 9
  - danger: 76.9% of 13

## Drift detection

- Checks: 200; drift events: 91 (data 88, model 3)
- Retraining runs triggered: 45
  - data/aqi: latest score 6.699 (threshold 0.25), max 8.393
  - data/humidity: latest score 0.398 (threshold 0.25), max 1.089
  - data/pm25: latest score 5.941 (threshold 0.25), max 7.738
  - data/precipitation: latest score 0.000 (threshold 0.25), max 0.000
  - data/pressure: latest score 1.838 (threshold 0.25), max 3.099
  - data/temperature: latest score 0.802 (threshold 0.25), max 1.706
  - data/uv_index: latest score 0.004 (threshold 0.25), max 0.070
  - data/wind_speed: latest score 0.213 (threshold 0.25), max 0.695
  - model/aqi: latest score 1.078 (threshold 1.5), max 1.089
  - model/humidity: latest score 1.031 (threshold 1.5), max 1.031
  - model/precipitation: latest score 0.595 (threshold 1.5), max 1.121
  - model/temperature: latest score 1.413 (threshold 1.5), max 2.234
  - model/uv_index: latest score 1.397 (threshold 1.5), max 1.432
  - model/wind_speed: latest score 1.250 (threshold 1.5), max 1.282

## LLM calls and failures

- Calls: 24; success 100.0%; failures 0
- Latency (successful): median 1.01s, p95 1.80s
- Calls by agent: alert_agent: 17, report_agent: 7

## Live forecast skill (24 h ahead, verified against observations)

| metric | n | MAE | RMSE | bias |
|---|---|---|---|---|
| aqi | 163 | 60.69 | 66.97 | +56.81 |
| temperature | 163 | 1.13 | 1.55 | +0.31 |
| precipitation | 163 | 0.04 | 0.09 | +0.04 |
| humidity | 163 | 4.17 | 5.60 | +0.35 |
| uv_index | 163 | 0.11 | 0.27 | +0.00 |
| wind_speed | 163 | 0.47 | 0.61 | -0.03 |

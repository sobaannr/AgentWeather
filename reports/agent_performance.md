# Agent performance - last 30 days (Lahore)

_Generated automatically 2026-12-24 23:00 UTC._

## Agent runs

- Runs: 30; successful: 100.0%; median duration 530.9s
- Reports published: 10 (2 triggered by new alerts)

## Alert quality

- Alert messages: 112 (3 distinct hazards); LLM-written 100.0%, template fallback 0.0%
- By level: danger: 93, advisory: 19
- **Verification (precision)**: 67.4% of 46 finished alert windows saw the hazard actually observed.
  - advisory: 29.4% of 17
  - danger: 89.7% of 29

## Drift detection

- Checks: 384; drift events: 171 (data 156, model 15)
- Retraining runs triggered: 63
  - data/aqi: latest score 2.904 (threshold 0.25), max 8.393
  - data/humidity: latest score 0.239 (threshold 0.25), max 1.089
  - data/pm25: latest score 3.444 (threshold 0.25), max 7.738
  - data/precipitation: latest score 0.000 (threshold 0.25), max 0.000
  - data/pressure: latest score 0.912 (threshold 0.25), max 3.099
  - data/temperature: latest score 0.312 (threshold 0.25), max 1.706
  - data/uv_index: latest score 0.029 (threshold 0.25), max 0.070
  - data/wind_speed: latest score 0.140 (threshold 0.25), max 0.695
  - model/aqi: latest score 1.287 (threshold 1.5), max 1.287
  - model/humidity: latest score 1.823 (threshold 1.5), max 1.823
  - model/precipitation: latest score 0.404 (threshold 1.5), max 1.121
  - model/temperature: latest score 1.578 (threshold 1.5), max 2.234
  - model/uv_index: latest score 0.363 (threshold 1.5), max 1.432
  - model/wind_speed: latest score 1.175 (threshold 1.5), max 1.349

## LLM calls and failures

- Calls: 42; success 100.0%; failures 0
- Latency (successful): median 0.83s, p95 1.79s
- Calls by agent: alert_agent: 31, report_agent: 11

## Live forecast skill (24 h ahead, verified against observations)

| metric | n | MAE | RMSE | bias |
|---|---|---|---|---|
| aqi | 243 | 64.00 | 74.81 | +58.02 |
| temperature | 243 | 1.33 | 1.74 | -0.28 |
| precipitation | 243 | 0.05 | 0.11 | +0.03 |
| humidity | 243 | 5.54 | 10.37 | +0.17 |
| uv_index | 243 | 0.10 | 0.25 | +0.02 |
| wind_speed | 243 | 0.53 | 0.66 | -0.02 |

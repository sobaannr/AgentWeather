# Agent performance - last 30 days (Lahore)

_Generated automatically 2026-12-28 08:42 UTC._

## Agent runs

- Runs: 53 started, 48 finished without errors (90.6%), 5 broke off before the end; median duration 501.3s
- Reports published: 14 (5 triggered by new alerts)

## Alert quality

- Alert messages: 181 (3 distinct hazards); LLM-written 100.0%, template fallback 0.0%
- By level: danger: 147, advisory: 34
- **Verification (precision)**: 80.5% of 77 finished alert windows saw the hazard actually observed.
  - advisory: 62.5% of 32
  - danger: 93.3% of 45

## Drift detection

- Checks (one per metric and run): 600; drift events: 306 (data 248, model 58)
- Retraining runs triggered: 12
  - data/aqi: latest score 0.802 (threshold 0.25), max 8.393
  - data/humidity: latest score 1.235 (threshold 0.25), max 1.235
  - data/pm25: latest score 2.376 (threshold 0.25), max 7.738
  - data/precipitation: latest score 0.000 (threshold 0.25), max 0.000
  - data/pressure: latest score 0.877 (threshold 0.25), max 3.099
  - data/temperature: latest score 0.301 (threshold 0.25), max 1.706
  - data/uv_index: latest score 0.306 (threshold 0.25), max 0.307
  - data/wind_speed: latest score 0.131 (threshold 0.25), max 0.695
  - model/aqi: latest score 1.207 (threshold 1.5), max 2.203
  - model/humidity: latest score 1.514 (threshold 1.5), max 1.823
  - model/precipitation: latest score 2.270 (threshold 1.5), max 12.047
  - model/temperature: latest score 1.692 (threshold 1.5), max 2.234
  - model/uv_index: latest score 1.140 (threshold 1.5), max 1.432
  - model/wind_speed: latest score 1.733 (threshold 1.5), max 2.256

## LLM calls and failures

- Calls: 63; success 100.0%; failures 0
- Latency (successful): median 0.73s, p95 1.67s
- Calls by agent: alert_agent: 49, report_agent: 14

## Live forecast skill (24 h ahead, verified against observations)

| metric | n | MAE | RMSE | bias |
|---|---|---|---|---|
| aqi | 324 | 66.02 | 79.63 | +33.25 |
| temperature | 324 | 1.30 | 1.73 | -0.01 |
| precipitation | 324 | 0.11 | 0.50 | -0.05 |
| humidity | 324 | 5.70 | 8.76 | -2.04 |
| uv_index | 324 | 0.12 | 0.26 | +0.04 |
| wind_speed | 324 | 0.55 | 0.69 | -0.05 |

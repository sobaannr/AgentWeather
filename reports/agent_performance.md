# Agent performance - last 30 days (Lahore)

_Generated automatically 2026-12-27 07:44 UTC._

## Agent runs

- Runs: 48 started, 43 finished without errors (89.6%), 5 broke off before the end; median duration 500.2s
- Reports published: 13 (5 triggered by new alerts)

## Alert quality

- Alert messages: 161 (3 distinct hazards); LLM-written 100.0%, template fallback 0.0%
- By level: danger: 132, advisory: 29
- **Verification (precision)**: 77.6% of 67 finished alert windows saw the hazard actually observed.
  - advisory: 57.1% of 28
  - danger: 92.3% of 39

## Drift detection

- Checks (one per metric and run): 530; drift events: 261 (data 218, model 43)
- Retraining runs triggered: 11
  - data/aqi: latest score 0.959 (threshold 0.25), max 8.393
  - data/humidity: latest score 1.077 (threshold 0.25), max 1.089
  - data/pm25: latest score 2.531 (threshold 0.25), max 7.738
  - data/precipitation: latest score 0.000 (threshold 0.25), max 0.000
  - data/pressure: latest score 1.104 (threshold 0.25), max 3.099
  - data/temperature: latest score 0.980 (threshold 0.25), max 1.706
  - data/uv_index: latest score 0.140 (threshold 0.25), max 0.140
  - data/wind_speed: latest score 0.191 (threshold 0.25), max 0.695
  - model/aqi: latest score 1.718 (threshold 1.5), max 2.203
  - model/humidity: latest score 1.612 (threshold 1.5), max 1.823
  - model/precipitation: latest score 8.438 (threshold 1.5), max 12.047
  - model/temperature: latest score 1.486 (threshold 1.5), max 2.234
  - model/uv_index: latest score 0.828 (threshold 1.5), max 1.432
  - model/wind_speed: latest score 1.843 (threshold 1.5), max 2.256

## LLM calls and failures

- Calls: 57; success 100.0%; failures 0
- Latency (successful): median 0.75s, p95 1.70s
- Calls by agent: alert_agent: 44, report_agent: 13

## Live forecast skill (24 h ahead, verified against observations)

| metric | n | MAE | RMSE | bias |
|---|---|---|---|---|
| aqi | 295 | 70.68 | 83.16 | +35.95 |
| temperature | 295 | 1.28 | 1.68 | -0.14 |
| precipitation | 295 | 0.12 | 0.52 | -0.05 |
| humidity | 295 | 5.69 | 8.88 | -1.99 |
| uv_index | 295 | 0.11 | 0.24 | +0.04 |
| wind_speed | 295 | 0.54 | 0.68 | -0.11 |

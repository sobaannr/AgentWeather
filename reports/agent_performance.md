# Agent performance - last 30 days (Lahore)

_Generated automatically 2026-12-26 07:46 UTC._

## Agent runs

- Runs: 43 started, 38 finished without errors (88.4%), 5 broke off before the end; median duration 504.1s
- Reports published: 13 (5 triggered by new alerts)

## Alert quality

- Alert messages: 141 (3 distinct hazards); LLM-written 100.0%, template fallback 0.0%
- By level: danger: 117, advisory: 24
- **Verification (precision)**: 72.7% of 55 finished alert windows saw the hazard actually observed.
  - advisory: 47.8% of 23
  - danger: 90.6% of 32

## Drift detection

- Checks (one per metric and run): 460; drift events: 216 (data 193, model 23)
- Retraining runs triggered: 11
  - data/aqi: latest score 1.218 (threshold 0.25), max 8.393
  - data/humidity: latest score 0.887 (threshold 0.25), max 1.089
  - data/pm25: latest score 2.746 (threshold 0.25), max 7.738
  - data/precipitation: latest score 0.000 (threshold 0.25), max 0.000
  - data/pressure: latest score 0.800 (threshold 0.25), max 3.099
  - data/temperature: latest score 1.012 (threshold 0.25), max 1.706
  - data/uv_index: latest score 0.070 (threshold 0.25), max 0.073
  - data/wind_speed: latest score 0.129 (threshold 0.25), max 0.695
  - model/aqi: latest score 2.150 (threshold 1.5), max 2.203
  - model/humidity: latest score 1.641 (threshold 1.5), max 1.823
  - model/precipitation: latest score 11.388 (threshold 1.5), max 12.047
  - model/temperature: latest score 1.216 (threshold 1.5), max 2.234
  - model/uv_index: latest score 0.629 (threshold 1.5), max 1.432
  - model/wind_speed: latest score 2.149 (threshold 1.5), max 2.256

## LLM calls and failures

- Calls: 52; success 100.0%; failures 0
- Latency (successful): median 0.78s, p95 1.73s
- Calls by agent: alert_agent: 39, report_agent: 13

## Live forecast skill (24 h ahead, verified against observations)

| metric | n | MAE | RMSE | bias |
|---|---|---|---|---|
| aqi | 271 | 71.82 | 84.47 | +37.59 |
| temperature | 271 | 1.24 | 1.66 | -0.31 |
| precipitation | 271 | 0.12 | 0.54 | -0.06 |
| humidity | 271 | 5.35 | 8.67 | -1.32 |
| uv_index | 271 | 0.10 | 0.24 | +0.03 |
| wind_speed | 271 | 0.53 | 0.67 | -0.14 |

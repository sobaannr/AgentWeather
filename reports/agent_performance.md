# Agent performance - last 30 days (Lahore)

_Generated automatically 2026-12-31 08:35 UTC._

## Agent runs

- Runs: 63 started, 56 finished without errors (88.9%), 6 broke off before the end; median duration 525.7s
- Reports published: 18 (7 triggered by new alerts)

## Alert quality

- Alert messages: 214 (3 distinct hazards); LLM-written 100.0%, template fallback 0.0%
- By level: danger: 174, advisory: 40
- **Verification (precision)**: 78.9% of 95 finished alert windows saw the hazard actually observed.
  - advisory: 61.5% of 39
  - danger: 91.1% of 56

## Drift detection

- Checks (one per metric and run): 726; drift events: 364 (data 291, model 73)
- Retraining runs triggered: 12
  - data/aqi: latest score 0.922 (threshold 0.25), max 8.393
  - data/humidity: latest score 0.378 (threshold 0.25), max 1.250
  - data/pm25: latest score 2.494 (threshold 0.25), max 7.738
  - data/precipitation: latest score 0.000 (threshold 0.25), max 0.000
  - data/pressure: latest score 1.244 (threshold 0.25), max 3.099
  - data/temperature: latest score 0.311 (threshold 0.25), max 1.706
  - data/uv_index: latest score 0.132 (threshold 0.25), max 0.307
  - data/wind_speed: latest score 0.246 (threshold 0.25), max 0.695
  - model/aqi: latest score 0.902 (threshold 1.5), max 2.203
  - model/humidity: latest score 1.721 (threshold 1.5), max 1.823
  - model/precipitation: latest score 0.113 (threshold 1.5), max 12.047
  - model/temperature: latest score 1.515 (threshold 1.5), max 2.234
  - model/uv_index: latest score 0.491 (threshold 1.5), max 1.432
  - model/wind_speed: latest score 1.400 (threshold 1.5), max 2.256

## LLM calls and failures

- Calls: 77; success 98.7%; failures 1
- Latency (successful): median 0.72s, p95 1.66s
- Calls by agent: alert_agent: 58, report_agent: 18, forecast_agent: 1
- Failure reasons: No recent features in the feature store (1)

## Live forecast skill (24 h ahead, verified against observations)

| metric | n | MAE | RMSE | bias |
|---|---|---|---|---|
| aqi | 392 | 63.13 | 76.80 | +35.90 |
| temperature | 392 | 1.25 | 1.65 | +0.14 |
| precipitation | 392 | 0.09 | 0.45 | -0.04 |
| humidity | 392 | 6.36 | 9.35 | -1.20 |
| uv_index | 392 | 0.10 | 0.23 | +0.03 |
| wind_speed | 392 | 0.55 | 0.70 | -0.11 |

# Agent performance - last 30 days (Lahore)

_Generated automatically 2027-01-01 08:50 UTC._

## Agent runs

- Runs: 67 started, 60 finished without errors (89.6%), 6 broke off before the end; median duration 528.8s
- Reports published: 19 (7 triggered by new alerts)

## Alert quality

- Alert messages: 230 (3 distinct hazards); LLM-written 100.0%, template fallback 0.0%
- By level: danger: 186, advisory: 44
- **Verification (precision)**: 76.2% of 101 finished alert windows saw the hazard actually observed.
  - advisory: 55.8% of 43
  - danger: 91.4% of 58

## Drift detection

- Checks (one per metric and run): 782; drift events: 385 (data 308, model 77)
- Retraining runs triggered: 13
  - data/aqi: latest score 0.902 (threshold 0.25), max 8.393
  - data/humidity: latest score 0.395 (threshold 0.25), max 1.250
  - data/pm25: latest score 3.052 (threshold 0.25), max 7.738
  - data/precipitation: latest score 0.000 (threshold 0.25), max 0.000
  - data/pressure: latest score 1.177 (threshold 0.25), max 3.099
  - data/temperature: latest score 0.132 (threshold 0.25), max 1.706
  - data/uv_index: latest score 0.059 (threshold 0.25), max 0.307
  - data/wind_speed: latest score 0.138 (threshold 0.25), max 0.695
  - model/aqi: latest score 1.064 (threshold 1.5), max 2.203
  - model/humidity: latest score 1.584 (threshold 1.5), max 1.823
  - model/precipitation: latest score 0.198 (threshold 1.5), max 12.047
  - model/temperature: latest score 0.754 (threshold 1.5), max 2.234
  - model/uv_index: latest score 0.361 (threshold 1.5), max 1.432
  - model/wind_speed: latest score 1.405 (threshold 1.5), max 2.256

## LLM calls and failures

- Calls: 82; success 98.8%; failures 1
- Latency (successful): median 0.72s, p95 1.65s
- Calls by agent: alert_agent: 62, report_agent: 19, forecast_agent: 1
- Failure reasons: No recent features in the feature store (1)

## Live forecast skill (24 h ahead, verified against observations)

| metric | n | MAE | RMSE | bias |
|---|---|---|---|---|
| aqi | 420 | 62.68 | 76.86 | +29.75 |
| temperature | 420 | 1.20 | 1.60 | +0.13 |
| precipitation | 420 | 0.09 | 0.44 | -0.03 |
| humidity | 420 | 6.26 | 9.17 | -1.06 |
| uv_index | 420 | 0.10 | 0.23 | +0.03 |
| wind_speed | 420 | 0.54 | 0.69 | -0.10 |

# Agent performance - last 30 days (Lahore)

_Generated automatically 2026-12-17 07:42 UTC._

## Agent runs

- Runs: 11; successful: 100.0%; median duration 502.5s
- Reports published: 4 (1 triggered by new alerts)

## Alert quality

- Alert messages: 45 (2 distinct hazards); LLM-written 100.0%, template fallback 0.0%
- By level: danger: 36, advisory: 9
- **Verification (precision)**: 63.2% of 19 finished alert windows saw the hazard actually observed.
  - advisory: 55.6% of 9
  - danger: 70.0% of 10

## Drift detection

- Checks: 130; drift events: 65 (data 62, model 3)
- Retraining runs triggered: 35
  - data/aqi: latest score 7.492 (threshold 0.25), max 8.393
  - data/humidity: latest score 1.089 (threshold 0.25), max 1.089
  - data/pm25: latest score 6.627 (threshold 0.25), max 7.738
  - data/precipitation: latest score 0.000 (threshold 0.25), max 0.000
  - data/pressure: latest score 1.821 (threshold 0.25), max 3.099
  - data/temperature: latest score 0.919 (threshold 0.25), max 1.706
  - data/uv_index: latest score 0.052 (threshold 0.25), max 0.070
  - data/wind_speed: latest score 0.239 (threshold 0.25), max 0.695
  - model/aqi: latest score 0.998 (threshold 1.5), max 1.089
  - model/humidity: latest score 0.678 (threshold 1.5), max 0.678
  - model/precipitation: latest score 0.568 (threshold 1.5), max 1.121
  - model/temperature: latest score 1.186 (threshold 1.5), max 2.234
  - model/uv_index: latest score 1.299 (threshold 1.5), max 1.299
  - model/wind_speed: latest score 1.017 (threshold 1.5), max 1.055

## LLM calls and failures

- Calls: 17; success 100.0%; failures 0
- Latency (successful): median 1.12s, p95 1.83s
- Calls by agent: alert_agent: 12, report_agent: 5

## Live forecast skill (24 h ahead, verified against observations)

| metric | n | MAE | RMSE | bias |
|---|---|---|---|---|
| aqi | 128 | 59.73 | 65.30 | +57.72 |
| temperature | 128 | 1.11 | 1.54 | +0.35 |
| precipitation | 128 | 0.05 | 0.10 | +0.04 |
| humidity | 128 | 3.46 | 4.52 | -0.38 |
| uv_index | 128 | 0.11 | 0.28 | +0.03 |
| wind_speed | 128 | 0.45 | 0.56 | +0.00 |

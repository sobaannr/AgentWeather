# Agent performance - last 30 days (Lahore)

_Generated automatically 2027-01-02 08:22 UTC._

## Agent runs

- Runs: 70 started, 62 finished without errors (88.6%), 6 broke off before the end; median duration 533.7s
- Reports published: 19 (7 triggered by new alerts)

## Alert quality

- Alert messages: 238 (3 distinct hazards); LLM-written 100.0%, template fallback 0.0%
- By level: danger: 192, advisory: 46
- **Verification (precision)**: 76.9% of 104 finished alert windows saw the hazard actually observed.
  - advisory: 55.8% of 43
  - danger: 91.8% of 61

## Drift detection

- Checks (one per metric and run): 810; drift events: 394 (data 316, model 78)
- Retraining runs triggered: 13
  - data/aqi: latest score 1.051 (threshold 0.25), max 8.393
  - data/humidity: latest score 0.503 (threshold 0.25), max 1.250
  - data/pm25: latest score 3.098 (threshold 0.25), max 7.738
  - data/precipitation: latest score 0.000 (threshold 0.25), max 0.000
  - data/pressure: latest score 1.287 (threshold 0.25), max 3.099
  - data/temperature: latest score 0.172 (threshold 0.25), max 1.706
  - data/uv_index: latest score 0.048 (threshold 0.25), max 0.307
  - data/wind_speed: latest score 0.127 (threshold 0.25), max 0.695
  - model/aqi: latest score 1.102 (threshold 1.5), max 2.203
  - model/humidity: latest score 1.378 (threshold 1.5), max 1.823
  - model/precipitation: latest score 0.220 (threshold 1.5), max 12.047
  - model/temperature: latest score 0.795 (threshold 1.5), max 2.234
  - model/uv_index: latest score 0.461 (threshold 1.5), max 1.432
  - model/wind_speed: latest score 1.305 (threshold 1.5), max 2.256

## LLM calls and failures

- Calls: 85; success 97.6%; failures 2
- Latency (successful): median 0.72s, p95 1.64s
- Calls by agent: alert_agent: 64, report_agent: 19, forecast_agent: 2
- Failure reasons: No recent features in the feature store (1); ('Connection aborted.', RemoteDisconnected('Remote end closed connection without (1)

## Live forecast skill (24 h ahead, verified against observations)

| metric | n | MAE | RMSE | bias |
|---|---|---|---|---|
| aqi | 439 | 63.21 | 77.21 | +25.21 |
| temperature | 439 | 1.21 | 1.62 | +0.06 |
| precipitation | 439 | 0.09 | 0.43 | -0.03 |
| humidity | 439 | 6.19 | 9.04 | -0.88 |
| uv_index | 439 | 0.10 | 0.23 | +0.02 |
| wind_speed | 439 | 0.53 | 0.68 | -0.10 |

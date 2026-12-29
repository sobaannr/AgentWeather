# Agent performance - last 30 days (Lahore)

_Generated automatically 2026-12-29 08:52 UTC._

## Agent runs

- Runs: 55 started, 49 finished without errors (89.1%), 6 broke off before the end; median duration 502.5s
- Reports published: 15 (5 triggered by new alerts)

## Alert quality

- Alert messages: 189 (3 distinct hazards); LLM-written 100.0%, template fallback 0.0%
- By level: danger: 153, advisory: 36
- **Verification (precision)**: 81.5% of 81 finished alert windows saw the hazard actually observed.
  - advisory: 63.6% of 33
  - danger: 93.8% of 48

## Drift detection

- Checks (one per metric and run): 628; drift events: 320 (data 259, model 61)
- Retraining runs triggered: 12
  - data/aqi: latest score 0.782 (threshold 0.25), max 8.393
  - data/humidity: latest score 1.250 (threshold 0.25), max 1.250
  - data/pm25: latest score 2.354 (threshold 0.25), max 7.738
  - data/precipitation: latest score 0.000 (threshold 0.25), max 0.000
  - data/pressure: latest score 0.825 (threshold 0.25), max 3.099
  - data/temperature: latest score 0.184 (threshold 0.25), max 1.706
  - data/uv_index: latest score 0.307 (threshold 0.25), max 0.307
  - data/wind_speed: latest score 0.097 (threshold 0.25), max 0.695
  - model/aqi: latest score 0.677 (threshold 1.5), max 2.203
  - model/humidity: latest score 1.264 (threshold 1.5), max 1.823
  - model/precipitation: latest score 0.999 (threshold 1.5), max 12.047
  - model/temperature: latest score 1.855 (threshold 1.5), max 2.234
  - model/uv_index: latest score 1.112 (threshold 1.5), max 1.432
  - model/wind_speed: latest score 1.278 (threshold 1.5), max 2.256

## LLM calls and failures

- Calls: 66; success 100.0%; failures 0
- Latency (successful): median 0.74s, p95 1.67s
- Calls by agent: alert_agent: 51, report_agent: 15

## Live forecast skill (24 h ahead, verified against observations)

| metric | n | MAE | RMSE | bias |
|---|---|---|---|---|
| aqi | 343 | 63.59 | 77.65 | +32.63 |
| temperature | 343 | 1.32 | 1.73 | +0.09 |
| precipitation | 343 | 0.10 | 0.49 | -0.05 |
| humidity | 343 | 5.74 | 8.69 | -2.15 |
| uv_index | 343 | 0.11 | 0.25 | +0.04 |
| wind_speed | 343 | 0.54 | 0.68 | -0.06 |

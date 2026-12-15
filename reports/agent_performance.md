# Agent performance - last 30 days (Lahore)

_Generated automatically 2026-12-15 03:51 UTC._

## Agent runs

- Runs: 8; successful: 100.0%; median duration 471.8s
- Reports published: 3 (1 triggered by new alerts)

## Alert quality

- Alert messages: 35 (2 distinct hazards); LLM-written 100.0%, template fallback 0.0%
- By level: danger: 27, advisory: 8
- **Verification (precision)**: 64.3% of 14 finished alert windows saw the hazard actually observed.
  - advisory: 71.4% of 7
  - danger: 57.1% of 7

## Drift detection

- Checks: 88; drift events: 48 (data 45, model 3)
- Retraining runs triggered: 24
  - data/aqi: latest score 7.856 (threshold 0.25), max 8.393
  - data/humidity: latest score 0.312 (threshold 0.25), max 0.344
  - data/pm25: latest score 7.181 (threshold 0.25), max 7.738
  - data/precipitation: latest score 0.000 (threshold 0.25), max 0.000
  - data/pressure: latest score 2.438 (threshold 0.25), max 3.099
  - data/temperature: latest score 0.285 (threshold 0.25), max 1.706
  - data/uv_index: latest score 0.051 (threshold 0.25), max 0.070
  - data/wind_speed: latest score 0.455 (threshold 0.25), max 0.695
  - model/aqi: latest score 0.969 (threshold 1.5), max 0.969
  - model/humidity: latest score 0.553 (threshold 1.5), max 0.553
  - model/precipitation: latest score 0.314 (threshold 1.5), max 1.121
  - model/temperature: latest score 1.056 (threshold 1.5), max 2.234
  - model/uv_index: latest score 0.689 (threshold 1.5), max 0.829
  - model/wind_speed: latest score 0.920 (threshold 1.5), max 1.055

## LLM calls and failures

- Calls: 13; success 100.0%; failures 0
- Latency (successful): median 1.12s, p95 1.85s
- Calls by agent: alert_agent: 9, report_agent: 4

## Live forecast skill (24 h ahead, verified against observations)

| metric | n | MAE | RMSE | bias |
|---|---|---|---|---|
| aqi | 81 | 60.04 | 64.07 | +58.61 |
| temperature | 81 | 1.06 | 1.61 | +0.75 |
| precipitation | 81 | 0.05 | 0.10 | +0.05 |
| humidity | 81 | 2.83 | 3.76 | +1.02 |
| uv_index | 81 | 0.08 | 0.17 | -0.01 |
| wind_speed | 81 | 0.41 | 0.52 | -0.05 |

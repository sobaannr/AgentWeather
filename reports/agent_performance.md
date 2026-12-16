# Agent performance - last 30 days (Lahore)

_Generated automatically 2026-12-16 12:53 UTC._

## Agent runs

- Runs: 10; successful: 100.0%; median duration 487.4s
- Reports published: 4 (1 triggered by new alerts)

## Alert quality

- Alert messages: 42 (2 distinct hazards); LLM-written 100.0%, template fallback 0.0%
- By level: danger: 33, advisory: 9
- **Verification (precision)**: 61.1% of 18 finished alert windows saw the hazard actually observed.
  - advisory: 55.6% of 9
  - danger: 66.7% of 9

## Drift detection

- Checks: 116; drift events: 60 (data 57, model 3)
- Retraining runs triggered: 30
  - data/aqi: latest score 7.626 (threshold 0.25), max 8.393
  - data/humidity: latest score 1.011 (threshold 0.25), max 1.011
  - data/pm25: latest score 6.658 (threshold 0.25), max 7.738
  - data/precipitation: latest score 0.000 (threshold 0.25), max 0.000
  - data/pressure: latest score 1.851 (threshold 0.25), max 3.099
  - data/temperature: latest score 0.937 (threshold 0.25), max 1.706
  - data/uv_index: latest score 0.052 (threshold 0.25), max 0.070
  - data/wind_speed: latest score 0.255 (threshold 0.25), max 0.695
  - model/aqi: latest score 1.051 (threshold 1.5), max 1.089
  - model/humidity: latest score 0.636 (threshold 1.5), max 0.636
  - model/precipitation: latest score 0.543 (threshold 1.5), max 1.121
  - model/temperature: latest score 1.193 (threshold 1.5), max 2.234
  - model/uv_index: latest score 1.299 (threshold 1.5), max 1.299
  - model/wind_speed: latest score 1.014 (threshold 1.5), max 1.055

## LLM calls and failures

- Calls: 16; success 100.0%; failures 0
- Latency (successful): median 1.12s, p95 1.83s
- Calls by agent: alert_agent: 11, report_agent: 5

## Live forecast skill (24 h ahead, verified against observations)

| metric | n | MAE | RMSE | bias |
|---|---|---|---|---|
| aqi | 114 | 59.86 | 65.56 | +58.84 |
| temperature | 114 | 1.16 | 1.61 | +0.33 |
| precipitation | 114 | 0.05 | 0.10 | +0.04 |
| humidity | 114 | 3.03 | 4.05 | +0.43 |
| uv_index | 114 | 0.13 | 0.30 | +0.04 |
| wind_speed | 114 | 0.44 | 0.55 | +0.04 |

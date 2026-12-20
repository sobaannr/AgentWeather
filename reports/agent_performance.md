# Agent performance - last 30 days (Lahore)

_Generated automatically 2026-12-20 12:16 UTC._

## Agent runs

- Runs: 26; successful: 100.0%; median duration 531.6s
- Reports published: 8 (1 triggered by new alerts)

## Alert quality

- Alert messages: 96 (2 distinct hazards); LLM-written 100.0%, template fallback 0.0%
- By level: danger: 81, advisory: 15
- **Verification (precision)**: 63.9% of 36 finished alert windows saw the hazard actually observed.
  - advisory: 33.3% of 15
  - danger: 85.7% of 21

## Drift detection

- Checks: 340; drift events: 150 (data 138, model 12)
- Retraining runs triggered: 63
  - data/aqi: latest score 6.376 (threshold 0.25), max 8.393
  - data/humidity: latest score 0.666 (threshold 0.25), max 1.089
  - data/pm25: latest score 5.548 (threshold 0.25), max 7.738
  - data/precipitation: latest score 0.000 (threshold 0.25), max 0.000
  - data/pressure: latest score 0.911 (threshold 0.25), max 3.099
  - data/temperature: latest score 0.358 (threshold 0.25), max 1.706
  - data/uv_index: latest score 0.003 (threshold 0.25), max 0.070
  - data/wind_speed: latest score 0.189 (threshold 0.25), max 0.695
  - model/aqi: latest score 1.271 (threshold 1.5), max 1.271
  - model/humidity: latest score 0.960 (threshold 1.5), max 1.133
  - model/precipitation: latest score 0.240 (threshold 1.5), max 1.121
  - model/temperature: latest score 1.601 (threshold 1.5), max 2.234
  - model/uv_index: latest score 0.365 (threshold 1.5), max 1.432
  - model/wind_speed: latest score 1.151 (threshold 1.5), max 1.349

## LLM calls and failures

- Calls: 36; success 100.0%; failures 0
- Latency (successful): median 0.81s, p95 1.79s
- Calls by agent: alert_agent: 27, report_agent: 9

## Live forecast skill (24 h ahead, verified against observations)

| metric | n | MAE | RMSE | bias |
|---|---|---|---|---|
| aqi | 209 | 63.03 | 72.03 | +56.25 |
| temperature | 209 | 1.20 | 1.61 | +0.01 |
| precipitation | 209 | 0.04 | 0.08 | +0.03 |
| humidity | 209 | 4.36 | 5.70 | +0.74 |
| uv_index | 209 | 0.10 | 0.25 | +0.01 |
| wind_speed | 209 | 0.49 | 0.62 | +0.08 |

# Agent performance - last 30 days (Lahore)

_Generated automatically 2026-12-19 18:34 UTC._

## Agent runs

- Runs: 22; successful: 100.0%; median duration 531.6s
- Reports published: 7 (1 triggered by new alerts)

## Alert quality

- Alert messages: 84 (2 distinct hazards); LLM-written 100.0%, template fallback 0.0%
- By level: danger: 69, advisory: 15
- **Verification (precision)**: 60.6% of 33 finished alert windows saw the hazard actually observed.
  - advisory: 33.3% of 15
  - danger: 83.3% of 18

## Drift detection

- Checks: 284; drift events: 126 (data 118, model 8)
- Retraining runs triggered: 57
  - data/aqi: latest score 6.536 (threshold 0.25), max 8.393
  - data/humidity: latest score 0.610 (threshold 0.25), max 1.089
  - data/pm25: latest score 5.706 (threshold 0.25), max 7.738
  - data/precipitation: latest score 0.000 (threshold 0.25), max 0.000
  - data/pressure: latest score 0.932 (threshold 0.25), max 3.099
  - data/temperature: latest score 0.791 (threshold 0.25), max 1.706
  - data/uv_index: latest score 0.003 (threshold 0.25), max 0.070
  - data/wind_speed: latest score 0.174 (threshold 0.25), max 0.695
  - model/aqi: latest score 1.217 (threshold 1.5), max 1.217
  - model/humidity: latest score 1.092 (threshold 1.5), max 1.133
  - model/precipitation: latest score 0.346 (threshold 1.5), max 1.121
  - model/temperature: latest score 1.631 (threshold 1.5), max 2.234
  - model/uv_index: latest score 0.712 (threshold 1.5), max 1.432
  - model/wind_speed: latest score 1.270 (threshold 1.5), max 1.349

## LLM calls and failures

- Calls: 31; success 100.0%; failures 0
- Latency (successful): median 0.87s, p95 1.80s
- Calls by agent: alert_agent: 23, report_agent: 8

## Live forecast skill (24 h ahead, verified against observations)

| metric | n | MAE | RMSE | bias |
|---|---|---|---|---|
| aqi | 192 | 62.27 | 71.39 | +57.49 |
| temperature | 192 | 1.23 | 1.65 | -0.01 |
| precipitation | 192 | 0.04 | 0.09 | +0.04 |
| humidity | 192 | 4.38 | 5.70 | +0.95 |
| uv_index | 192 | 0.10 | 0.26 | +0.00 |
| wind_speed | 192 | 0.48 | 0.61 | +0.05 |

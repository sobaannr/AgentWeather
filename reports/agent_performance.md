# Agent performance - last 30 days (Lahore)

_Generated automatically 2026-12-30 08:32 UTC._

## Agent runs

- Runs: 59 started, 53 finished without errors (89.8%), 6 broke off before the end; median duration 519.0s
- Reports published: 16 (5 triggered by new alerts)

## Alert quality

- Alert messages: 204 (3 distinct hazards); LLM-written 100.0%, template fallback 0.0%
- By level: danger: 165, advisory: 39
- **Verification (precision)**: 80.0% of 90 finished alert windows saw the hazard actually observed.
  - advisory: 61.5% of 39
  - danger: 94.1% of 51

## Drift detection

- Checks (one per metric and run): 684; drift events: 341 (data 275, model 66)
- Retraining runs triggered: 12
  - data/aqi: latest score 0.786 (threshold 0.25), max 8.393
  - data/humidity: latest score 0.486 (threshold 0.25), max 1.250
  - data/pm25: latest score 2.358 (threshold 0.25), max 7.738
  - data/precipitation: latest score 0.000 (threshold 0.25), max 0.000
  - data/pressure: latest score 1.063 (threshold 0.25), max 3.099
  - data/temperature: latest score 0.202 (threshold 0.25), max 1.706
  - data/uv_index: latest score 0.221 (threshold 0.25), max 0.307
  - data/wind_speed: latest score 0.177 (threshold 0.25), max 0.695
  - model/aqi: latest score 0.768 (threshold 1.5), max 2.203
  - model/humidity: latest score 1.583 (threshold 1.5), max 1.823
  - model/precipitation: latest score 0.083 (threshold 1.5), max 12.047
  - model/temperature: latest score 1.605 (threshold 1.5), max 2.234
  - model/uv_index: latest score 0.950 (threshold 1.5), max 1.432
  - model/wind_speed: latest score 1.454 (threshold 1.5), max 2.256

## LLM calls and failures

- Calls: 71; success 100.0%; failures 0
- Latency (successful): median 0.73s, p95 1.66s
- Calls by agent: alert_agent: 55, report_agent: 16

## Live forecast skill (24 h ahead, verified against observations)

| metric | n | MAE | RMSE | bias |
|---|---|---|---|---|
| aqi | 368 | 64.31 | 77.86 | +35.45 |
| temperature | 368 | 1.27 | 1.69 | +0.11 |
| precipitation | 368 | 0.10 | 0.47 | -0.04 |
| humidity | 368 | 6.28 | 9.34 | -1.07 |
| uv_index | 368 | 0.10 | 0.24 | +0.04 |
| wind_speed | 368 | 0.55 | 0.70 | -0.10 |

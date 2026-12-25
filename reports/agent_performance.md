# Agent performance - last 30 days (Lahore)

_Generated automatically 2026-12-25 18:33 UTC._

## Agent runs

- Runs: 40 started, 35 finished without errors (87.5%), 5 broke off before the end; median duration 525.7s
- Reports published: 11 (4 triggered by new alerts)

## Alert quality

- Alert messages: 131 (3 distinct hazards); LLM-written 100.0%, template fallback 0.0%
- By level: danger: 108, advisory: 23
- **Verification (precision)**: 67.4% of 46 finished alert windows saw the hazard actually observed.
  - advisory: 29.4% of 17
  - danger: 89.7% of 29

## Drift detection

- Checks (one per metric and run): 424; drift events: 193 (data 178, model 15)
- Retraining runs triggered: 11
  - data/aqi: latest score 1.498 (threshold 0.25), max 8.393
  - data/humidity: latest score 0.874 (threshold 0.25), max 1.089
  - data/pm25: latest score 2.835 (threshold 0.25), max 7.738
  - data/precipitation: latest score 0.000 (threshold 0.25), max 0.000
  - data/pressure: latest score 0.817 (threshold 0.25), max 3.099
  - data/temperature: latest score 0.981 (threshold 0.25), max 1.706
  - data/uv_index: latest score 0.070 (threshold 0.25), max 0.073
  - data/wind_speed: latest score 0.121 (threshold 0.25), max 0.695
  - model/aqi: latest score 1.287 (threshold 1.5), max 1.287
  - model/humidity: latest score 1.823 (threshold 1.5), max 1.823
  - model/precipitation: latest score 0.404 (threshold 1.5), max 1.121
  - model/temperature: latest score 1.578 (threshold 1.5), max 2.234
  - model/uv_index: latest score 0.363 (threshold 1.5), max 1.432
  - model/wind_speed: latest score 1.175 (threshold 1.5), max 1.349

## LLM calls and failures

- Calls: 47; success 100.0%; failures 0
- Latency (successful): median 0.80s, p95 1.76s
- Calls by agent: alert_agent: 36, report_agent: 11

## Live forecast skill (24 h ahead, verified against observations)

| metric | n | MAE | RMSE | bias |
|---|---|---|---|---|
| aqi | 263 | 70.83 | 83.78 | +41.91 |
| temperature | 263 | 1.24 | 1.67 | -0.28 |
| precipitation | 263 | 0.11 | 0.54 | -0.04 |
| humidity | 263 | 5.18 | 8.57 | -1.02 |
| uv_index | 263 | 0.10 | 0.24 | +0.03 |
| wind_speed | 263 | 0.53 | 0.67 | -0.13 |

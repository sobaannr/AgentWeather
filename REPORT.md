# AgentWeather — Project Report

Live numbers are regenerated automatically every day by CI and committed to `reports/`:
[`reports/model_metrics.md`](reports/model_metrics.md) (validation RMSE/MAE/R² of every model),
[`reports/agent_performance.md`](reports/agent_performance.md) (alert quality, drift, LLM failures, live skill),
[`reports/EDA.md`](reports/EDA.md) (exploratory analysis). This document explains the design decisions.

**Live dashboard:** https://agentweather-lahore.streamlit.app

## 1. Data sources

| Source | Used for | Notes |
|---|---|---|
| **OpenWeather** Current Weather | live temperature, humidity, pressure, wind, rain (1 h), clouds | free key; fallback source for weather |
| **OpenWeather** Air Pollution (current + history since Nov 2020) | PM2.5, PM10, NO₂, O₃, CO, SO₂ → US-EPA AQI | history makes the backfill AQI consistent with live data |
| **AQICN** feed (`geo:lat;lon`) | live station AQI | priority source for AQI; readings older than 3 h, or from a station more than `AQICN_MAX_KM` (25 km) away, are rejected. In Dec 2026 no Lahore station was live on AQICN (the nearest, Amritsar, is 50 km away and across a border), so AQI currently comes from OpenWeather. Set `AQICN_STATION` to a station id when one comes back online. |
| **Open-Meteo** archive (ERA5), forecast (`past_days`), air-quality | full-history weather, UV index, AQ fallback | no key; the only free source of hourly history for weather and UV |

AQICN and OpenWeather Current have no free history, so the **backfill** uses OpenWeather air-pollution
history + Open-Meteo, and the **hourly** run uses all three with source priority. The exact same
`fuse → impute → build_features` code runs in both modes.

## 2. Fusion and imputation

* **Fusion — source priority, per column.** AQI: AQICN › OpenWeather (PM→EPA AQI, 2024 breakpoints) ›
  Open-Meteo US AQI. Pollutants: OpenWeather › Open-Meteo. Weather: Open-Meteo › OpenWeather. UV: Open-Meteo. The winning
  source is stored in `aqi_source` / `weather_source` so the mix is auditable (dashboard EDA tab).
* **Imputation** (in order): (1) the fallback source fills API downtime; (2) precipitation gaps → 0 mm;
  (3) gaps ≤ 6 h → time interpolation (wind direction via sin/cos to handle 359°→1°); (4) longer gaps →
  hour-of-day median (keeps the diurnal cycle, e.g. UV stays 0 at night); (5) ffill/bfill for edge cases.
  Each row stores the list of imputed columns (`imputed`, `n_imputed`).
* **Self-healing:** if cron runs are skipped, the next run re-fetches Open-Meteo from the last stored
  hour and overwrites previously imputed cells when real data appears.

## 3. Features and targets

Time (local hour, weekday, day, month, day-of-year, cyclic encodings, weekend), wind u/v components,
lags (1/3/6/24 h), rates of change (1/3/24 h), rolling means (3/6/24 h), 24 h std and max, 24 h rain total,
3 h pressure tendency. Targets are the observations shifted 24 h ahead; the newest 24 rows have no
target and are used only for forecasting — row *t* predicts *t + 24 h*, so each hourly run produces a
complete 24-hour curve from one 24 h-ahead model.

## 4. Models

**Three models from three different families are trained for every metric, and exactly one is deployed
per metric.** The naive baseline is trained alongside purely as the reference every model is compared to.

| Family | Model | Per metric | Why |
|---|---|---|---|
| Statistical | SARIMAX ARMA(2,1) + Fourier daily/yearly exogenous terms | one SARIMAX per target series; rain probability = P(precipitation ≥ 0.1 mm) from the precipitation model's 24 h predictive distribution | classic time-series model; 24-step forecasts for every origin in one vectorised Kalman pass (mean and variance unit-tested against statsmodels) |
| Classical ML | Random Forest regressor (classifier for rain probability) | one forest per target | non-linear interactions, robust to outliers, SHAP TreeExplainer |
| Deep learning | 2-layer LSTM (PyTorch) over 24 h windows | **one LSTM per metric** (e.g. the wind LSTM outputs speed + direction sin/cos) | captures temporal dynamics |
| *Reference* | naive baseline: value 24 h before the target hour | - | required comparison; strong for diurnal variables |

| Metric | Targets the chosen family must produce |
|---|---|
| AQI | aqi |
| Temperature | temperature |
| Precipitation | precipitation (mm) + rain probability |
| Humidity | humidity |
| UV index | uv_index |
| Wind | wind speed + direction (sin, cos) |

* **Residual learning:** Random Forest and LSTM regressors predict the 24 h change relative to
  persistence and add it back, so they degrade gracefully towards the baseline instead of below it.
* **Split:** time-based — last 30 days for validation; training rows whose target falls inside the
  validation window are dropped (no leakage). LSTM early-stops on the last 10 % of *training* data.
* **Metrics:** RMSE, MAE, R² per target; wind direction also as circular MAE (degrees).
* **Selection - one model per metric:** for each metric, each of the three families gets the score
  mean(RMSE ÷ baseline RMSE) over that metric's targets (this makes mm and probability, or speed and
  direction, comparable); the lowest score is deployed for every target of that metric. Scores below 1
  beat persistence. Bundle score = the same ratio averaged over all targets.
* **Promotion:** the current production bundle is re-scored on the *new* validation window and the
  new bundle is registered only if it is better. Models are not refit on validation data so this
  comparison stays fair.
* **Explainability:** SHAP TreeExplainer on each metric's Random Forest (a surrogate when another family was deployed, labelled as such) — global mean |SHAP| and a local
  explanation of the latest hour, stored in the feature store and shown in the dashboard.

## 5. Agent layer

One LangGraph graph: `load_state → forecast → alert → (report if new alert or daily) → drift → persist`.
Each node is wrapped so a failure is logged to the failure log and the graph still completes.

* **Forecast Agent** — loads the latest features + production bundle, forecasts the next 24 h,
  writes every value to the Forecast Ledger (run, created time, feature time, target time, metric,
  forecast, model, version).
* **Alert Agent** — fixed rules (`agents/rules.py`): EPA AQI categories, NOAA heat index, cold,
  rain intensity/24 h totals/probability, humidity extremes, WHO UV bands, Beaufort wind. The LLM writes
  messages for the general public, sensitive groups and outdoor workers; output is JSON-validated and
  any missing/invalid message falls back to a template with built-in advice.
* **Weather Report Agent** — news-style report from forecast summaries + alerts; template fallback.
* **Drift Agent** — PSI data drift (last 7 days vs the same calendar month of the training data,
  threshold 0.25) and model drift (ledger RMSE over last 72 h ÷ validation RMSE, threshold 1.5).
  On drift: GitHub issue (or webhook) at most once per 12 h; workflow-dispatch of `train.yml` when there
  is model drift or data drift on ≥ 2 features (20 h cooldown shared with the daily training); every check is logged to `drift_log`.
* **LLM fallbacks:** Groq `openai/gpt-oss-120b` → `qwen/qwen3.8-27b` → `openai/gpt-oss-20b` → any other available Groq chat model (auto-discovered, so retired models never break the agents) → template. Every attempt is
  logged (prompt, response, latency, status).

## 6. Issues and fixes

| Issue | Fix |
|---|---|
| AQICN and OpenWeather Current have no free history | backfill from OpenWeather air-pollution history + Open-Meteo; same code path as hourly |
| ERA5 archive lags ~5 days | the last weeks come from Open-Meteo's forecast endpoint with explicit dates |
| GitHub cron is best-effort (late / skipped runs) | not solved: GitHub started 1 to 5 scheduled runs a day from 12 to 26 December 2026. Four start times per hour (since 25 December) have not raised that number so far. The effect is limited because every run re-reads 7 days of context and back-fills missing hours, so the data has no gaps, but forecasts can be several hours old |
| Live weather came from OpenWeather but the training history from Open-Meteo. The two differed by up to 4 °C and 72 points of humidity on the 35 hours concerned, and forecasts copied the jumps | Open-Meteo is the main weather source and OpenWeather the fallback; hours stored from the fallback are replaced once Open-Meteo has them |
| Hours missed by GitHub's cron were filled from Open-Meteo, whose AQI for Lahore differs a lot from OpenWeather's: 194 of the 224 hours from 11 to 21 December 2026 | missed hours are filled from OpenWeather's air-pollution history, and stored Open-Meteo pollution values are replaced once OpenWeather has them |
| Wind direction is circular (359° ≈ 1°) | model sin/cos, recombine with `atan2`, circular MAE; one family chosen for speed + direction together |
| Rain is mostly zero | rain probability modelled separately from mm (classifier / LSTM output / SARIMAX predictive distribution) |
| SARIMAX 24-step forecasts from thousands of origins were slow | closed form `Z·T²³·a(t+1|t) + x'β` over the Kalman predicted states (exact, tested) |
| Comparing models trained at different times is unfair | re-score production on the new validation window; never refit on validation |
| Random Forest lost to persistence on temperature (trees cannot extrapolate to a new season) | **residual learning**: tabular models and the LSTM predict the 24 h *change* relative to persistence; a flag stored on each fitted model keeps older registered bundles scoring correctly |
| PSI against a whole year flags every season change as drift | data drift compares the live week with the **same calendar month** of the training data (falls back to all training data if that month is missing) |
| Hourly drift checks would notify/retrain every hour | team notified once per 12 h; retraining only for model drift or data drift on ≥ 2 features, at most about once a day together with the scheduled training |
| Hopsworks froze the project on 20 December 2026 (compute quota set to 0), after about 260 Spark save jobs and 33 training runs in 9 days | tables are saved directly as DELTA from GitHub Actions, so a save starts no cluster job; training limited to about once a day; the retraining limit also checks GitHub's own run history, so it still holds when the store is down |
| A failed read looked like an empty store, which would start a 2-year backfill or a retraining | reads that decide on a backfill or training are strict: an unreachable store stops the run |
| Seven weather reports were written but never stored: Hopsworks skipped a save job, without an error, while the previous job of that table was still busy | saves no longer use jobs; the daily job restores any report that is in the LLM call log but not in the reports table |
| The number of retraining runs was overstated (63 instead of 11, one per drifting metric), and runs that broke off were missing from the success rate | both are now counted once per run, and the Forecast Ledger shows which runs had started |
| Offline upserts can return duplicates | every row has `updated_at`; reads de-duplicate on the primary key |
| Hopsworks schema mismatches (int vs float) | all numerics cast to float64 before every insert |
| LLM rate limits / outages | model fallback chain + templates; failures logged and shown on the dashboard |
| Scheduled workflows disable after 60 idle days | daily CI commit of refreshed reports keeps the repo active |
| Hugging Face Docker Spaces became paid-only for new accounts (HTTP 402) | dashboard moved to Streamlit Community Cloud: one-time 3-minute connection, then it redeploys itself on every push |

## 7. Agent performance

Figures below cover 11 to 25 December 2026. The same figures are recalculated after every daily training job in
[`reports/agent_performance.md`](reports/agent_performance.md) and shown live on the dashboard.

**Agent runs.** 40 runs started and 35 finished without errors (87.5 %). Two broke off on the setup day,
11 December, and three on 14 and 17 December, when save jobs on the Hopsworks cluster hung or failed. Saving no longer
uses cluster jobs. From 21 to 24 December no run got as far as the agents, because Hopsworks had frozen the project.

**Alert quality.** An alert counts as correct when the observed values crossed its threshold inside its time window
(with 2 hours of tolerance).

| Alert | Finished alert windows | Correct |
|---|---|---|
| Very unhealthy or hazardous air (danger) | 29 | 26 (90 %) |
| Very humid air (advisory) | 15 | 5 (33 %) |
| Very dry air (advisory) | 2 | 0 |
| **All** | **46** | **31 (67 %)** |

The air-quality alerts are reliable, but December air in Lahore is above that threshold on most days, so this is also the
easier case. The humidity advisories are weak: the forecast often comes close to the 90 % threshold without the
observation reaching it. This measures false alarms only, not hazards that no alert announced. All 131 alert messages
were worded by the LLM; the template fallback was not needed.

**Weather reports.** The Report Agent wrote 11 reports. Seven of them were at first not stored, because the old saving
method dropped a save without an error when the job of that table was still busy. They were restored from the LLM
call log, which keeps every response in full.

**Drift detection.** 424 checks (one per metric and run) gave 193 drift events: 178 for data drift and 15 for model
drift. PM2.5, AQI and pressure drifted the most. Part of the AQI drift comes from the mixed AQI sources
described in section 6. Drift is reported to the team as a GitHub issue. It triggered 11 extra training runs; the
cooldown blocked the other requests.

**LLM call failures.** 47 calls, none failed; median latency 0.8 s. The fallback chain (other models, then a template)
and the failure log have therefore not been needed in production yet.

**Live forecasts, 24 hours ahead.**

| Metric | Verified hours | MAE | RMSE | Bias |
|---|---|---|---|---|
| AQI | 263 | 70.83 | 83.78 | +41.91 |
| Temperature (°C) | 263 | 1.24 | 1.67 | -0.28 |
| Precipitation (mm) | 263 | 0.11 | 0.54 | -0.04 |
| Humidity (%) | 263 | 5.18 | 8.57 | -1.02 |
| UV index | 263 | 0.10 | 0.24 | +0.03 |
| Wind speed (m/s) | 263 | 0.53 | 0.67 | -0.13 |

AQI is the weakest forecast, and its error changed direction:

* **11 to 21 December: too high**, by about 50 to 100 points on most days. Most of these hours were observed with
  Open-Meteo, whose AQI for Lahore is much lower than the OpenWeather values the model was trained on.
* **25 and 26 December: too low**, by about 125 points on average, although all these hours came from OpenWeather. The
  observed AQI rose to about 440 on average and the forecasts followed only part of the rise. Mixed sources are
  therefore not the only cause; in this smog episode the model also underestimated the peak.

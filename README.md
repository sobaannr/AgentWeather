# AgentWeather

End-to-end, **fully automated** 24-hour forecasting of six weather and air-quality metrics
(AQI, temperature, precipitation mm + rain probability, humidity, UV index, wind speed + direction)
on a free serverless stack, with a **LangGraph** agent layer that forecasts, writes alerts and a
news-style report, and watches for data/model drift.

**Live dashboard:** https://agentweather-lahore.streamlit.app ·
**Automation runs:** [GitHub Actions](../../actions)

| Piece | Where it runs | Trigger |
|---|---|---|
| Feature pipeline (fetch → fuse → impute → features → Hopsworks) | GitHub Actions `hourly.yml` | scheduled for every hour, but GitHub starts only some of the runs (see below) |
| Historical backfill | same pipeline | automatically on the first run (empty feature store) or after a long gap; never when the store is just unreachable |
| Agents: Forecast → Alert → Report → Drift (LangGraph) | GitHub Actions `hourly.yml` | after each ingestion run |
| Training (SARIMAX, Random Forest, LSTM per metric + naive baseline) + SHAP + EDA + reports | GitHub Actions `train.yml` | daily, **and** dispatched automatically by the Drift Agent |
| Dashboard (Streamlit) | Streamlit Community Cloud | redeploys itself on every push to `main` |

> **How often it really runs.** GitHub does not guarantee scheduled runs. From 12 to 26 December 2026 it started 1 to 5
> hourly runs a day, so there are gaps of several hours between forecasts. The next run fills in the observations of
> the missed hours, so the stored data has no gaps.

After the one-time setup below, **nothing needs a click**: the first push bootstraps everything
(backfill → first training → first forecast) and then it runs forever; the dashboard reads the
results live from Hopsworks.

---

## 1. One-time setup (~15 minutes)

You need four free API accounts plus a free Streamlit Community Cloud account. Put every value in a `.env` file (copy `.env.example`).

| Key in `.env` | How to get it |
|---|---|
| `HOPSWORKS_API_KEY` | Sign up at **https://app.hopsworks.ai** → a project is created for you → click your avatar → **Account settings → API keys → New API key** (tick all scopes) → copy. |
| `HOPSWORKS_PROJECT` | The project name shown at the top-left in Hopsworks (e.g. `agentweather`). Can be left empty if the key only has one project. |
| `GROQ_API_KEY` | **https://console.groq.com** → *API Keys* → *Create API Key*. Free, no card needed. |
| `OPENWEATHER_API_KEY` | **https://home.openweathermap.org/users/sign_up** → *API keys* tab. New keys take up to ~1-2 hours to activate. |
| `AQICN_API_KEY` | **https://aqicn.org/data-platform/token/** → enter e-mail → token arrives by e-mail. |
| `TEAM_WEBHOOK_URL` (optional) | A Slack / Discord incoming-webhook URL for drift alerts. Without it the Drift Agent opens a GitHub issue instead. |

City (defaults to Lahore): set `CITY`, `CITY_LAT`, `CITY_LON`, `CITY_TZ` in `.env`.

### Push it (one command)

```powershell
winget install --id GitHub.cli
```
```powershell
gh auth login
```
```powershell
Copy-Item .env.example .env; notepad .env
```
```powershell
powershell -ExecutionPolicy Bypass -File scripts\setup_github.ps1
```

`setup_github.ps1` creates a **public** GitHub repo, stores every key as an encrypted GitHub
Secret (city settings as Variables), and pushes. The push starts the hourly workflow, which
sees an empty feature store, backfills 2 years of hourly history, trains the first models, runs the
agents. Watch it at `github.com/<you>/agentweather/actions`.

> **Why public?** GitHub Actions minutes are unlimited for public repos. A private repo gets
> 2,000 min/month, which an hourly pipeline exceeds (`-Private` switch exists if you need it).

Prefer doing it by hand? Repo → *Settings → Secrets and variables → Actions*: add the secrets
`OPENWEATHER_API_KEY, AQICN_API_KEY, HOPSWORKS_API_KEY, HOPSWORKS_PROJECT, GROQ_API_KEY`
and (optional) variables `CITY, CITY_LAT, CITY_LON, CITY_TZ, DASHBOARD_URL`, then push.

### Dashboard on Streamlit Community Cloud (once, ~3 minutes)

1. Sign in at **https://share.streamlit.io** with your GitHub account.
2. *Create app* → *Deploy a public app from GitHub* → repository `<you>/AgentWeather`, branch `main`,
   main file `app/streamlit_app.py`, pick a custom URL (e.g. `agentweather-lahore`).
3. *Advanced settings* → Python **3.11** → paste into **Secrets**:

   ```toml
   HOPSWORKS_API_KEY = "..."
   HOPSWORKS_PROJECT = "..."
   ```
4. *Deploy*. Streamlit Cloud installs `app/requirements.txt` and redeploys automatically on every
   push to `main`, so the dashboard never needs another click. Optionally store the URL as the
   `DASHBOARD_URL` repository variable: the hourly workflow then requests it to keep it warm.

---

## 2. What happens automatically

```
hourly.yml  (cron :07, :22, :37, :52; ends at once if this hour already succeeded)
  ├─ pipelines.feature_pipeline   OpenWeather + AQICN + Open-Meteo → fuse → impute → features → Hopsworks
  │                               (empty store ⇒ automatic 2-year backfill; missed hours ⇒ self-healing refill)
  ├─ pipelines.training_pipeline --if-missing   (only on the very first run)
  └─ pipelines.run_agents         LangGraph: load_state → forecast → alert → [report] → drift → persist
                                   └─ drift over threshold ⇒ GitHub issue/webhook + dispatch train.yml
train.yml   (daily 01:30 UTC, or dispatched by the Drift Agent; skipped if the last training was under 20 h ago)
  ├─ pipelines.eda                reports/EDA.md + figures
  ├─ pipelines.training_pipeline  3 families per metric, 1 deployed per metric, vs naive baseline, promote only if better
  ├─ pipelines.agent_report       reports/agent_performance.md (alert precision, drift, LLM failures, live skill)
  └─ commits reports/  (also keeps scheduled workflows from being auto-disabled after 60 idle days)
Streamlit Community Cloud  (on every push)  → redeploys the dashboard, which reads Hopsworks live
```

## 3. Architecture

* **Sources & fusion** (`agentweather/sources.py`, `fusion.py`): OpenWeather (current weather, air
  pollution current + history), AQICN (station AQI), Open-Meteo (weather archive/forecast, air quality,
  UV; no key). Column-wise **source priority**: AQI = AQICN › OpenWeather (PM→US-EPA AQI) › Open-Meteo;
  weather = Open-Meteo › OpenWeather; UV = Open-Meteo. The winning source is stored per row.
* **Imputation** (documented in `fusion.py`): fallback source → precipitation gaps = 0 → ≤6 h gaps
  time-interpolated (wind direction via sin/cos) → longer gaps hour-of-day median → ffill/bfill.
  Every row records which columns were imputed.
* **Features** (`features.py`): local hour/day/month/day-of-year (+ cyclic encodings), weekend flag,
  wind u/v, lags (1, 3, 6, 24 h), rates of change (1, 3, 24 h), rolling means (3, 6, 24 h), 24 h std/max,
  24 h rain total. **Targets** = observations shifted 24 h ahead; the newest 24 rows have no target and
  are used for forecasting only (row *t* forecasts *t+24*, so one run yields a full 24-hour curve).
* **Feature store** (Hopsworks): `weather_observations`, `weather_features`, `forecast_ledger`,
  `agent_call_log`, `agent_failure_log`, `drift_log`, `weather_alerts`, `weather_reports`, `agent_runs`,
  `model_metrics`, `shap_importance`.
* **Models** (`agentweather/models/`): for **every metric** three families are trained - **SARIMAX**
  (statistical; ARMA(2,1) + Fourier daily/yearly terms), **Random Forest** (classical ML) and an
  **LSTM** (deep learning, PyTorch, one network per metric) - and compared with the naive baseline
  (value 24 h earlier). Exactly **one model per metric** is deployed: the family with the lowest
  RMSE ÷ baseline RMSE over that metric's targets. Wind direction is modelled as sin/cos; precipitation
  includes a rain probability. Metrics: RMSE, MAE, R² per target (plus circular MAE for wind direction).
  The bundle is registered only if it beats the current production bundle **on the same validation window**.
* **Agents** (`agentweather/agents/`): one LangGraph graph; previous run state (active hazards, last
  report time) is loaded from `agent_runs` + the Forecast Ledger. Alert rules are fixed and documented in
  `agents/rules.py` (EPA AQI, NOAA heat index, WHO UV, Beaufort wind, rain intensity); the LLM only writes
  the wording for three audiences. LLM chain: `openai/gpt-oss-120b` → `qwen/qwen3.8-27b` → `openai/gpt-oss-20b` → any other available Groq chat model (auto-discovered, so retired models never break the agents) →
  deterministic template. Every LLM call (prompt, response, latency, status) is logged; failures also go
  to the failure log.
* **Drift**: data drift = PSI of the last 7 days vs training deciles (threshold 0.25); model drift =
  recent 24 h-ahead RMSE from the ledger ÷ validation RMSE (threshold 1.5). Scheduled and
  drift-triggered training share a 20 h cooldown, so together they run about once a day.
* **Storage**: GitHub Actions (Linux) saves Hopsworks tables directly as DELTA, without starting a job on the
  Hopsworks cluster. Check it any time with the manual workflow `storage_check.yml`. Windows and macOS can read
  these tables but not save to them.
* **Dashboard** (`app/streamlit_app.py`): forecasts + news report, agent activity & alerts, LLM call log
  and failures, drift charts & events, forecast-vs-actual, model metrics, SHAP global/local, interactive EDA.
  When no new data has arrived for a day, every page shows the last saved readings and forecasts under a
  "Not live" notice with the time of the last update.

## 4. Run locally (optional)

### In VS Code
1. Open the `AgentWeather` folder in VS Code and accept the recommended Python extensions.
2. **Terminal → Run Task → `Setup: install requirements`** (once).
3. Open `.env` and paste each key after its `=` sign. Everything else is already filled in.
4. **Run and Debug** (Ctrl+Shift+D): pick a step from the dropdown and press F5:
   `1. Check API keys` → `2. Backfill history` → `3. Train models` → `4. Hourly feature pipeline` →
   `5. Run agents` → `6. Dashboard` (opens http://localhost:8501).
   Or run **Terminal → Run Task → `Run: full local pipeline`** to do 2, 3 and 5 in one go.
5. When the keys check out: **Terminal → Run Task → `Deploy: push to GitHub and start the automation`**.
   From then on GitHub Actions runs everything; VS Code is only needed to change the code.

With a Hopsworks key in `.env`, local runs read and write the same Hopsworks feature store as GitHub
Actions does. Without it, they use `local_store/` instead.

### From a terminal
No keys needed for a local dry run: without `HOPSWORKS_API_KEY` everything is stored in `local_store/`
(Parquet), without OpenWeather/AQICN keys the pipeline uses Open-Meteo only, and without a Groq key the
agents use template text.

```powershell
python -m venv .venv; .\.venv\Scripts\pip install -r requirements.txt pytest streamlit plotly
```
```powershell
.\.venv\Scripts\python -m pipelines.backfill --days 120; .\.venv\Scripts\python -m pipelines.training_pipeline; .\.venv\Scripts\python -m pipelines.run_agents --force-report
```
```powershell
.\.venv\Scripts\streamlit run app\streamlit_app.py
```

## 5. Repository layout

```
agentweather/          config, sources, fusion, features, store (Hopsworks + local), ingest, training, explain, llm
agentweather/models/   baseline/random-forest, per-metric selection (+ bundle) · sarimax_model.py · lstm_model.py
agentweather/agents/   graph.py (LangGraph) · forecast/alert/report/drift agents · rules.py · notify.py
pipelines/             feature_pipeline · backfill · training_pipeline · run_agents · eda · agent_report
app/                   Streamlit dashboard
scripts/               setup_github.ps1 (one-time) · check_keys.py
reports/               auto-generated EDA, model metrics and agent performance (committed daily by CI)
REPORT.md              project report
```

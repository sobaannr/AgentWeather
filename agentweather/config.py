"""Central configuration. Every value can be overridden with an environment variable
(locally via a `.env` file, in CI via GitHub Secrets/Variables)."""
from __future__ import annotations

import os
from pathlib import Path

try:  # optional: load .env for local runs
    from dotenv import load_dotenv

    load_dotenv(Path(__file__).resolve().parents[1] / ".env")
except Exception:  # pragma: no cover
    pass


def _env(name: str, default: str | None = None) -> str | None:
    val = os.getenv(name)
    if val is not None:  # tolerate stray whitespace / a BOM pasted into a secret
        val = val.strip().lstrip("﻿").strip()
    return val if val not in (None, "") else default


ROOT = Path(__file__).resolve().parents[1]
LOCAL_DATA_DIR = Path(_env("AW_LOCAL_DATA_DIR", str(ROOT / "local_store")))
REPORTS_DIR = ROOT / "reports"

# ---------------------------------------------------------------- city
CITY = _env("CITY", "Lahore")
LAT = float(_env("CITY_LAT", "31.5204"))
LON = float(_env("CITY_LON", "74.3587"))
TIMEZONE = _env("CITY_TZ", "Asia/Karachi")
AQICN_STATION = _env("AQICN_STATION", f"geo:{LAT};{LON}")
AQICN_MAX_KM = float(_env("AQICN_MAX_KM", "25"))  # ignore AQICN stations farther than this from the city

# ---------------------------------------------------------------- API keys
OPENWEATHER_API_KEY = _env("OPENWEATHER_API_KEY")
AQICN_API_KEY = _env("AQICN_API_KEY")
HOPSWORKS_API_KEY = _env("HOPSWORKS_API_KEY")
HOPSWORKS_PROJECT = _env("HOPSWORKS_PROJECT")
HOPSWORKS_HOST = _env("HOPSWORKS_HOST", "eu-west.cloud.hopsworks.ai")  # Hopsworks Serverless cluster of this project
# Table format when saving from Windows or macOS, where every insert starts a job on the Hopsworks
# cluster. On Linux (GitHub Actions) tables are DELTA and are saved directly, see store.py.
HOPSWORKS_TABLE_FORMAT = _env("HOPSWORKS_TABLE_FORMAT", "ICEBERG")
GROQ_API_KEY = _env("GROQ_API_KEY")
GROQ_MODELS = [m.strip() for m in _env("GROQ_MODELS", "openai/gpt-oss-120b,qwen/qwen3.8-27b,openai/gpt-oss-20b").split(",") if m.strip()]
TEAM_WEBHOOK_URL = _env("TEAM_WEBHOOK_URL")  # optional Slack/Discord webhook for drift alerts
GITHUB_TOKEN = _env("GITHUB_TOKEN")
GITHUB_REPOSITORY = _env("GITHUB_REPOSITORY")
GITHUB_REF_NAME = _env("GITHUB_REF_NAME", "main")

# "hopsworks" | "local" | "auto" (auto = hopsworks if a key is present)
STORE_BACKEND = _env("AW_STORE", "auto")

# ---------------------------------------------------------------- data / training
BACKFILL_DAYS = int(_env("BACKFILL_DAYS", "730"))  # 2 years of hourly history
MIN_HISTORY_DAYS = 14          # below this the hourly pipeline auto-backfills
VALIDATION_DAYS = int(_env("VALIDATION_DAYS", "30"))
HORIZON = 24                   # hours ahead
RAIN_THRESHOLD_MM = 0.1        # an hour with >= 0.1 mm counts as "rain"
SARIMAX_TRAIN_DAYS = 60
LSTM_EPOCHS = int(_env("LSTM_EPOCHS", "25"))
MODEL_NAME = "agentweather_bundle"

# ---------------------------------------------------------------- drift
PSI_THRESHOLD = float(_env("PSI_THRESHOLD", "0.25"))
MODEL_DRIFT_RATIO = float(_env("MODEL_DRIFT_RATIO", "1.5"))
DRIFT_WINDOW_HOURS = 7 * 24
RETRAIN_COOLDOWN_HOURS = 20    # shared by drift and the daily schedule: about one training run a day
ALERT_COOLDOWN_HOURS = 12      # one drift notification per window

# ---------------------------------------------------------------- report
REPORT_EVERY_HOURS = 24

# The six public metrics and the model targets that implement them.
METRICS = ["aqi", "temperature", "precipitation", "humidity", "uv_index", "wind"]
# target name -> column holding the *current* value of that quantity
TARGETS = {
    "aqi": "aqi",
    "temperature": "temperature",
    "precipitation": "precipitation",
    "rain": "is_rain",
    "humidity": "humidity",
    "uv_index": "uv_index",
    "wind_speed": "wind_speed",
    "wind_dir_sin": "wind_dir_sin",
    "wind_dir_cos": "wind_dir_cos",
}
CLASSIFICATION_TARGETS = {"rain"}
# Each public metric gets exactly ONE model family; these are the targets that family must produce.
METRIC_TARGETS = {
    "aqi": ["aqi"],
    "temperature": ["temperature"],
    "precipitation": ["precipitation", "rain"],
    "humidity": ["humidity"],
    "uv_index": ["uv_index"],
    "wind": ["wind_speed", "wind_dir_sin", "wind_dir_cos"],
}
UNITS = {
    "aqi": "US AQI",
    "temperature": "Ã‚Â°C",
    "precipitation": "mm/h",
    "rain": "probability",
    "humidity": "%",
    "uv_index": "UV index",
    "wind_speed": "m/s",
    "wind_dir": "Ã‚Â° (from)",
}
# Raw observation columns kept in the observation feature group.
OBS_COLUMNS = [
    "aqi", "pm25", "pm10", "no2", "o3", "co", "so2",
    "temperature", "humidity", "precipitation", "uv_index",
    "wind_speed", "wind_dir", "pressure", "cloud_cover", "dew_point",
]

"""Exploratory data analysis for every metric -> reports/eda/*.png + reports/EDA.md.
Usage: python -m pipelines.eda   (runs daily before training in CI)"""
from pipelines._common import setup_logging

setup_logging()

import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from agentweather import config  # noqa: E402
from agentweather.store import get_store  # noqa: E402

METRICS = {"aqi": "AQI (US)", "temperature": "Temperature (°C)", "precipitation": "Precipitation (mm/h)",
           "humidity": "Relative humidity (%)", "uv_index": "UV index", "wind_speed": "Wind speed (m/s)",
           "wind_dir": "Wind direction (°)"}


def main() -> None:
    obs = get_store().read("weather_observations")
    if obs.empty:
        print("No observations yet")
        return
    out = config.REPORTS_DIR / "eda"
    out.mkdir(parents=True, exist_ok=True)
    obs = obs.set_index("timestamp").sort_index()
    local = obs.index.tz_localize("UTC").tz_convert(config.TIMEZONE)
    obs["hour"], obs["month"] = local.hour, local.month
    md = [f"# Exploratory data analysis - {config.CITY}", "",
          f"{len(obs):,} hourly observations from {obs.index.min()} to {obs.index.max()} UTC.", "",
          "## Summary statistics", "", "```", obs[list(METRICS)].describe().T.round(2).to_string(), "```", "",
          "## Imputation and sources", "",
          f"- Rows with at least one imputed value: {(obs['n_imputed'] > 0).mean():.1%}",
          f"- AQI source share: {obs['aqi_source'].value_counts(normalize=True).round(3).to_dict()}",
          f"- Weather source share: {obs['weather_source'].value_counts(normalize=True).round(3).to_dict()}", ""]

    for col, label in METRICS.items():
        s = obs[col].astype(float)
        fig, ax = plt.subplots(2, 2, figsize=(12, 7))
        s.resample("D").mean().plot(ax=ax[0, 0], title=f"{label} - daily mean", color="#3b6ea5")
        ax[0, 1].hist(s.dropna(), bins=50, color="#3b6ea5")
        ax[0, 1].set_title("Distribution")
        obs.groupby("hour")[col].agg(["mean", "std"]).plot(ax=ax[1, 0], title="Diurnal profile (local hour)")
        obs.groupby("month")[col].mean().plot(kind="bar", ax=ax[1, 1], title="Monthly mean", color="#7a9cc6")
        fig.tight_layout()
        fig.savefig(out / f"{col}.png", dpi=90)
        plt.close(fig)
        ac24 = s.autocorr(24) if s.std() > 0 else np.nan
        ac1 = s.autocorr(1) if s.std() > 0 else np.nan
        md += [f"## {label}", "", f"![{col}](eda/{col}.png)", "",
               f"- mean {s.mean():.2f}, median {s.median():.2f}, std {s.std():.2f}, min {s.min():.2f}, max {s.max():.2f}",
               f"- skewness {s.skew():.2f}; autocorrelation lag-1h {ac1:.2f}, lag-24h {ac24:.2f} "
               f"(lag-24h autocorrelation is what the persistence baseline exploits)",
               f"- peak hour (local): {int(obs.groupby('hour')[col].mean().idxmax())}:00", ""]

    corr = obs[[c for c in METRICS if c != "wind_dir"] + ["pm25", "pressure", "cloud_cover"]].corr()
    fig, ax = plt.subplots(figsize=(8, 6))
    im = ax.imshow(corr, cmap="RdBu_r", vmin=-1, vmax=1)
    ax.set_xticks(range(len(corr)), corr.columns, rotation=45, ha="right")
    ax.set_yticks(range(len(corr)), corr.columns)
    for i in range(len(corr)):
        for j in range(len(corr)):
            ax.text(j, i, f"{corr.iloc[i, j]:.2f}", ha="center", va="center", fontsize=7)
    fig.colorbar(im)
    fig.tight_layout()
    fig.savefig(out / "correlation.png", dpi=90)
    plt.close(fig)
    md += ["## Correlations", "", "![correlation](eda/correlation.png)", ""]
    (config.REPORTS_DIR / "EDA.md").write_text("\n".join(md), encoding="utf-8")
    print(f"EDA written to {config.REPORTS_DIR / 'EDA.md'}")


if __name__ == "__main__":
    main()

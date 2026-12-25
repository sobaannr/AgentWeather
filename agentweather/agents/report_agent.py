"""Weather Report Agent: one news-style report from the forecasts and alerts.
Runs daily and whenever the Alert Agent raises a new alert. Template fallback."""
from __future__ import annotations

import json

import pandas as pd

from .. import config
from ..aqi import aqi_category
from .rules import compass


def _local(ts) -> pd.Timestamp:
    return pd.Timestamp(ts).tz_localize("UTC").tz_convert(config.TIMEZONE)


def summarise(fc: pd.DataFrame) -> dict:
    t = fc.set_index("target_time")
    def mm(c):
        s = t[c]
        return {"min": round(float(s.min()), 1), "max": round(float(s.max()), 1),
                "max_at": _local(s.idxmax()).strftime("%a %H:%M"), "min_at": _local(s.idxmin()).strftime("%a %H:%M")}
    return {
        "aqi": mm("aqi") | {"category_peak": aqi_category(float(t["aqi"].max()))},
        "temperature_c": mm("temperature"), "humidity_pct": mm("humidity"), "uv_index": mm("uv_index"),
        "wind_speed_ms": mm("wind_speed"),
        "wind_direction_prevailing": compass(float(pd.Series(t["wind_dir"]).median())),
        "precipitation_total_mm": round(float(t["precipitation"].sum()), 1),
        "max_rain_probability_pct": round(float(t["rain_probability"].max()), 0),
        "window_local": f"{_local(t.index.min()):%a %d %b %H:%M} to {_local(t.index.max()):%a %d %b %H:%M}",
    }


def _template(city: str, s: dict, alerts: list[dict], current: dict) -> tuple[str, str]:
    lead = "warnings in force" if alerts else "no weather warnings"
    headline = (f"{city}: highs near {s['temperature_c']['max']:.0f}°C, air quality "
                f"{s['aqi']['category_peak'].lower()} - {lead}")
    rain = (f"Rain is likely, with up to {s['precipitation_total_mm']} mm expected and a peak chance of "
            f"{s['max_rain_probability_pct']:.0f}%." if s["max_rain_probability_pct"] >= 40 else
            f"Mostly dry conditions are expected (rain chance peaking at {s['max_rain_probability_pct']:.0f}%).")
    body = [
        f"{city} can expect temperatures between {s['temperature_c']['min']:.0f}°C and {s['temperature_c']['max']:.0f}°C "
        f"over the next 24 hours ({s['window_local']}), with the warmest hour around {s['temperature_c']['max_at']}.",
        f"The air quality index is forecast to range from {s['aqi']['min']:.0f} to {s['aqi']['max']:.0f}, peaking at a level "
        f"considered '{s['aqi']['category_peak']}' around {s['aqi']['max_at']}.",
        rain,
        f"Humidity will vary between {s['humidity_pct']['min']:.0f}% and {s['humidity_pct']['max']:.0f}%, and the UV index "
        f"will reach {s['uv_index']['max']:.0f} around {s['uv_index']['max_at']}. Winds from the "
        f"{s['wind_direction_prevailing']} will blow at up to {s['wind_speed_ms']['max']:.1f} m/s.",
    ]
    if alerts:
        gp = {a["label"] for a in alerts}
        body.append("Active alerts: " + "; ".join(sorted(gp)) + ". Check the alerts panel for advice for sensitive "
                    "groups and outdoor workers.")
    return headline, "\n\n".join(body)


def split_text(text: str | None) -> tuple[str, str] | None:
    """(headline, body) of an LLM answer, or None when it is too short to be a report."""
    if not text or len(text.split()) < 60:
        return None
    parts = text.strip().split("\n", 1)
    return parts[0].strip("# *").strip(), parts[1].strip() if len(parts) > 1 else ""


def run(state: dict) -> dict:
    from ..llm import chat

    fc = pd.DataFrame(state.get("forecast") or [])
    if fc.empty:
        return {"report": None}
    fc["target_time"] = pd.to_datetime(fc["target_time"])
    s = summarise(fc)
    alerts = [a for a in state.get("alerts", []) if a["audience"] == "general_public"] or state.get("alerts", [])
    alert_lines = sorted({f"{a['level']}: {a['label']} (peak {a['peak_value']:.1f})" for a in alerts})
    system = ("You are a newspaper weather correspondent. Write accurate, engaging, plain-English copy. "
              "Use ONLY the numbers provided. Format: first line is the headline (no markdown symbols), "
              "then a blank line, then 3-4 short paragraphs (170-260 words total).")
    user = (f"City: {config.CITY}\nCurrent conditions: {json.dumps(state.get('current', {}))}\n"
            f"24-hour forecast summary: {json.dumps(s)}\nActive alerts: {json.dumps(alert_lines)}\n"
            "Write today's weather report. Mention air quality, temperature, rain, humidity, UV and wind, "
            "and give practical advice if there are alerts.")
    text = chat(system, user, agent="report_agent", logger=state["logger"], max_tokens=700, temperature=0.6)
    source, written = "llm", split_text(text)
    if written:
        headline, body = written
    else:
        headline, body = _template(config.CITY, s, alerts, state.get("current", {}))
        source = "template"
    trigger = "new_alert" if state.get("new_alert") else "daily"
    return {"report": {"report_id": state["run_id"], "run_id": state["run_id"], "created_at": state["started_at"],
                       "headline": headline, "body": body, "source": source, "trigger": trigger,
                       "summary_json": json.dumps(s)}}

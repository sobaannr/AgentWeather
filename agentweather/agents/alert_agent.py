"""Alert Agent: fixed rules decide *whether* there is a hazard; the LLM only writes the wording
for three audiences. Template wording is the fallback when the LLM is unavailable or returns
something unusable."""
from __future__ import annotations

import json
import re

import pandas as pd

from .. import config
from ..llm import chat
from .rules import AUDIENCES, GP, OW, SG, evaluate_hazards

ADVICE = {
    "aqi": {GP: "limit prolonged outdoor exertion and keep windows closed during the worst hours",
            SG: "people with asthma, heart or lung disease, children and older adults should stay indoors and use an N95 mask outside",
            OW: "employers should schedule heavy work outside peak hours and provide N95 masks and extra breaks"},
    "temperature": {GP: "drink water regularly, avoid the midday sun and check on neighbours",
                    SG: "older adults, infants and people with chronic illness should stay in cool places",
                    OW: "follow a work-rest cycle, hydrate every 20 minutes and move strenuous tasks to cooler hours"},
    "precipitation": {GP: "avoid flooded underpasses, drive slowly and carry rain gear",
                      SG: "people with limited mobility should avoid travel during heavy showers",
                      OW: "secure sites, avoid trenches and electrical work during heavy rain"},
    "humidity": {GP: "stay hydrated and ventilate indoor spaces",
                 SG: "people with respiratory conditions should keep medication at hand",
                 OW: "take more frequent breaks; sweat evaporates poorly in humid air"},
    "uv_index": {GP: "use SPF 30+ sunscreen, sunglasses and a hat between 11:00 and 16:00",
                 SG: "children and fair-skinned people should avoid direct midday sun",
                 OW: "wear long sleeves and wide-brim hats and seek shade during peak UV"},
    "wind": {GP: "secure loose objects and take care near trees and hoardings",
             SG: "older adults should avoid unnecessary travel during the strongest gusts",
             OW: "suspend crane and work-at-height operations above safe wind limits"},
}
AUD_LABEL = {GP: "General public", SG: "Sensitive groups", OW: "Outdoor workers"}


def _when(h: dict) -> str:
    to_local = lambda s: pd.Timestamp(s).tz_localize("UTC").tz_convert(config.TIMEZONE).strftime("%a %H:%M")  # noqa: E731
    return f"{to_local(h['start_time'])}-{to_local(h['end_time'])}"


def _template(h: dict, audience: str) -> str:
    unit = config.UNITS.get(h["metric"] if h["metric"] != "wind" else "wind_speed", "")
    extra = f" from the {h['direction']}" if h.get("direction") else ""
    return (f"{h['level'].upper()}: {h['label']} expected in {config.CITY} ({_when(h)} local), peaking near "
            f"{h['peak_value']:.1f} {unit}{extra}. {AUD_LABEL[audience]}: {ADVICE[h['metric']][audience]}.")


def _parse(text: str | None) -> dict:
    if not text:
        return {}
    m = re.search(r"\{.*\}", text, re.S)
    try:
        return json.loads(m.group(0)) if m else {}
    except Exception:  # noqa: BLE001
        return {}


def run(state: dict) -> dict:
    fc = pd.DataFrame(state.get("forecast") or [])
    if fc.empty:
        return {"hazards": [], "alerts": [], "new_alert": False}
    fc["target_time"] = pd.to_datetime(fc["target_time"])
    hazards = evaluate_hazards(fc.set_index("target_time"))

    llm_text = {}
    if hazards:
        brief = [{k: h[k] for k in ("hazard_key", "label", "level", "peak_value", "audiences")} |
                 {"window_local": _when(h), "direction": h.get("direction", "")} for h in hazards]
        system = ("You write short public weather/air-quality safety alerts. Be factual, calm and specific. "
                  "Never invent numbers beyond those given. Each message <= 45 words.")
        user = (f"City: {config.CITY}. Hazards detected by fixed rules for the next 24 hours:\n"
                f"{json.dumps(brief, indent=1)}\n\nFor every hazard_key write one message per listed audience "
                f"(general_public, sensitive_groups, outdoor_workers). Respond with JSON only, shaped as "
                '{"<hazard_key>": {"<audience>": "<message>"}}.')
        llm_text = _parse(chat(system, user, agent="alert_agent", logger=state["logger"], max_tokens=900))

    alerts = []
    for h in hazards:
        for aud in AUDIENCES:
            if aud not in h["audiences"]:
                continue
            msg = (llm_text.get(h["hazard_key"]) or {}).get(aud)
            ok = isinstance(msg, str) and 15 <= len(msg) <= 600
            alerts.append({
                "alert_id": f"{state['run_id']}:{h['hazard_key']}:{aud}", "run_id": state["run_id"],
                "created_at": state["started_at"], "hazard_key": h["hazard_key"], "metric": h["metric"],
                "level": h["level"], "audience": aud, "label": h["label"], "peak_value": h["peak_value"],
                "peak_time": pd.Timestamp(h["peak_time"]), "start_time": pd.Timestamp(h["start_time"]),
                "end_time": pd.Timestamp(h["end_time"]), "threshold": h["threshold"],
                "message": msg.strip() if ok else _template(h, aud), "source": "llm" if ok else "template",
            })
    previous = set(state.get("previous", {}).get("active_hazards", []))
    new_keys = [h["hazard_key"] for h in hazards if h["hazard_key"] not in previous]
    return {"hazards": hazards, "alerts": alerts, "new_alert": bool(new_keys), "new_hazard_keys": new_keys}

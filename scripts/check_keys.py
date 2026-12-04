"""Check every key in .env with one small test request per service.
Prints only OK / the problem - never the key values.   Usage: python scripts/check_keys.py"""
from __future__ import annotations

import sys
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from agentweather import config  # noqa: E402  (loads .env)

TIMEOUT = 30


def _status(r: requests.Response, ok_codes=(200,)) -> tuple[bool, str]:
    if r.status_code in ok_codes:
        return True, "OK"
    hint = {400: "key rejected (check it was copied completely)",
            401: "key rejected (wrong, or not activated yet)", 403: "key lacks permission",
            429: "rate-limited (key works, try again later)"}.get(r.status_code, "")
    return False, f"HTTP {r.status_code} {hint}".strip()


def openweather():
    r = requests.get("https://api.openweathermap.org/data/2.5/weather", timeout=TIMEOUT,
                     params={"lat": config.LAT, "lon": config.LON, "appid": config.OPENWEATHER_API_KEY})
    ok, msg = _status(r)
    if r.status_code == 401:
        msg += " - new OpenWeather keys can take 1-2 hours to start working"
    return ok, msg


def aqicn():
    r = requests.get(f"https://api.waqi.info/feed/{config.AQICN_STATION}/", timeout=TIMEOUT,
                     params={"token": config.AQICN_API_KEY})
    if r.status_code != 200:
        return _status(r)
    body = r.json()
    if body.get("status") == "ok":
        return True, f"OK (station: {body['data'].get('city', {}).get('name', '?')}, AQI {body['data'].get('aqi')})"
    return False, f"AQICN says: {body.get('data')}"


def groq():
    return _status(requests.get("https://api.groq.com/openai/v1/models", timeout=TIMEOUT,
                                headers={"Authorization": f"Bearer {config.GROQ_API_KEY}"}))


def huggingface():
    r = requests.get("https://huggingface.co/api/whoami-v2", timeout=TIMEOUT,
                     headers={"Authorization": f"Bearer {config.HF_TOKEN}"})
    if r.status_code != 200:
        return _status(r)
    info = r.json()
    role = (info.get("auth", {}).get("accessToken", {}) or {}).get("role", "?")
    if role not in ("write", "fineGrained", "admin"):
        return False, f"token works but its type is '{role}' - create a WRITE token"
    return True, f"OK (user {info.get('name')}, token type {role})"


def hopsworks_check():
    try:
        import hopsworks
    except ImportError:
        return False, "hopsworks library not installed - run the task 'Setup: install requirements' first"
    kwargs = {"api_key_value": config.HOPSWORKS_API_KEY}
    if config.HOPSWORKS_PROJECT:
        kwargs["project"] = config.HOPSWORKS_PROJECT
    if config.HOPSWORKS_HOST:
        kwargs["host"] = config.HOPSWORKS_HOST
    project = hopsworks.login(**kwargs)
    project.get_feature_store()
    return True, f"OK (project {project.name})"


CHECKS = [
    ("Hopsworks", "HOPSWORKS_API_KEY", hopsworks_check, True),
    ("Groq", "GROQ_API_KEY", groq, True),
    ("OpenWeather", "OPENWEATHER_API_KEY", openweather, True),
    ("AQICN", "AQICN_API_KEY", aqicn, True),
    ("Hugging Face", "HF_TOKEN", huggingface, True),]


def main() -> int:
    print(f"\nChecking keys from .env  (city: {config.CITY})\n")
    failures = 0
    for name, var, fn, required in CHECKS:
        if not getattr(config, var, None):
            label = "MISSING" if required else "not set (optional)"
            failures += required
            print(f"  {name:<13} {label}  -> paste it after {var}= in .env")
            continue
        try:
            ok, msg = fn()
        except Exception as e:  # noqa: BLE001 - report the error type only (messages can contain URLs/keys)
            ok, msg = False, f"error: {type(e).__name__}"
        failures += (not ok) and required
        print(f"  {name:<13} {'OK  ' if ok else 'FAIL'}  {msg if not ok or msg != 'OK' else ''}".rstrip())
    print("\nAll required keys work - you can run the pipeline or push to GitHub.\n" if not failures
          else f"\n{failures} required key(s) need attention.\n")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())

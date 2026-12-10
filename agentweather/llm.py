"""LLM access (Groq, OpenAI-compatible endpoint) with logging and fallbacks.

Fallback chain for every call:  primary Groq model -> secondary Groq model(s) -> caller's
deterministic template.  Every attempt is logged (prompt, response, latency, status); failed
attempts are also written to the failure log.
"""
from __future__ import annotations

import logging
import re
import time
import uuid
from datetime import datetime, timezone

import pandas as pd
import requests

from . import config

log = logging.getLogger(__name__)
GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
GROQ_MODELS_URL = "https://api.groq.com/openai/v1/models"
_THINK = re.compile(r"<think>.*?</think>", re.S)  # some reasoning models put their reasoning in the text
_NOT_CHAT = ("whisper", "guard", "orpheus", "tts", "embed", "safeguard")
_chain_cache: list[str] | None = None


def model_chain() -> list[str]:
    """Configured GROQ_MODELS that the key can use, followed by every other available chat model
    (largest context first). Groq retires models regularly; this keeps the agents working without edits."""
    global _chain_cache
    if _chain_cache is not None:
        return _chain_cache
    try:
        r = requests.get(GROQ_MODELS_URL, timeout=20, headers={"Authorization": f"Bearer {config.GROQ_API_KEY}"})
        r.raise_for_status()
        avail = [m for m in r.json().get("data", []) if m.get("active", True)
                 and not any(k in m["id"].lower() for k in _NOT_CHAT) and (m.get("context_window") or 0) >= 8000]
        ids = {m["id"] for m in avail}
        extra = [m["id"] for m in sorted(avail, key=lambda m: -(m.get("context_window") or 0))
                 if m["id"] not in config.GROQ_MODELS]
        _chain_cache = [m for m in config.GROQ_MODELS if m in ids] + extra
        missing = [m for m in config.GROQ_MODELS if m not in ids]
        if missing:
            log.warning("Groq models no longer available (skipped): %s", missing)
    except Exception as e:  # noqa: BLE001 - listing failed: just try the configured list
        log.warning("Could not list Groq models (%s); using GROQ_MODELS as configured", type(e).__name__)
        _chain_cache = list(config.GROQ_MODELS)
    return _chain_cache or list(config.GROQ_MODELS)


class CallLogger:
    """Collects LLM-call and failure rows during one agent run; flushed to the store at the end."""

    def __init__(self, run_id: str):
        self.run_id = run_id
        self.calls: list[dict] = []
        self.failures: list[dict] = []

    def record(self, agent: str, model: str, prompt: str, response: str, latency_s: float,
               status: str, error: str = "", attempt: int = 1) -> None:
        row = {"call_id": uuid.uuid4().hex, "run_id": self.run_id, "agent": agent, "model": model,
               "prompt": prompt, "response": response, "latency_s": latency_s, "status": status,
               "error": error[:2000], "attempt": attempt,
               "timestamp": pd.Timestamp(datetime.now(timezone.utc)).tz_localize(None)}
        self.calls.append(row)
        if status != "ok":
            self.failures.append(row)

    def failure(self, agent: str, error: str) -> None:
        """Non-LLM agent error (e.g. a node raised)."""
        self.record(agent, "-", "", "", 0.0, "agent_error", error)

    def flush(self, store) -> None:
        if self.calls:
            store.insert("agent_call_log", pd.DataFrame(self.calls))
        if self.failures:
            store.insert("agent_failure_log", pd.DataFrame(self.failures))


def chat(system: str, user: str, *, agent: str, logger: CallLogger, max_tokens: int = 700,
         temperature: float = 0.4) -> str | None:
    """Return the model's text, or None when every model failed (caller then uses its template)."""
    prompt = f"[system]\n{system}\n\n[user]\n{user}"
    if not config.GROQ_API_KEY:
        logger.record(agent, "none", prompt, "", 0.0, "skipped", "GROQ_API_KEY not configured")
        return None
    for attempt, model in enumerate(model_chain(), start=1):
        t0 = time.perf_counter()
        try:
            body = {"model": model, "temperature": temperature, "max_tokens": max_tokens,
                    "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}]}
            if "gpt-oss" in model:  # reasoning model: keep reasoning short and leave room for the answer
                body.update(reasoning_effort="low", max_tokens=max_tokens + 1500)
            r = requests.post(GROQ_URL, timeout=60, headers={"Authorization": f"Bearer {config.GROQ_API_KEY}"},
                              json=body)
            latency = time.perf_counter() - t0
            if r.status_code != 200:
                raise RuntimeError(f"HTTP {r.status_code}: {r.text[:500]}")
            text = _THINK.sub("", r.json()["choices"][0]["message"].get("content") or "").strip()
            if not text:
                raise RuntimeError("empty response")
            logger.record(agent, model, prompt, text, latency, "ok", attempt=attempt)
            return text
        except Exception as e:  # noqa: BLE001
            latency = time.perf_counter() - t0
            log.warning("LLM call (%s, %s) failed: %s", agent, model, e)
            logger.record(agent, model, prompt, "", latency, "error", str(e), attempt=attempt)
            if "429" in str(e):
                time.sleep(2)
    return None

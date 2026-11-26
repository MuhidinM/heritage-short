"""Smoke test: one tiny call to each provider, latency logged to runs.jsonl. Tells you early what works."""

from __future__ import annotations

import os
import shutil
import subprocess
import time
from typing import Any, Callable

import requests

from pipeline.common import OUT, ensure_dir, log_call

TEST_TEXT = "ሰላም፤ ይህ የድምፅ ሙከራ ነው።"  # "Hello, this is a voice test."


def _check(name: str, fn: Callable[[], Any]) -> None:
    t0 = time.time()
    try:
        detail = fn()
        log_call("smoke", name, str(detail), latency_s=time.time() - t0)
        print(f"  OK    {name:<11} {time.time() - t0:6.1f}s  {detail}")
    except Exception as exc:  # noqa: BLE001
        log_call("smoke", name, "-", latency_s=time.time() - t0, status="error", error=str(exc)[:300])
        print(f"  FAIL  {name:<11} {str(exc)[:160]}")


def _addis() -> str:
    key = os.environ["ADDIS_API_KEY"]
    r = requests.get("https://api.addisassistant.com/api/v1/voice/voices", params={"language": "am"},
                     headers={"x-api-key": key}, timeout=30)
    r.raise_for_status()
    body = r.json()
    voices = body.get("data", body)
    if isinstance(voices, dict):
        voices = voices.get("voices", voices.get("items", []))
    ids = [f"{v.get('id')} ({v.get('name')}, {v.get('gender')})" for v in voices
           if isinstance(v, dict) and v.get("is_available", True)]
    return f"amharic voices: {ids}"


def _gemini() -> str:
    from pipeline.narration import _gemini as tts

    dst = ensure_dir(OUT / "_smoke") / "gemini.wav"
    tts(TEST_TEXT, {"gemini_voice": "Charon"}, dst)
    return f"wrote {dst.name}"


def _cloudflare() -> str:
    acct, token = os.environ["CLOUDFLARE_ACCOUNT_ID"], os.environ["CLOUDFLARE_API_TOKEN"]
    r = requests.get("https://api.cloudflare.com/client/v4/user/tokens/verify", headers={"Authorization": f"Bearer {token}"}, timeout=30)
    r.raise_for_status()
    url = f"https://api.cloudflare.com/client/v4/accounts/{acct}/ai/run/@cf/black-forest-labs/flux-1-schnell"
    r = requests.post(url, headers={"Authorization": f"Bearer {token}"}, json={"prompt": "a clay coffee pot, ink drawing", "steps": 4}, timeout=120)
    r.raise_for_status()
    return "token valid, flux-1-schnell answered"


def _kaggle() -> str:
    from pipeline.common import kaggle_bin

    out = subprocess.run([kaggle_bin(), "kernels", "list", "--mine", "--page-size", "1"], capture_output=True, text=True, timeout=60)
    if out.returncode != 0:
        raise RuntimeError((out.stderr or out.stdout).strip()[-300:])
    return "authenticated"


def _ffmpeg() -> str:
    if not shutil.which("ffmpeg"):
        raise RuntimeError("ffmpeg not on PATH")
    return "found"


def run_all() -> None:
    print("smoke test")
    checks = [("ffmpeg", _ffmpeg), ("addis", _addis), ("cloudflare", _cloudflare), ("kaggle", _kaggle)]
    if os.environ.get("SMOKE_GEMINI"):  # Gemini TTS is optional (comparison only)
        checks.append(("gemini", _gemini))
    for name, fn in checks:
        _check(name, fn)

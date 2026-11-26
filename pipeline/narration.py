"""Stage: narration. One WAV per shot in outputs/narration/<id>.wav.

Providers (storyboard voice.provider, or --provider to compare):
  addis   Addis AI voice API. Text is sent in Ge'ez script, as written in the storyboard.
  gemini  Gemini TTS (Interactions API). Free tier; Amharic listed as supported.
  mms     Meta mms-tts-amh, local. Licence CC-BY-NC 4.0; needs uroman romanisation (done here).
"""

from __future__ import annotations

import base64
import os
import time
from pathlib import Path
from typing import Any

import requests

from pipeline.common import OUT, ensure_dir, ffmpeg_bin, input_hash, is_fresh, log_call, mark, media_seconds, need, retry, run

ADDIS_URL = "https://api.addisassistant.com/api/v1/voice/generations"
GEMINI_URL = "https://generativelanguage.googleapis.com/v1beta/interactions"


def _to_wav(src: Path, dst: Path) -> None:
    """Normalise any audio to 44.1 kHz mono 16-bit WAV, with an 80 ms fade-out so no line ends on a click."""
    run([ffmpeg_bin(), "-y", "-i", str(src), "-af", "areverse,afade=t=in:d=0.08,areverse",
         "-ac", "1", "-ar", "44100", "-c:a", "pcm_s16le", str(dst)])


def _addis(text: str, voice: dict[str, Any], dst: Path, shot_id: str, fresh: bool = False) -> dict[str, Any]:
    voice_id = os.environ.get("ADDIS_VOICE_ID") or voice.get("addis_voice_id", "am-muaz")
    # The end marker makes the voice finish the sentence instead of stopping on the last syllable (F07).
    spoken = text + voice.get("end_marker", "")
    settings = {"speed": voice["addis_speed"]} if "addis_speed" in voice else {}
    body: dict[str, Any] = {
        "text": spoken,
        "voice_id": voice_id,
        "language": "am",
        "output_format": "wav_44100",
        # Addis replays the same clip for a repeated request id (idempotency), so --force adds a nonce for a new take.
        "client_request_id": f"heritage-{shot_id}-{input_hash(spoken, voice_id, settings)}" + (f"-{int(time.time())}" if fresh else ""),
    }
    if settings:
        body["voice_settings"] = settings  # only speed is applied; stability is ignored by the API
    headers = {"x-api-key": need("ADDIS_API_KEY"), "content-type": "application/json"}

    def call() -> bytes:
        r = requests.post(ADDIS_URL, json=body, headers=headers, timeout=120)
        r.raise_for_status()
        data = r.json().get("data", r.json())
        url = data.get("audio_url")
        if not url:
            raise RuntimeError(f"no audio_url in response keys {list(data)}")
        # The signed URL expires, so download it straight away.
        audio = requests.get(url, timeout=120)
        audio.raise_for_status()
        return audio.content

    raw = dst.with_suffix(".addis.wav")
    raw.write_bytes(retry(call, what="addis tts"))
    _to_wav(raw, dst)
    raw.unlink(missing_ok=True)
    return {"model": "addis-voices-2", "params": {"voice_id": voice_id, "language": "am", "output_format": "wav_44100",
                                                  "voice_settings": settings, "end_marker": voice.get("end_marker", "")}}


def _gemini(text: str, voice: dict[str, Any], dst: Path) -> dict[str, Any]:
    model = os.environ.get("GEMINI_TTS_MODEL", "gemini-3.8-flash-tts")
    voice_name = voice.get("gemini_voice", "Charon")
    style = voice.get("style_note", "")
    content: dict[str, Any] = {"type": "text", "text": text}
    if style:
        content["annotations"] = [{"type": "speech_metadata", "style": style}]
    body = {
        "model": model,
        "input": [{"type": "user_input", "content": [content]}],
        "response_format": {"type": "audio"},
        "generation_config": {"speech_config": [{"voice": voice_name}]},
    }
    headers = {"x-goog-api-key": need("GEMINI_API_KEY"), "content-type": "application/json"}

    def call() -> bytes:
        r = requests.post(GEMINI_URL, json=body, headers=headers, timeout=180)
        r.raise_for_status()
        audio = None
        for step in r.json().get("steps", []):
            for part in step.get("content", []) or []:
                if part.get("type") == "audio" and part.get("data"):
                    audio = part["data"]
        if not audio:
            raise RuntimeError("no audio in Gemini response")
        return base64.b64decode(audio)

    raw = dst.with_suffix(".gemini.wav")  # unary responses are complete WAV, 24 kHz mono
    raw.write_bytes(retry(call, what="gemini tts"))
    _to_wav(raw, dst)
    raw.unlink(missing_ok=True)
    return {"model": model, "params": {"voice": voice_name, "style": style}}


_MMS: dict[str, Any] = {}


def _mms(text: str, dst: Path) -> dict[str, Any]:
    import numpy as np  # local import: only needed for this provider
    import scipy.io.wavfile
    import torch
    import uroman as ur
    from transformers import AutoTokenizer, VitsModel

    if not _MMS:
        _MMS["model"] = VitsModel.from_pretrained("facebook/mms-tts-amh")
        _MMS["tok"] = AutoTokenizer.from_pretrained("facebook/mms-tts-amh")
        _MMS["uroman"] = ur.Uroman()
    latin = _MMS["uroman"].romanize_string(text)  # the checkpoint requires romanised input
    inputs = _MMS["tok"](latin, return_tensors="pt")
    with torch.no_grad():
        wave = _MMS["model"](**inputs).waveform[0].numpy()
    raw = dst.with_suffix(".mms.wav")
    scipy.io.wavfile.write(raw, _MMS["model"].config.sampling_rate, (wave * 32767).astype(np.int16))
    _to_wav(raw, dst)
    raw.unlink(missing_ok=True)
    return {"model": "facebook/mms-tts-amh", "params": {"romanised": latin[:80]}}


def generate(board: dict[str, Any], shots: list[dict[str, Any]], *, provider: str | None = None,
             force: bool = False, out_dir: Path | None = None) -> None:
    voice = board["voice"]
    provider = provider or voice["provider"]
    out = ensure_dir(out_dir or OUT / "narration")
    for shot in shots:
        text = shot["narration"]["text"].strip()
        dst = out / f"{shot['id']}.wav"
        if not text:
            continue
        # Only what changes the audio: gap_s is used at assembly, so changing it must not regenerate lines.
        audio_keys = {k: v for k, v in voice.items() if k != "gap_s"}
        if provider == "addis" and os.environ.get("ADDIS_VOICE_ID"):  # the env override changes the audio too
            audio_keys["addis_voice_id"] = os.environ["ADDIS_VOICE_ID"]
        h = input_hash(text, provider, audio_keys)
        if not force and is_fresh(dst, h):
            log_call("narration", provider, "-", shot=shot["id"], cache_hit=True, output=str(dst.relative_to(OUT.parent)))
            continue
        print(f"  narration {shot['id']} via {provider}")
        t0 = time.time()
        try:
            if provider == "addis":
                info = _addis(text, voice, dst, shot["id"], fresh=force)
            elif provider == "gemini":
                info = _gemini(text, voice, dst)
            elif provider == "mms":
                info = _mms(text, dst)
            else:
                raise SystemExit(f"unknown narration provider {provider}")
        except Exception as exc:
            log_call("narration", provider, "-", shot=shot["id"], latency_s=time.time() - t0, status="error", error=str(exc)[:300])
            raise
        mark(dst, h, provider=provider, **info)
        secs = media_seconds(dst)
        cost = round(secs / 60 * 5 / 155, 5) if provider == "addis" else 0.0  # 5 ETB/min, ~155 ETB per USD
        log_call("narration", provider, info["model"], shot=shot["id"], params={**info["params"], "audio_s": round(secs, 2)}, cost_usd=cost,
                 latency_s=time.time() - t0, output=str(dst.relative_to(OUT.parent)))

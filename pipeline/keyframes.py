"""Stage: keyframes. One image per shot in outputs/keyframes/<id>.png, conditioned on the reference sheets.

Providers (KEYFRAME_PROVIDER in .env, or --provider):
  cloudflare  FLUX.2 klein on Cloudflare Workers AI, with the shot's reference images attached.
              Falls back to text-only FLUX.1 schnell if CF_IMAGE_MODEL is set to it.
  manual      Images made by hand (e.g. Nano Banana in the Gemini app) and dropped in
              inputs/keyframes/<id>.png|jpg. The stage copies them in, hashes them and logs them,
              and writes outputs/keyframes/PROMPTS.md with the exact prompt + refs to paste.
"""

from __future__ import annotations

import base64
import io
import os
import time
from pathlib import Path
from typing import Any

import requests
from PIL import Image

from pipeline.common import OUT, ROOT, ensure_dir, input_hash, is_fresh, log_call, mark, need, retry

CF_URL = "https://api.cloudflare.com/client/v4/accounts/{account}/ai/run/{model}"
DEFAULT_MODEL = "@cf/black-forest-labs/flux-2-klein-9b"


def full_prompt(board: dict[str, Any], shot: dict[str, Any]) -> str:
    return f"{shot['keyframe']['prompt']}. Keep the characters, clothing, room and art style exactly as in the reference images. {board['style']}"


def _ref_bytes(path: Path, max_side: int = 1024) -> bytes:
    img = Image.open(path).convert("RGB")
    img.thumbnail((max_side, max_side))
    buf = io.BytesIO()
    img.save(buf, "JPEG", quality=90)
    return buf.getvalue()


def _cloudflare(board: dict[str, Any], shot: dict[str, Any], dst: Path) -> dict[str, Any]:
    refs = [ROOT / board["references"][r] for r in shot["keyframe"]["refs"]]
    w, h = board["output"]["landscape"]
    prompt = full_prompt(board, shot)
    model = render(prompt, refs, shot["keyframe"]["seed"], (w, h), dst)
    return {"model": model, "params": {"width": w, "height": h, "refs": shot["keyframe"]["refs"], "prompt": prompt[:200]}}


GEMINI_IMAGE_URL = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"


def render_gemini(prompt: str, refs: list[Path], dst: Path, model: str | None = None) -> str:
    """One Nano Banana (Gemini image) call: the reference images first, in order, then the prompt."""
    model = model or os.environ.get("GEMINI_IMAGE_MODEL", "gemini-3.1-flash-image")
    parts: list[dict[str, Any]] = [
        {"inline_data": {"mime_type": "image/jpeg", "data": base64.b64encode(_ref_bytes(p, 1536)).decode()}} for p in refs
    ]
    parts.append({"text": prompt})
    body = {"contents": [{"role": "user", "parts": parts}],
            "generationConfig": {"responseModalities": ["TEXT", "IMAGE"], "imageConfig": {"aspectRatio": "16:9"}}}
    headers = {"x-goog-api-key": need("GEMINI_API_KEY"), "content-type": "application/json"}

    def call() -> bytes:
        r = requests.post(GEMINI_IMAGE_URL.format(model=model), json=body, headers=headers, timeout=300)
        if r.status_code >= 400:
            raise RuntimeError(f"HTTP {r.status_code}: {r.text[:400]}")
        for cand in r.json().get("candidates", []):
            for part in cand.get("content", {}).get("parts", []):
                data = part.get("inlineData") or part.get("inline_data")
                if data and data.get("data"):
                    return base64.b64decode(data["data"])
        raise RuntimeError(f"no image in response: {r.text[:400]}")

    data = retry(call, what=f"gemini-image {dst.stem}", tries=2)
    Image.open(io.BytesIO(data)).convert("RGB").save(dst, "PNG")
    return model


def render(prompt: str, refs: list[Path], seed: int, size: tuple[int, int], dst: Path) -> str:
    """One FLUX.2 call. refs[0] is the base image when the prompt is an edit ("in the first image ...")."""
    account, token = need("CLOUDFLARE_ACCOUNT_ID"), need("CLOUDFLARE_API_TOKEN")
    model = os.environ.get("CF_IMAGE_MODEL", DEFAULT_MODEL)
    w, h = size
    url = CF_URL.format(account=account, model=model)
    headers = {"Authorization": f"Bearer {token}"}

    if "flux-2" in model:
        # FLUX.2 takes multipart form data; reference images go in input_image_0..3.
        fields = {"prompt": prompt, "width": str(w), "height": str(h), "seed": str(seed), "steps": os.environ.get("CF_STEPS", "4")}
        files = {f"input_image_{i}": (f"ref{i}.jpg", _ref_bytes(p), "image/jpeg") for i, p in enumerate(refs)}
        send = lambda: requests.post(url, headers=headers, data=fields, files=files, timeout=180)  # noqa: E731
    else:
        payload = {"prompt": prompt[:2048], "seed": seed, "steps": 8}
        send = lambda: requests.post(url, headers=headers, json=payload, timeout=180)  # noqa: E731

    def call() -> bytes:
        r = send()
        if r.status_code >= 400:
            raise RuntimeError(f"HTTP {r.status_code}: {r.text[:300]}")
        if r.headers.get("content-type", "").startswith("image/"):
            return r.content
        body = r.json()
        image = (body.get("result") or {}).get("image") or body.get("image")
        if not image:
            raise RuntimeError(f"no image in response: {str(body)[:300]}")
        return base64.b64decode(image)

    data = retry(call, what=f"cloudflare {dst.stem}")
    Image.open(io.BytesIO(data)).convert("RGB").save(dst, "PNG")
    return model


def _manual(shot: dict[str, Any], dst: Path) -> dict[str, Any]:
    for ext in ("png", "jpg", "jpeg"):
        src = ROOT / "inputs" / "keyframes" / f"{shot['id']}.{ext}"
        if src.exists():
            Image.open(src).convert("RGB").save(dst, "PNG")
            return {"model": "gemini-3-pro-image (Nano Banana Pro, AI Studio playground)", "params": {"source": str(src.relative_to(ROOT))}}
    raise FileNotFoundError(f"put the keyframe for {shot['id']} in inputs/keyframes/{shot['id']}.png")


def write_prompt_sheet(board: dict[str, Any], shots: list[dict[str, Any]], out: Path) -> None:
    lines = ["# Keyframe prompts (generated from storyboard.json)", "",
             "For manual generation: attach the listed reference images, paste the prompt, save as inputs/keyframes/<id>.png", ""]
    for s in shots:
        refs = ", ".join(board["references"][r] for r in s["keyframe"]["refs"])
        lines += [f"## {s['id']} (act {s['act']}, {s['duration_s']}s)", f"Attach: {refs}", "", full_prompt(board, s), ""]
    (out / "PROMPTS.md").write_text("\n".join(lines), encoding="utf-8")


def generate(board: dict[str, Any], shots: list[dict[str, Any]], *, provider: str | None = None, force: bool = False) -> None:
    base_provider = provider or os.environ.get("KEYFRAME_PROVIDER", "cloudflare")
    out = ensure_dir(OUT / "keyframes")
    write_prompt_sheet(board, board["shots"], out)
    for shot in shots:
        dst = out / f"{shot['id']}.png"
        use_ref = shot["keyframe"].get("use_ref")
        if use_ref:  # the reference image already is the right picture (e.g. the shoes at the door)
            src = ROOT / board["references"][use_ref]
            h = input_hash("use_ref", src, board["output"]["landscape"])
            if force or not is_fresh(dst, h):
                w, hgt = board["output"]["landscape"]
                img = Image.open(src).convert("RGB")
                scale = max(w / img.width, hgt / img.height)
                img = img.resize((round(img.width * scale), round(img.height * scale)), Image.LANCZOS)
                left, top = (img.width - w) // 2, (img.height - hgt) // 2
                img.crop((left, top, left + w, top + hgt)).save(dst, "PNG")
                mark(dst, h, provider="use_ref", ref=use_ref)
                log_call("keyframes", "use_ref", "reference image", shot=shot["id"], params={"ref": use_ref}, output=str(dst.relative_to(ROOT)))
            continue
        provider = shot["keyframe"].get("provider") or base_provider  # per-shot override wins
        refs = [ROOT / board["references"][r] for r in shot["keyframe"]["refs"]]
        manual_src = [p for p in (ROOT / "inputs" / "keyframes").glob(f"{shot['id']}.*")] if provider == "manual" else []
        h = input_hash(provider, os.environ.get("CF_IMAGE_MODEL", DEFAULT_MODEL), full_prompt(board, shot),
                       shot["keyframe"]["seed"], refs, manual_src)
        if not force and is_fresh(dst, h):
            log_call("keyframes", provider, "-", shot=shot["id"], cache_hit=True, output=str(dst.relative_to(ROOT)))
            continue
        print(f"  keyframe {shot['id']} via {provider}")
        t0 = time.time()
        try:
            info = _cloudflare(board, shot, dst) if provider == "cloudflare" else _manual(shot, dst)
        except Exception as exc:
            log_call("keyframes", provider, "-", shot=shot["id"], latency_s=time.time() - t0, status="error", error=str(exc)[:300])
            raise
        mark(dst, h, provider=provider, **info)
        log_call("keyframes", provider, info["model"], shot=shot["id"], params=info["params"], cost_usd=0.0,
                 seed=shot["keyframe"]["seed"], latency_s=time.time() - t0, output=str(dst.relative_to(ROOT)))

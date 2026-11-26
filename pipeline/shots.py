"""Stage: moving shots. One clip per shot in outputs/shots/<id>.mp4, made from its keyframe.

Providers (per shot: motion.provider; --provider overrides all):
  wan       Wan 2.2 TI2V-5B image-to-video on a Kaggle GPU notebook (T4 x2). Only shots whose
            inputs changed are sent. The job uploads keyframes as a private dataset, pushes the
            kernel in kaggle/wan, waits, and downloads the clips.
  kenburns  Local FFmpeg pan/zoom over the keyframe. The fallback the brief allows when GPU
            quota runs out; always available.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import time
from pathlib import Path
from typing import Any

from pipeline.common import OUT, ROOT, ensure_dir, ffmpeg_bin, input_hash, is_fresh, kaggle_bin, log_call, mark, run

KAGGLE_DIR = ROOT / "kaggle" / "wan"
WAN_MODEL = "Wan-AI/Wan2.2-TI2V-5B-Diffusers"


def _hash(board: dict[str, Any], shot: dict[str, Any], provider: str) -> str:
    key = OUT / "keyframes" / f"{shot['id']}.png"
    manual = ROOT / "inputs" / "shots" / f"{shot['id']}.mp4"
    extra = [manual] if provider == "manual" and manual.exists() else []
    return input_hash(provider, shot["motion"], shot["duration_s"], board["output"], key, extra)


KB_ZOOM = 0.06  # total zoom over a shot: gentle enough to read as a memory, not a camera move


def kenburns(board: dict[str, Any], shot: dict[str, Any], dst: Path) -> None:
    """Pan/zoom rendered frame by frame with sub-pixel crop boxes (FAILURES F12).

    FFmpeg's zoompan snaps the crop window to whole pixels, so slow moves visibly shake.
    Here each frame is a float crop resampled with a bicubic filter, eased in and out, piped to x264.
    """
    from PIL import Image

    fps = board["output"]["fps"]
    w, h = board["output"]["landscape"]
    frames = int(round(shot["duration_s"] * fps))
    move = shot["motion"].get("kenburns", "zoom_in")
    src = Image.open(OUT / "keyframes" / f"{shot['id']}.png").convert("RGB")
    # Work on a 16:9 centre crop of the keyframe.
    sw, sh = src.size
    if sw / sh > w / h:
        cw = sh * w / h
        base = (int((sw - cw) / 2), 0, int((sw + cw) / 2), sh)
    else:
        ch = sw * h / w
        base = (0, int((sh - ch) / 2), sw, int((sh + ch) / 2))
    src = src.crop(base)
    sw, sh = src.size

    proc = subprocess.Popen(
        [ffmpeg_bin(), "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(fps), "-i", "-",
         "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", str(dst)],
        stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    assert proc.stdin is not None
    for i in range(frames):
        t = i / max(1, frames - 1)
        e = t * t * (3 - 2 * t)  # smoothstep easing: no jolt at the start or end
        zoom = {"zoom_in": 1 + KB_ZOOM * e, "zoom_out": 1 + KB_ZOOM * (1 - e)}.get(move, 1 + KB_ZOOM)
        vw, vh = sw / zoom, sh / zoom
        free_x = sw - vw
        cx = {"pan_left": free_x * (1 - e), "pan_right": free_x * e}.get(move, free_x / 2)
        cy = (sh - vh) / 2
        frame = src.transform((w, h), Image.Transform.EXTENT, (cx, cy, cx + vw, cy + vh), Image.Resampling.BICUBIC)
        proc.stdin.write(frame.tobytes())
    proc.stdin.close()
    if proc.wait() != 0:
        raise RuntimeError(f"ffmpeg failed encoding Ken Burns clip for {shot['id']}")


def _kaggle(cmd: list[str]) -> str:
    proc = subprocess.run([kaggle_bin(), *cmd], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if proc.returncode != 0:
        raise RuntimeError(f"kaggle {' '.join(cmd[:3])} failed: {proc.stderr[-800:] or proc.stdout[-800:]}")
    return proc.stdout


def _kaggle_user() -> str:
    """Read the username from the kaggle CLI config, so KAGGLE_USERNAME can stay empty."""
    for line in _kaggle(["config", "view"]).splitlines():
        if line.strip().startswith("- username:"):
            name = line.split(":", 1)[1].strip()
            if name and name != "None":
                return name
    raise SystemExit("Could not find your Kaggle username; set KAGGLE_USERNAME in .env")


def wan_on_kaggle(board: dict[str, Any], shots: list[dict[str, Any]]) -> dict[str, float]:
    """Run all pending Wan shots in one Kaggle job. Returns GPU minutes per shot (job time split evenly)."""
    user = os.environ.get("KAGGLE_USERNAME") or _kaggle_user()
    job = ensure_dir(OUT / "_kaggle")
    ds_dir, k_dir, res_dir = job / "dataset", job / "kernel", job / "result"
    for d in (ds_dir, k_dir, res_dir):
        shutil.rmtree(d, ignore_errors=True)
        d.mkdir(parents=True)

    jobs = []
    for s in shots:
        shutil.copy(OUT / "keyframes" / f"{s['id']}.png", ds_dir / f"{s['id']}.png")
        jobs.append({"id": s["id"], "prompt": f"{s['motion']['prompt']}. {board['style']}",
                     "seed": s["motion"].get("seed", 0), "seconds": s["duration_s"]})
    (ds_dir / "jobs.json").write_text(json.dumps({"model": WAN_MODEL, "jobs": jobs}, ensure_ascii=False, indent=2), encoding="utf-8")
    ds_slug = f"{user}/heritage-wan-inputs"
    (ds_dir / "dataset-metadata.json").write_text(json.dumps(
        {"title": "heritage-wan-inputs", "id": ds_slug, "licenses": [{"name": "CC0-1.0"}]}), encoding="utf-8")
    if not os.environ.get("KAGGLE_RESUME"):
        try:
            _kaggle(["datasets", "version", "-p", str(ds_dir), "-m", time.strftime("%Y%m%d-%H%M%S"), "-r", "skip"])
        except RuntimeError:
            _kaggle(["datasets", "create", "-p", str(ds_dir), "-r", "skip"])
        time.sleep(20)  # let the new dataset version become readable

    shutil.copy(KAGGLE_DIR / "wan_i2v.py", k_dir / "wan_i2v.py")
    k_slug = f"{user}/heritage-wan-shots"
    (k_dir / "kernel-metadata.json").write_text(json.dumps({
        "id": k_slug, "title": "heritage-wan-shots", "code_file": "wan_i2v.py", "language": "python",
        "kernel_type": "script", "is_private": "true", "enable_gpu": "true", "enable_internet": "true",
        "machine_shape": "NvidiaTeslaT4", "dataset_sources": [ds_slug],
        "competition_sources": [], "kernel_sources": [], "model_sources": [],
    }, indent=2), encoding="utf-8")
    t0 = time.time()
    if os.environ.get("KAGGLE_RESUME"):
        print(f"  KAGGLE_RESUME set: reattaching to the running {k_slug} instead of pushing again")
    else:
        _kaggle(["kernels", "push", "-p", str(k_dir), "--accelerator", "NvidiaTeslaT4"])
    timeout = float(os.environ.get("KAGGLE_TIMEOUT_MIN", "300")) * 60
    while True:
        time.sleep(60)
        try:
            status = _kaggle(["kernels", "status", k_slug]).lower()
        except RuntimeError as exc:  # a network blip on this machine must not abandon a running GPU job (F14)
            print(f"  kaggle status check failed, retrying: {str(exc)[:120]}")
            continue
        print(f"  kaggle: {status.strip()[-80:]} ({(time.time() - t0) / 60:.0f} min)")
        if "complete" in status:
            break
        if "error" in status or "cancel" in status:
            _kaggle(["kernels", "output", k_slug, "-p", str(res_dir)])
            raise RuntimeError(f"Kaggle job failed; log in {res_dir}")
        if time.time() - t0 > timeout:
            raise RuntimeError("Kaggle job timed out; rerun later, finished clips are cached")
    _kaggle(["kernels", "output", k_slug, "-p", str(res_dir)])
    minutes = (time.time() - t0) / 60
    return {s["id"]: round(minutes / len(shots), 2) for s in shots}


def generate(board: dict[str, Any], shots: list[dict[str, Any]], *, provider: str | None = None, force: bool = False) -> None:
    out = ensure_dir(OUT / "shots")
    pending: dict[str, list[dict[str, Any]]] = {"wan": [], "kenburns": [], "manual": []}
    for shot in shots:
        p = provider or shot["motion"]["provider"]
        dst = out / f"{shot['id']}.mp4"
        if not (OUT / "keyframes" / f"{shot['id']}.png").exists():
            raise SystemExit(f"no keyframe for {shot['id']}: run the keyframes stage first")
        if not force and is_fresh(dst, _hash(board, shot, p)):
            log_call("shots", p, "-", shot=shot["id"], cache_hit=True, output=str(dst.relative_to(ROOT)))
            continue
        pending[p].append(shot)

    for shot in pending["manual"]:  # clips made by hand in Gemini Omni (AI Studio) from this shot's keyframe
        src = ROOT / "inputs" / "shots" / f"{shot['id']}.mp4"
        if not src.exists():
            raise SystemExit(f"motion.provider is manual but {src.relative_to(ROOT)} is missing")
        dst = out / f"{shot['id']}.mp4"
        shutil.copy(src, dst)
        mark(dst, _hash(board, shot, "manual"), provider="manual", source=str(src.relative_to(ROOT)))
        log_call("shots", "manual", shot["motion"].get("model", "unknown") + " (AI Studio playground)", shot=shot["id"],
                 params={"source": str(src.relative_to(ROOT)), "prompt": shot["motion"]["prompt"][:120]},
                 cost_usd=0.0, output=str(dst.relative_to(ROOT)))

    for shot in pending["kenburns"]:
        dst = out / f"{shot['id']}.mp4"
        t0 = time.time()
        kenburns(board, shot, dst)
        mark(dst, _hash(board, shot, "kenburns"), provider="kenburns")
        log_call("shots", "kenburns", "pil-subpixel+x264", shot=shot["id"], params={"move": shot["motion"].get("kenburns")},
                 latency_s=time.time() - t0, cost_usd=0.0, output=str(dst.relative_to(ROOT)))

    if pending["wan"]:
        ids = [s["id"] for s in pending["wan"]]
        print(f"  sending {ids} to Kaggle (Wan 2.2)")
        t0 = time.time()
        try:
            gpu = wan_on_kaggle(board, pending["wan"])
        except Exception as exc:
            log_call("shots", "wan", WAN_MODEL, params={"shots": ids}, latency_s=time.time() - t0, status="error", error=str(exc)[:300])
            raise
        for shot in pending["wan"]:
            clip = OUT / "_kaggle" / "result" / f"{shot['id']}.mp4"
            dst = out / f"{shot['id']}.mp4"
            if not clip.exists():
                log_call("shots", "wan", WAN_MODEL, shot=shot["id"], status="error", error="clip missing from Kaggle output")
                continue
            shutil.copy(clip, dst)
            mark(dst, _hash(board, shot, "wan"), provider="wan", model=WAN_MODEL)
            log_call("shots", "wan", WAN_MODEL, shot=shot["id"], params={"prompt": shot["motion"]["prompt"][:120]},
                     seed=shot["motion"].get("seed"), gpu_minutes=gpu.get(shot["id"]), cost_usd=0.0,
                     latency_s=(time.time() - t0) / len(ids), output=str(dst.relative_to(ROOT)))

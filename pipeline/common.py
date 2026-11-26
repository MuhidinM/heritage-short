"""Shared plumbing for every stage: paths, env, storyboard validation, caching, logging, retries.

Caching rule: every generated file has a sidecar ``<file>.meta.json`` holding the hash of the inputs
that produced it. A stage skips a shot when that hash still matches, so changing one shot in
storyboard.json regenerates only that shot.
"""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import time
from collections.abc import Callable
from pathlib import Path
from typing import Any, TypeVar

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "outputs"
RUNS = ROOT / "runs.jsonl"
STORYBOARD = ROOT / "storyboard.json"
SCHEMA = ROOT / "schema" / "storyboard.schema.json"

T = TypeVar("T")


# ---------- environment ----------

def load_env() -> None:
    """Load .env into os.environ (without overriding variables already set)."""
    path = ROOT / ".env"
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


def need(name: str) -> str:
    value = os.environ.get(name, "")
    if not value:
        raise SystemExit(f"Missing {name}. Copy .env.example to .env and fill it in.")
    return value


# ---------- storyboard ----------

def load_storyboard() -> dict[str, Any]:
    """Read storyboard.json and validate it against the schema, plus checks a schema cannot express."""
    import jsonschema

    board = json.loads(STORYBOARD.read_text(encoding="utf-8"))
    schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
    jsonschema.validate(board, schema)

    ids = [s["id"] for s in board["shots"]]
    if len(ids) != len(set(ids)):
        raise SystemExit(f"Duplicate shot ids: {ids}")
    for name, rel in board["references"].items():
        if not (ROOT / rel).exists():
            raise SystemExit(f"Reference '{name}' points at a missing file: {rel}")
    for shot in board["shots"]:
        for ref in shot["keyframe"]["refs"]:
            if ref not in board["references"]:
                raise SystemExit(f"{shot['id']} uses unknown reference '{ref}'")
    total = sum(s["duration_s"] for s in board["shots"]) + board["end_card"]["duration_s"]
    lo, hi = board["output"]["target_seconds"]
    if not lo <= total <= hi:
        raise SystemExit(f"Planned length {total:.1f}s is outside {lo}-{hi}s")
    return board


def select_shots(board: dict[str, Any], only: list[str] | None) -> list[dict[str, Any]]:
    shots = board["shots"]
    if only:
        unknown = set(only) - {s["id"] for s in shots}
        if unknown:
            raise SystemExit(f"Unknown shot ids: {sorted(unknown)}")
        shots = [s for s in shots if s["id"] in only]
    return shots


# ---------- hashing and cache ----------

def file_hash(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()[:16]


def input_hash(*parts: Any) -> str:
    """Stable hash of JSON-able parts. Paths are hashed by content, so editing a reference image counts."""

    def norm(x: Any) -> Any:
        if isinstance(x, Path):
            return {"file": x.name, "sha": file_hash(x)}
        if isinstance(x, dict):
            return {k: norm(v) for k, v in sorted(x.items())}
        if isinstance(x, (list, tuple)):
            return [norm(v) for v in x]
        return x

    blob = json.dumps(norm(list(parts)), ensure_ascii=False, sort_keys=True)
    return hashlib.sha256(blob.encode("utf-8")).hexdigest()[:16]


def meta_path(out: Path) -> Path:
    return out.with_name(out.name + ".meta.json")


def is_fresh(out: Path, h: str) -> bool:
    m = meta_path(out)
    if not out.exists() or not m.exists():
        return False
    return json.loads(m.read_text(encoding="utf-8")).get("input_hash") == h


def mark(out: Path, h: str, **info: Any) -> None:
    meta_path(out).write_text(
        json.dumps({"input_hash": h, "created": time.strftime("%Y-%m-%dT%H:%M:%S"), **info}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


# ---------- logging ----------

def log_call(
    stage: str,
    provider: str,
    model: str,
    *,
    shot: str | None = None,
    params: dict[str, Any] | None = None,
    seed: int | None = None,
    latency_s: float | None = None,
    cost_usd: float | None = None,
    gpu_minutes: float | None = None,
    status: str = "ok",
    error: str | None = None,
    cache_hit: bool = False,
    output: str | None = None,
) -> None:
    """Append one line per model call (or cache hit) to runs.jsonl. Secrets never go in params."""
    row = {
        "ts": time.strftime("%Y-%m-%dT%H:%M:%S"),
        "stage": stage,
        "shot": shot,
        "provider": provider,
        "model": model,
        "params": params or {},
        "seed": seed,
        "latency_s": None if latency_s is None else round(latency_s, 3),
        "cost_usd": cost_usd,
        "gpu_minutes": gpu_minutes,
        "status": status,
        "error": error,
        "cache_hit": cache_hit,
        "output": output,
    }
    with RUNS.open("a", encoding="utf-8") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")


def retry(fn: Callable[[], T], *, tries: int = 3, base_delay: float = 4.0, what: str = "call") -> T:
    """Call ``fn`` with exponential backoff. Re-raises the last error."""
    last: Exception | None = None
    for attempt in range(1, tries + 1):
        try:
            return fn()
        except Exception as exc:  # noqa: BLE001 - every provider error is retryable once or twice
            last = exc
            if attempt < tries:
                wait = base_delay * 2 ** (attempt - 1)
                print(f"  {what} failed ({exc}); retry {attempt}/{tries - 1} in {wait:.0f}s")
                time.sleep(wait)
    assert last is not None
    raise last


# ---------- ffmpeg ----------

def ffmpeg_bin(name: str = "ffmpeg") -> str:
    path = shutil.which(name)
    if not path:
        raise SystemExit(f"{name} not found on PATH. Install FFmpeg (see README).")
    return path


def kaggle_bin() -> str:
    """The kaggle CLI: on PATH, or next to this Python (an unactivated .venv)."""
    import sys

    found = shutil.which("kaggle") or shutil.which("kaggle", path=str(Path(sys.executable).parent))
    if not found:
        raise SystemExit("kaggle CLI not found: pip install -r requirements.txt")
    return found


def run(cmd: list[str], cwd: Path | None = None) -> None:
    proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", cwd=cwd)
    if proc.returncode != 0:
        raise RuntimeError(f"command failed: {' '.join(cmd[:6])} ...\n{proc.stderr[-2000:]}")


def media_seconds(path: Path) -> float:
    proc = subprocess.run(
        [ffmpeg_bin("ffprobe"), "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
        capture_output=True, text=True,
    )
    return float(proc.stdout.strip())


def ensure_dir(p: Path) -> Path:
    p.mkdir(parents=True, exist_ok=True)
    return p

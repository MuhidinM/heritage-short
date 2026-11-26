"""Stage: music. Writes outputs/music/score.wav, long enough for the whole film.

Providers (storyboard music.provider):
  placeholder  A soft synthesised drone made with FFmpeg. For the radio cut only.
  file         A chosen candidate in inputs/music/ (music.file): the Lyria 3 Pro candidates,
               and the choice and its reason go in EXPERIMENTS.md.
  kaggle       ACE-Step 1.5 on a Kaggle GPU. Not wired (Kaggle GPU was blocked, FAILURES F13-F15).
"""

from __future__ import annotations

import time
from typing import Any

from pipeline.common import OUT, ROOT, ensure_dir, ffmpeg_bin, input_hash, is_fresh, log_call, mark, run


def film_seconds(board: dict[str, Any]) -> float:
    return sum(s["duration_s"] for s in board["shots"]) + board["end_card"]["duration_s"] + 10  # spare for narration overrun


def generate(board: dict[str, Any], *, force: bool = False) -> None:
    music = board["music"]
    out = ensure_dir(OUT / "music")
    dst = out / "score.wav"
    secs = film_seconds(board)
    src = ROOT / "inputs" / "music" / music["file"] if music["provider"] == "file" and music.get("file") else None
    h = input_hash(music, round(secs), src)
    if not force and is_fresh(dst, h):
        log_call("music", music["provider"], "-", cache_hit=True, output=str(dst.relative_to(ROOT)))
        return
    t0 = time.time()
    if music["provider"] == "placeholder":
        # A very soft C-major pad (C4, E4, G4), steady, no tremolo: only there to judge pacing in the
        # radio cut. The first version (low A-minor drone with tremolo) sounded ominous and "static" (F08).
        expr = ("0.035*sin(2*PI*261.63*t)+0.025*sin(2*PI*329.63*t)+0.02*sin(2*PI*392.0*t)")
        run([ffmpeg_bin(), "-y", "-f", "lavfi", "-i", f"aevalsrc='{expr}':s=44100:d={secs}",
             "-af", f"afade=t=in:d=3,afade=t=out:st={secs - 4}:d=4,lowpass=f=900",
             "-ac", "2", str(dst)])
        model = "ffmpeg-aevalsrc"
    elif music["provider"] == "file":
        if src is None or not src.exists():
            raise SystemExit("music.provider is 'file' but music.file is missing from inputs/music/")
        run([ffmpeg_bin(), "-y", "-stream_loop", "-1", "-i", str(src), "-t", str(secs), "-ac", "2", "-ar", "44100",
             "-af", f"afade=t=out:st={secs - 4}:d=4", str(dst)])
        model = f"file:{music['file']}"
    else:
        raise SystemExit("music.provider 'kaggle' is not wired yet; generate candidates and use provider 'file'")
    mark(dst, h, provider=music["provider"], model=model)
    log_call("music", music["provider"], model, params={"seconds": secs, "prompt": music["prompt"][:120]},
             latency_s=time.time() - t0, cost_usd=0.0, output=str(dst.relative_to(ROOT)))

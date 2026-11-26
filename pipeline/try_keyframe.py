"""Render one candidate keyframe outside the storyboard, for exploring prompts before committing one.

    python -m pipeline.try_keyframe --out outputs/keyframes/candidates/s04_a.png \
        --refs room_open boy guests --seed 7 --prompt "In the first image ..."

--refs takes reference names from storyboard.json or file paths; the first is the base image.
Every call is logged to runs.jsonl (stage "keyframe-candidate"). The accepted prompt, refs and
seed are then written into storyboard.json, and the accepted image is promoted with --promote.
"""

from __future__ import annotations

import argparse
import shutil
import time
from pathlib import Path

from pipeline.common import OUT, ROOT, ensure_dir, input_hash, load_env, load_storyboard, log_call, mark
from pipeline.keyframes import DEFAULT_MODEL, full_prompt, render


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path)
    ap.add_argument("--refs", nargs="*", default=[])
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--prompt", help="full prompt (the storyboard style line is appended)")
    ap.add_argument("--promote", nargs=2, metavar=("CANDIDATE", "SHOT"),
                    help="copy an accepted candidate to outputs/keyframes/<SHOT>.png and mark it as matching the storyboard")
    args = ap.parse_args()
    load_env()
    board = load_storyboard()

    if args.promote:
        src, sid = Path(args.promote[0]), args.promote[1]
        shot = next(s for s in board["shots"] if s["id"] == sid)
        dst = OUT / "keyframes" / f"{sid}.png"
        shutil.copy(src, dst)
        import os
        refs = [ROOT / board["references"][r] for r in shot["keyframe"]["refs"]]
        h = input_hash("cloudflare", os.environ.get("CF_IMAGE_MODEL", DEFAULT_MODEL), full_prompt(board, shot),
                       shot["keyframe"]["seed"], refs, [])
        mark(dst, h, provider="cloudflare", promoted_from=str(src))
        print(f"promoted {src} -> {dst}")
        return

    refs = [Path(r) if ("/" in r or "\\" in r) else ROOT / board["references"][r] for r in args.refs]
    prompt = f"{args.prompt}. {board['style']}"
    ensure_dir(args.out.parent)
    t0 = time.time()
    model = render(prompt, refs, args.seed, tuple(board["output"]["landscape"]), args.out)
    log_call("keyframe-candidate", "cloudflare", model, shot=args.out.stem, seed=args.seed,
             params={"refs": args.refs, "prompt": args.prompt[:300]}, latency_s=time.time() - t0, output=str(args.out))
    print(f"wrote {args.out} in {time.time() - t0:.1f}s")


if __name__ == "__main__":
    main()

"""One entry point for the whole pipeline.

    python -m pipeline film                  # everything, from storyboard.json (cached)
    python -m pipeline radio                 # narration + music on black: the first user test
    python -m pipeline keyframes --only s03  # one stage, one shot
    python -m pipeline narration --provider gemini --out outputs/compare/gemini   # provider comparison
    python -m pipeline validate | smoke
"""

from __future__ import annotations

import argparse
import time
from pathlib import Path

from pipeline import assemble, keyframes, music, narration, shots, smoke
from pipeline.common import ROOT, load_env, load_storyboard, select_shots

STAGES = ["validate", "narration", "keyframes", "shots", "music", "assemble", "radio", "film", "smoke"]


def main() -> None:
    ap = argparse.ArgumentParser(prog="python -m pipeline")
    ap.add_argument("stage", choices=STAGES)
    ap.add_argument("--only", nargs="+", help="shot ids, e.g. s03 s07")
    ap.add_argument("--provider", help="override the provider for this stage")
    ap.add_argument("--force", action="store_true", help="ignore the cache")
    ap.add_argument("--out", type=Path, help="narration only: write to another folder (for comparisons)")
    args = ap.parse_args()

    load_env()
    if args.stage == "smoke":
        smoke.run_all()
        return
    board = load_storyboard()
    chosen = select_shots(board, args.only)
    total = sum(s["duration_s"] for s in board["shots"]) + board["end_card"]["duration_s"]
    print(f"storyboard ok: '{board['title']}', {len(board['shots'])} shots, ~{total:.0f}s planned")
    t0 = time.time()

    if args.stage in ("narration", "radio", "film"):
        out = (ROOT / args.out) if args.out else None
        narration.generate(board, chosen, provider=args.provider if args.stage == "narration" else None, force=args.force, out_dir=out)
    if args.stage in ("music", "radio", "film"):
        music.generate(board, force=args.force)
    if args.stage == "radio":
        assemble.build(board, radio=True)
    if args.stage in ("keyframes", "film"):
        keyframes.generate(board, chosen, provider=args.provider if args.stage == "keyframes" else None, force=args.force)
    if args.stage in ("shots", "film"):
        shots.generate(board, chosen, provider=args.provider if args.stage == "shots" else None, force=args.force)
    if args.stage in ("assemble", "film"):
        assemble.build(board)
    print(f"done in {time.time() - t0:.1f}s; every model call is in runs.jsonl")


if __name__ == "__main__":
    main()

"""Stage: assembly. Cuts shots to the narration, ducks the score, burns English subtitles,
normalises loudness, adds the AI end card, and exports 16:9 and 9:16. All from the storyboard.

Outputs in outputs/film/:
  film_16x9.mp4, film_9x16.mp4   the film
  radio_cut.mp4, radio_cut.mp3   narration + music on black (first user test)
  subtitles.srt, timeline.json   the timing every shot ended up with
"""

from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw, ImageFont

from pipeline.common import OUT, ROOT, ensure_dir, ffmpeg_bin, log_call, media_seconds, run

LEAD_IN = 0.4   # seconds of picture before the narration of a shot starts
TAIL = 0.6      # seconds of picture after it ends
LOUDNESS = "loudnorm=I=-14:TP=-1.5:LRA=11"  # common target for social video


def timeline(board: dict[str, Any]) -> list[dict[str, Any]]:
    """Each shot lasts its planned duration, stretched if its narration is longer."""
    rows, t = [], 0.0
    for s in board["shots"]:
        narr = OUT / "narration" / f"{s['id']}.wav"
        n = media_seconds(narr) if narr.exists() else 0.0
        d = max(s["duration_s"], LEAD_IN + n + board["voice"].get("gap_s", TAIL))  # gap = narrator's breath
        rows.append({"id": s["id"], "start": round(t, 3), "duration": round(d, 3), "narration_s": round(n, 3),
                     "subtitle": s["narration"]["subtitle"], "narration": str(narr) if n else None})
        t += d
    return rows


def _srt_time(x: float) -> str:
    ms = int(round(x * 1000))
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def write_srt(rows: list[dict[str, Any]], path: Path) -> None:
    blocks = []
    for i, r in enumerate([r for r in rows if r["subtitle"]], 1):
        start = r["start"] + LEAD_IN
        end = start + max(r["narration_s"], 2.0)
        blocks.append(f"{i}\n{_srt_time(start)} --> {_srt_time(end)}\n{r['subtitle']}\n")
    path.write_text("\n".join(blocks), encoding="utf-8")


def _font(size: int, ethiopic: bool = False) -> ImageFont.ImageFont:
    # Georgia has no Ge'ez glyphs; Nyala/Ebrima (Windows) and Noto Sans Ethiopic (Linux/macOS) do.
    names = ("nyala.ttf", "ebrima.ttf", "NotoSansEthiopic-Regular.ttf", "C:/Windows/Fonts/nyala.ttf") if ethiopic \
        else ("georgia.ttf", "Georgia.ttf", "DejaVuSerif.ttf", "C:/Windows/Fonts/georgia.ttf")
    for name in names:
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default()


def end_card(board: dict[str, Any], w: int, h: int, path: Path) -> None:
    img = Image.new("RGB", (w, h), (24, 18, 14))
    draw = ImageDraw.Draw(img)
    lines = board["end_card"]["lines"]
    sizes = [int(h * 0.075)] + [int(h * 0.04)] * (len(lines) - 1)
    total = sum(sizes) * 1.6
    y = (h - total) / 2
    for text, size in zip(lines, sizes):
        font = _font(size, ethiopic=any("ሀ" <= ch <= "᎟" for ch in text))
        tw = draw.textlength(text, font=font)
        draw.text(((w - tw) / 2, y), text, font=font, fill=(236, 222, 200))
        y += size * 1.6
    img.save(path)


def _segment(board: dict[str, Any], row: dict[str, Any], dst: Path, radio: bool) -> None:
    fps = board["output"]["fps"]
    w, h = board["output"]["landscape"]
    d = row["duration"]
    fade = f"fade=t=in:d=0.3,fade=t=out:st={d - 0.3:.3f}:d=0.3"
    if radio:
        run([ffmpeg_bin(), "-y", "-f", "lavfi", "-i", f"color=c=black:s={w}x{h}:r={fps}:d={d}",
             "-c:v", "libx264", "-pix_fmt", "yuv420p", str(dst)])
        return
    clip = OUT / "shots" / f"{row['id']}.mp4"
    if not clip.exists():
        raise SystemExit(f"missing {clip.relative_to(ROOT)}: run the shots stage first")
    length = media_seconds(clip)
    slow = min(max(d / length, 1.0), 1.6)  # stretch a short clip a little, then hold its last frame
    vf = (f"setpts={slow:.4f}*PTS,fps={fps},scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},"
          f"tpad=stop_mode=clone:stop_duration={d},trim=duration={d},setpts=PTS-STARTPTS,{fade},format=yuv420p")
    run([ffmpeg_bin(), "-y", "-i", str(clip), "-vf", vf, "-an", "-c:v", "libx264", "-crf", "18", str(dst)])


def _picture(board: dict[str, Any], rows: list[dict[str, Any]], work: Path, radio: bool) -> Path:
    fps = board["output"]["fps"]
    w, h = board["output"]["landscape"]
    parts = []
    for r in rows:
        seg = work / f"seg_{r['id']}.mp4"
        _segment(board, r, seg, radio)
        parts.append(seg)
    if not radio:
        card_png = work / "end_card.png"
        end_card(board, w, h, card_png)
        card = work / "seg_end.mp4"
        d = board["end_card"]["duration_s"]
        run([ffmpeg_bin(), "-y", "-loop", "1", "-i", str(card_png), "-vf", f"fps={fps},fade=t=in:d=0.6,format=yuv420p",
             "-t", str(d), "-c:v", "libx264", str(card)])
        parts.append(card)
    listing = work / "concat.txt"
    listing.write_text("".join(f"file '{p.name}'\n" for p in parts), encoding="utf-8")
    master = work / ("picture_radio.mp4" if radio else "picture.mp4")
    run([ffmpeg_bin(), "-y", "-f", "concat", "-safe", "0", "-i", listing.name, "-c", "copy", master.name], cwd=work)
    return master


def _audio(board: dict[str, Any], rows: list[dict[str, Any]], total: float, dst: Path) -> None:
    """Narration placed at each shot's start, score ducked under it by duck_db, then loudness-normalised."""
    inputs, chains, labels = [], [], []
    for r in rows:
        if r["narration"]:
            idx = len(inputs) // 2  # inputs holds ["-i", path] pairs
            inputs += ["-i", r["narration"]]
            ms = int((r["start"] + LEAD_IN) * 1000)
            chains.append(f"[{idx}:a]aformat=sample_rates=44100:channel_layouts=stereo,adelay={ms}|{ms}[n{idx}]")
            labels.append(f"[n{idx}]")
    score = OUT / "music" / "score.wav"
    m = len(inputs) // 2
    inputs += ["-i", str(score)]
    duck = board["music"]["duck_db"]
    ratio = max(2, min(20, duck))  # rough mapping from dB of ducking to compressor ratio
    graph = ";".join(chains + [
        f"{''.join(labels)}amix=inputs={len(labels)}:normalize=0:duration=longest,apad,atrim=0:{total}[voice]",
        "[voice]asplit=2[v1][v2]",
        f"[{m}:a]aformat=sample_rates=44100:channel_layouts=stereo,atrim=0:{total},volume=0.55[music]",
        f"[music][v1]sidechaincompress=threshold=0.02:ratio={ratio}:attack=20:release=400[ducked]",
        f"[ducked][v2]amix=inputs=2:normalize=0,afade=t=out:st={total - 2}:d=2,{LOUDNESS}[out]",
    ])
    run([ffmpeg_bin(), "-y", *inputs, "-filter_complex", graph, "-map", "[out]", "-ar", "44100", "-c:a", "pcm_s16le", str(dst)])


def _finish(master: Path, audio: Path, srt: Path, dst: Path, size: tuple[int, int], portrait: bool) -> None:
    w, h = size
    style = "FontName=Georgia,FontSize={fs},PrimaryColour=&H00F0F0F0,OutlineColour=&H80000000,BorderStyle=1,Outline=2,Shadow=0,MarginV={mv}"
    if portrait:
        # Keep the whole 16:9 picture, centred over a blurred, zoomed copy of itself.
        vf = (f"split=2[bg][fg];[bg]scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},boxblur=20:2[bgb];"
              f"[fg]scale={w}:-2[fgs];[bgb][fgs]overlay=(W-w)/2:(H-h)/2,"
              # libass scales to a 288-line canvas: fs 9 / margin 48 puts the text in the blurred band below the picture
              f"subtitles={srt.name}:force_style='{style.format(fs=9, mv=48)}'")
    else:
        vf = f"subtitles={srt.name}:force_style='{style.format(fs=18, mv=30)}'"
    run([ffmpeg_bin(), "-y", "-i", master.name, "-i", audio.name, "-filter_complex", f"[0:v]{vf}[v]", "-map", "[v]", "-map", "1:a",
         "-c:v", "libx264", "-crf", "20", "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
         "-movflags", "+faststart", "-shortest", str(dst.resolve())], cwd=master.parent)


def build(board: dict[str, Any], *, radio: bool = False) -> None:
    t0 = time.time()
    film = ensure_dir(OUT / "film")
    work = ensure_dir(OUT / "_work")
    rows = timeline(board)
    total = sum(r["duration"] for r in rows) + (0 if radio else board["end_card"]["duration_s"])
    film_total = sum(r["duration"] for r in rows) + board["end_card"]["duration_s"]
    lo, hi = board["output"]["target_seconds"]
    if not lo <= film_total <= hi:
        print(f"  WARNING: with the real narration the film is {film_total:.1f}s, outside {lo}-{hi}s")
    srt = work / "subtitles.srt"
    write_srt(rows, srt)
    (film / "subtitles.srt").write_text(srt.read_text(encoding="utf-8"), encoding="utf-8")
    (film / "timeline.json").write_text(json.dumps({"total_s": round(total, 2), "shots": rows}, ensure_ascii=False, indent=2), encoding="utf-8")

    master = _picture(board, rows, work, radio)
    audio = work / "mix.wav"
    _audio(board, rows, total, audio)
    if radio:
        _finish(master, audio, srt, film / "radio_cut.mp4", tuple(board["output"]["landscape"]), portrait=False)
        run([ffmpeg_bin(), "-y", "-i", str(audio), "-b:a", "192k", str(film / "radio_cut.mp3")])
        outputs = ["radio_cut.mp4", "radio_cut.mp3"]
    else:
        _finish(master, audio, srt, film / "film_16x9.mp4", tuple(board["output"]["landscape"]), portrait=False)
        _finish(master, audio, srt, film / "film_9x16.mp4", tuple(board["output"]["portrait"]), portrait=True)
        outputs = ["film_16x9.mp4", "film_9x16.mp4"]
    log_call("assemble", "ffmpeg", "ffmpeg", params={"radio": radio, "total_s": round(total, 2), "duck_db": board["music"]["duck_db"]},
             latency_s=time.time() - t0, cost_usd=0.0, output=", ".join(f"outputs/film/{o}" for o in outputs))
    print(f"  film length {total:.1f}s -> outputs/film/{', '.join(outputs)}")

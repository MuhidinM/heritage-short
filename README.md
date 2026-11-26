# The Open Door

An 80-second illustrated short about how guests came to our house when I was young, how we
treated them, and the Ethiopian hospitality I grew up with. Amharic narration, English
subtitles, an original score, and a "Made with AI" end card. One file, `storyboard.json`,
drives every stage of the pipeline that makes it.

**Watch (final, 79 s):** `outputs/film/film_9x16.mp4` (vertical) · `outputs/film/film_16x9.mp4` (horizontal). The public post https://youtube.com/shorts/kQg8PvU8x6M is the 85 s cut viewers commented on (user test 2); the final version speeds up the narration because of those comments. · `outputs/film/film_16x9.mp4` (horizontal)

## Run it

```bash
python -m venv .venv
.venv/Scripts/activate                 # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env                   # add your keys (see below)
python -m pipeline film                # the whole film (same as: make film); no keys needed for a cached rebuild
python -m pipeline smoke               # optional: one call to each provider (needs keys)
```

Also needed: **FFmpeg** on PATH (Windows `winget install Gyan.FFmpeg`, macOS `brew install ffmpeg`).

From a clean clone, `python -m pipeline film` rebuilds the film from the storyboard. Generated
files are committed with their `.meta.json` input hashes, so a clean clone reuses them (cache
hits), and only what you change is regenerated. Checked on 26 Nov 2026: a fresh checkout with
no `.env` ran `python -m pipeline film` in 85 s. Narration, keyframes, shots and music were
cache hits (31), and only the assembly ran.

## What each stage does

| Stage | Command | What makes it | Output |
|---|---|---|---|
| validate | `python -m pipeline validate` | JSON Schema plus cross-checks (missing refs, length 60–90 s) | errors before any model call |
| narration | `python -m pipeline narration` | **Addis AI** voice Muaz, Amharic sent in Ge'ez script | `outputs/narration/<shot>.wav` |
| keyframes | `python -m pipeline keyframes` | `manual`: **Nano Banana Pro** images, every interior an edit of one master plate (`refs/plate.jpg`); `use_ref`: a reference used as-is; `cloudflare`: FLUX.2 klein with refs | `outputs/keyframes/<shot>.png` |
| shots | `python -m pipeline shots` | `manual`: **Gemini Omni 1.2/1.1 Flash** image-to-video (all 10 shots); `kenburns`: sub-pixel pan/zoom (fallback); `wan`: Wan 2.2 on Kaggle | `outputs/shots/<shot>.mp4` |
| music | `python -m pipeline music` | `file`: chosen **Lyria 3 Pro** candidate in `inputs/music/`; `placeholder` for the radio cut | `outputs/music/score.wav` |
| assemble | `python -m pipeline assemble` | FFmpeg: cut to narration, duck the score, burn subtitles, loudness −14 LUFS, end card, 16:9 + 9:16 | `outputs/film/` |
| radio cut | `python -m pipeline radio` | narration + music on black (the first user test) | `outputs/film/radio_cut.mp4` |

`manual` means the generation happened in a browser playground (AI Studio on a Google AI Pro
plan, because those models have no free API tier). The exact prompts are in
`inputs/keyframes/NANO_PROMPTS.md` and `storyboard.json`; the files sit in `inputs/`, and the
pipeline hashes, logs and caches them like any API call.

### Change one shot, regenerate only that shot
```bash
# e.g. edit shots[8].narration.text (s09) in storyboard.json, then:
python -m pipeline film
# runs.jsonl: one new narration call for s09 and cache hits for everything else;
# the assembly always reruns (it re-cuts the film from the cached pieces)
```

## Keys (`.env`)
| Key | Where |
|---|---|
| `ADDIS_API_KEY` | addisassistant.com → API keys ($3.17 free credit) |
| `CLOUDFLARE_ACCOUNT_ID`, `CLOUDFLARE_API_TOKEN` | Cloudflare dashboard; token from the "Workers AI" template |
| `KAGGLE_USERNAME` (optional), `KAGGLE_API_TOKEN` | kaggle.com/settings → API; phone-verified for GPU + internet |
| `GEMINI_API_KEY` | optional (TTS comparison; image/video models need billing) |

## What it costs
$0 cash. About $2 at known list prices plus Omni video at an unconfirmed rate.
Measured time per stage: [COSTS.md](COSTS.md).

## Repository map
| Path | What |
|---|---|
| `storyboard.json` | the contract: shots, durations, prompts, references, narration, music |
| `schema/storyboard.schema.json` | validated before every run |
| `pipeline/` | one module per stage + `common.py` (cache, logging, retries) + `try_keyframe.py` (prompt exploration) |
| `kaggle/wan/` | the Kaggle GPU script for Wan 2.2 |
| `refs/` | character, room, prop and shoe sheets, the master plates, `BIBLE.md` (continuity rules), `PROMPTS.md` |
| `inputs/` | hand-generated keyframes, clips and score candidates, with their prompts |
| `runs.jsonl` | one line per model call or cache hit |
| `outputs/` | every generated file, kept for inspection |
| [DESIGN.md](DESIGN.md) | audience, intent, user tests and what changed |
| [ARCHITECTURE.md](ARCHITECTURE.md) | stages, contracts, caching, failure handling |
| [EXPERIMENTS.md](EXPERIMENTS.md) · [FAILURES.md](FAILURES.md) · [COSTS.md](COSTS.md) · [ETHICS.md](ETHICS.md) | how it was made |

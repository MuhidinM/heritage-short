# Architecture

## One contract, five stages

```
                      storyboard.json  (validated against schema/ before every run)
                             │
   ┌───────────────┬─────────┼──────────────┬───────────────┐
   ▼               ▼         ▼              ▼               ▼
narration       keyframes     shots          music          assemble
Addis AI        manual:       manual: Omni   file: Lyria    FFmpeg: cut to narration,
voice Muaz      Nano Banana   1.2/1.1 Flash  candidate /    duck score, subtitles,
(Gemini, MMS    Pro edits of  kenburns:      placeholder    loudness, end card,
 optional)      refs/plate    sub-pixel      (radio cut)    16:9 + 9:16
                use_ref /     wan: Kaggle
                cloudflare    (blocked)
   │               │         │              │               │
   ▼               ▼         ▼              ▼               ▼
outputs/        outputs/    outputs/       outputs/        outputs/film/
narration/      keyframes/  shots/         music/
<id>.wav        <id>.png    <id>.mp4       score.wav
```

- `storyboard.json` is the only thing a person edits. Each stage reads it and writes only its own folder.
- `shots` needs `keyframes`; `assemble` needs everything. `radio` runs narration + music + a black-screen assembly.
- Entry point: `python -m pipeline <stage> [--only s03] [--provider X] [--force]`; `film` runs all stages.

## Providers: API and manual
Each stage has a `provider` per shot in `storyboard.json`. API providers (Addis AI, Cloudflare,
Kaggle) are called from code. `manual` providers exist because the frontier image, video and
music models (Nano Banana Pro, Gemini Omni, Lyria) have no free API tier (FAILURES F11): they
were run in the AI Studio playground on a Google AI Pro plan, with the prompts recorded in the
repo. The pipeline treats a manual file exactly like an API result: it hashes the file into the
shot's cache key, logs it to `runs.jsonl`, and regenerates downstream stages when it changes.
`pipeline/keyframes.py: render_gemini()` already calls the same models by API, for when billing
is attached.

## Continuity: one master plate
Interior keyframes are not generated from scratch. `refs/plate.jpg` (the room, door open) and
`refs/plate_seated.jpg` (five people in fixed seats) are edited per shot, so the room, the majlis,
the seating and the clothes cannot drift. Rules are in `refs/BIBLE.md`, and the drift that led
to this is in EXPERIMENTS E04/E04c.

## Contracts
| Stage | Reads from the storyboard | Writes |
|---|---|---|
| narration | `shots[].narration.text` (Ge'ez script), `voice` | `outputs/narration/<id>.wav` (44.1 kHz mono) |
| keyframes | `style`, `references`, `shots[].keyframe` | `outputs/keyframes/<id>.png` (1280×720) + `PROMPTS.md` |
| shots | `shots[].motion`, `duration_s`, keyframe image | `outputs/shots/<id>.mp4` |
| music | `music` | `outputs/music/score.wav` |
| assemble | everything above, `end_card`, `output` | `outputs/film/film_16x9.mp4`, `film_9x16.mp4`, `subtitles.srt`, `timeline.json` |

Timing rule: a shot lasts `duration_s`, or longer if its narration needs it
(0.4 s lead-in + narration + 0.6 s tail). Subtitles take their timing from the real narration length.

## Caching: only what changed is regenerated
Every output file has a sidecar `<file>.meta.json` with a hash of exactly the inputs that made it:
- narration: text, provider, voice settings
- keyframe: provider, model, full prompt, seed, and the **content** of each reference image
- shot: provider, motion block, duration, and the **content** of its keyframe
- music: the music block and film length

If the hash matches, the stage logs a cache hit and skips. So editing one shot's keyframe prompt
regenerates that keyframe, then that shot's clip (its keyframe changed), and nothing else.
Wan shots that changed are batched into one Kaggle job.

## Failure handling
- **Retries:** every HTTP call goes through `retry()` (3 tries, exponential backoff 4 s, 8 s).
- **Errors are logged** to `runs.jsonl` with `status: "error"`, then the stage stops; finished shots stay cached, so a rerun resumes.
- **GPU quota or Kaggle failure:** set a shot's `motion.provider` to `kenburns` and rerun; the shot is made locally from its keyframe with FFmpeg.
- **Expiring URLs:** Addis AI returns a signed URL that expires, so audio is downloaded immediately.
- **Validation first:** schema errors, unknown reference names, missing ref files and a planned length outside 60–90 s stop the run before any model is called.

## Logging
Note: the `*-candidate` rows (generations done in the AI Studio playground) and two Wan rows were logged by hand afterwards; their times were observed, not measured. Earlier rows label sub-pixel Ken Burns renders as `ffmpeg-zoompan`, manual keyframes as "Gemini app", and every manual shot as Omni 1.2 (s02, s05 and s10 were Omni 1.1); all three labels were wrong and are fixed in the code (`motion.model` per shot). Assembly is never cached: it reruns on every `film` (about 93 s) and re-cuts every shot from the cached clips.

`runs.jsonl` gets one line per model call or cache hit: stage, shot, provider, model, params, seed,
latency, cost, GPU minutes, status, error, output path. Keys never go in it.

## Secrets
Keys live in `.env` (git-ignored); `.env.example` lists what is needed.

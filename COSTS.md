# Costs and time

All figures are measured from `runs.jsonl` (one row per model call or cache hit) unless marked *estimate* or *observed*. Rows for generations done in the AI Studio playground (`*-candidate` stages) were logged by hand afterwards, and their times were observed in the UI, not measured by code.
Cash spent: **$0**. Everything ran on free credit, free tiers, or the Google AI Pro plan I already pay for.

| Stage | Provider / model | Generations | Measured time | GPU min | Actual cost | List-price equivalent |
|---|---|---|---|---|---|---|
| Narration | Addis AI Voices 2, voice `am-muaz` | 62 (10 lines × voice/speed/text iterations, 4 voice comparisons, the F16 retakes; 33 cache hits) | 7.6 s avg per line, 474 s total | — | free signup credit | 5 ETB/min. About 6.7 min generated (*estimate*: 62 × ~6.5 s) ≈ 34 ETB ≈ $0.21 |
| Keyframes, first pass | FLUX.2 klein 9B, Cloudflare Workers AI | 18 (all rejected later, F10) | 9.4 s avg, 169 s total | — | $0 (free 10,000 neurons/day, used up) | Workers AI paid tier; not needed |
| Keyframes, final | Nano Banana Pro (`gemini-3-pro-image`), AI Studio playground | 13 candidates → 9 accepted | about 30–40 s each (observed in the UI, not timed by code) | — | $0 (Google AI Pro) | model card: $0.134 per output image → 13 × $0.134 ≈ $1.74 |
| Moving shots, generated | Gemini Omni 1.2 Flash + 1.1 Flash, AI Studio playground | 10 in the film (1.2: s01, s03, s04, s06, s07, s08, s09; 1.1: s02, s05, s10 (s10 trimmed to 3.0 s for drift)) + 1 replaced (s07 v1: the cup vanished) + 1 aborted s08 attempt + 1 refused (second account) + 2 rate-limited | about 60 s each (observed in the UI, not timed by code) | — | $0 (Google AI Pro quota, used up after 5) | model card lists video output at $12.00 per unit I could not confirm (per minute?) → unknown, likely a few dollars |
| Moving shots, calm | Ken Burns, local | 27 renders: 10 with FFmpeg zoompan (~3 s each, replaced for shaking) + 17 with the sub-pixel renderer (13.9 s avg; 17 s/shot in the 10-shot rebuild) | 270 s total | — | $0 | $0 |
| Moving shots, open model | Wan 2.2 TI2V-5B on Kaggle T4 ×2 | 4 attempts, 0 clips: no internet ×2, local poll timeout ×1, queued 76+ min ×1 | 1,515 s logged for the first 3, + 76 min queued (hand-logged) | 14 (first run, pip retries without internet) | $0 | — (blocked, see FAILURES F13/F14) |
| Score | Lyria 3 Pro Preview, AI Studio playground | 3 candidates (88–91 s each) | about 60 s each (observed) | — | $0 (Google AI Pro) | API list $0.08 per song (model card) → $0.24 |
| Assembly | FFmpeg, local | 16 builds: 10 full films (92.7 s avg, both aspect ratios) + 6 radio cuts (12.7 s avg) | — | — | $0 | $0 |

**Total list-price equivalent:** about **$2 known** (narration $0.21, images ~$1.70, score $0.24) plus Omni video at an unconfirmed rate, likely a few dollars.

## Where the time went
- The slowest stage was **waiting on Wan 2.2**: 25 minutes across 3 failed attempts, plus 76+ minutes queued for a GPU on the 4th, with no clip produced.
- Per accepted image or clip, the frontier models in AI Studio took 30–60 s (observed). A full assembly of both formats averages 93 s.
- The cache matters: 33 narration cache hits, so changing one line regenerated only that line (`runs.jsonl`, `cache_hit: true`).

## Free tiers as found
| Service | What I found | Date |
|---|---|---|
| Addis AI | $3.17 signup credit, no card; 5 ETB per generated minute; `voice_settings.speed` works, `stability` is ignored | 26 Nov 2026 |
| Cloudflare Workers AI | 10,000 neurons/day; used up after about 18 FLUX.2 klein images at 1280×720 | 26 Nov 2026 |
| Gemini API (free key) | Text and TTS allowed; image models `limit: 0` (paid only) | 26 Nov 2026 |
| AI Studio playground on Google AI Pro | Nano Banana Pro, Omni 1.2/1.1 Flash and Lyria available; quotas are per model: Omni 1.2 ran out after 4 clips (+1 aborted), Omni 1.1 after 4; a second account returned `Permission denied` | 26 Nov 2026 |
| Kaggle | GPU T4 ×2 needs a phone-verified account for internet; GPU queue of more than 60 min on the deadline day | 26 Nov 2026 |

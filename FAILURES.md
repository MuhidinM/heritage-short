# Failures

What broke, what I tried, what fixed it.

## F01. First reference set did not match itself
- **What broke:** characters came out hand-drawn, the room/props/shoes photoreal (see EXPERIMENTS E01). The roasting pan was a Western skillet; milky coffee was in a glass, not a sini.
- **Tried:** re-prompting with more detail.
- **Fixed:** attached `woman.jpg` as a style reference to every prompt, and restyled the room by attaching the old room image plus the style image, so the layout stayed.

## F02. Nano Banana makes one image per prompt
- **What broke:** the room prompt asked for "a wide shot, then a second image from the opposite corner"; the app returned both views stitched into one image.
- **Fixed:** split the image in code into two files and wrote one prompt per view.
- **Cause:** the Gemini app returns one image per request; a prompt asking for two views gets one image containing both.

## F03. Windows machine without FFmpeg and make
- **What broke:** `ffmpeg`, `ffprobe` and `make` were not installed; the pipeline depends on FFmpeg.
- **Fixed:** `winget install Gyan.FFmpeg` (FFmpeg 9.1 full build, which includes libass for burned subtitles); the commands find it on PATH or in the WinGet links folder. `python -m pipeline film` is the documented command, so make is optional.

## F04. Provider docs with gaps
- **What broke:** Cloudflare's page for FLUX.2 klein documents only a multipart body, not its field names; Gemini TTS moved to the Interactions API; Addis AI does not document a per-request character limit.
- **Tried / fixed:** the smoke test (`python -m pipeline smoke`) settled each one. Addis returned its 19 Amharic voices and `data.audio_url` as assumed. Cloudflare FLUX.2 klein accepted `prompt`, `width`, `height`, `seed`, `steps` and `input_image_0..3` as multipart fields on the first try. Gemini TTS was never used for the film (the voice was rejected by ear). The Addis per-request character limit is still unknown; no line hit one (every line is under 100 characters).

## F05. Kaggle CLI crashed on first run
- **What broke:** `kaggle --version` failed with `ModuleNotFoundError: No module named 'six'` after `pip install kaggle` (CLI 2.2.5, Python 3.13).
- **Fixed:** added `six` to requirements.txt.

## F06. First radio-cut mix failed: wrong FFmpeg input index
- **What broke:** `Invalid file index 12 in filtergraph`. The mix counted `["-i", path]` argument pairs as inputs, so every index was doubled.
- **Fixed:** index = pairs // 2. The radio cut then built in 11 s: 73.8 s long, -15.5 LUFS integrated (target -14; single-pass loudnorm on short audio lands a little low).

## F07. Narration lines end abruptly or rushed (superseded by F08)
- **What broke:** in the radio cut, the end of most sentences sounded cut off or hurried.
- **Checked:** the pipeline does not trim narration (each clip is placed whole; the only fade is at the film's end). The clip length matches Addis AI's own `duration_seconds` (s02: 6.24 s), so nothing is lost in download or conversion. But the clips themselves end on speech: in the last 600 ms of s02 the level is still -11 to -16 dBFS in the final 150 ms, then stops, with no natural decay or silence after the last syllable.
- **Tried:** s02 with different endings: Ethiopic full stop `።` 6.26 s, Latin period `.` 6.80 s with a softer decay to -49 dB, `። ...` 6.35 s, `።\n\n...` 6.55 s. One sample each, and the API is not deterministic, so not conclusive yet.
- **Tested on the Addis AI website:** all lines in one request had no cut endings, but no breath between sentences. The `።\n\n...` ending sounded best by ear.
- **Fixed:** the storyboard now sets `voice.end_marker = "\n\n..."` (appended to every line), `voice.addis_speed = 0.85` (sent as `voice_settings.speed`; probing showed 0.8 makes a line 28% longer, and `stability` is reported back in `meta.ignored_voice_settings`, so the API ignores it), and `voice.gap_s = 0.8` s of silence after each line for the narrator's breath. Lines are still sent one by one, so each shot stays under control and cached.
- **Side effect:** the slower voice made the film 85.3 s + 4 s end card = 89.3 s, just inside the 90 s limit. The end card went from 5 s to 4 s, and assembly now warns if the real length leaves 60–90 s.

## F08. The "..." end marker made the voice add sounds
- **What broke:** with `end_marker = "\n\n..."`, s01 ended with an extra "maa" sound and s09 said "የኛ ቀሩ" twice. Silence detection confirmed it: s09 had three speech bursts, the last a 1.2 s repeat, and s01 had an extra 0.9 s burst after a pause.
- **Fixed:** the end marker is now only `"\n\n"` (a paragraph break, nothing to pronounce), and every line gets an 80 ms fade-out in code, so a hard ending can't click. Speed went from 0.85 to 0.9 at the same time (feedback: slightly too slow).
- **Tried and dropped:** an automatic "seconds per character" check for repeated words. Short lines are naturally slower per character, so it flagged half the lines. Listening is still the check.
- **Cause:** not certain. The likeliest is that the voice model reads `...` as a pause sound and sometimes continues speaking. Would test by generating the same line 5× with and without `...` and counting artefacts.

## F09. Placeholder music sounded like scary static
- **What broke:** the radio-cut placeholder was a low A-minor drone (110 Hz) with tremolo, mixed at 55%. Listeners heard it as ominous static.
- **Fixed:** a very soft, steady C-major pad (C4–E4–G4, about -27 dBFS), no tremolo. It was only a pacing guide; the final film uses a Lyria 3 Pro score (EXPERIMENTS E06).

## F10. Keyframes drifted, then the Cloudflare free quota ran out
- **What broke (quality):** shots generated from scratch with reference sheets drifted: the house and majlis changed between shots (s02, s04), s05 looked modern with a jug instead of a jebena and coffee poured onto the tray, s06/s08 lost the other people, s07 changed the mother's clothes, s10 invented a second door. Root cause: every shot re-imagined the room.
- **What broke (quota):** while building a fixed "master plate" (our room with the door open) to edit every shot from, Cloudflare returned `429: you have used up your daily free allocation of 10,000 neurons` after about 18 FLUX.2 klein images. It resets at 00:00 UTC, after the deadline.
- **Fixed:** a continuity bible (`refs/BIBLE.md`: one room, a fixed seating map, fixed clothes, real prop designs, door always open), and every interior shot is now an **edit of one master plate** (`refs/plate.jpg`) instead of a fresh image. Generation moved to Nano Banana Pro in the AI Studio playground (Google AI Pro; the Gemini app declined the edit, see EXPERIMENTS E10), through the pipeline's `manual` provider (`keyframe.provider: "manual"` per shot): prompts in `inputs/keyframes/NANO_PROMPTS.md`, files saved to `inputs/keyframes/<id>.png`, hashed and logged like any other call. Two independent critic agents reviewed the prompts against the bible before generation.

## F11. Gemini API image models have no free tier
- **What broke:** calling Nano Banana through the API (`gemini-3.1-flash-image`, `gemini-2.5-flash-image`) with the free AI Studio key returned `429 ... generate_content_free_tier_requests, limit: 0`. The models are listed for the key, but the free quota for them is zero, as the brief warned ("moved behind paid billing"). A Google AI Pro subscription covers the Gemini app and the AI Studio playground, not the API key.
- **Kept:** `render_gemini()` in `pipeline/keyframes.py`, which works as soon as billing (or the cohort's frontier key) is attached.
- **Workaround:** generate in the AI Studio playground on the Pro plan (the Gemini app declined the same request), using the exact prompts in `inputs/keyframes/NANO_PROMPTS.md`, and feed the results in through the `manual` provider.

## F12. Ken Burns clips shook
- **What broke:** watching the first cut, I found it "shakes a lot". FFmpeg's `zoompan` filter snaps its crop window to whole pixels, so a slow 10% zoom over 7 s moves in visible one-pixel jumps (jitter), even after upscaling 2×.
- **Fixed:** `kenburns()` now renders each frame in Python: a fractional crop box resampled with a bicubic filter (`PIL.Image.transform(EXTENT)`), smoothstep easing at both ends, piped as raw frames to x264. The move was also reduced to 6%. All 10 clips rebuilt in 170 s.

## F13. Kaggle Wan 2.2 job: no internet inside the kernel
- **What broke:** the kernel started on a T4 but every `pip install` failed with `Failed to resolve 'pypi.org'`. The kernel metadata showed `enable_internet: true`, yet the session had no DNS. Kaggle only grants internet to phone-verified accounts, and the Wan weights (Hugging Face) need it too. Status `kernelworkerstatus.error` after 14 min of pip retries.
- **Tried:** added a 10-second internet check at the top of `kaggle/wan/wan_i2v.py`, so the job fails at once with a clear message instead of retrying pip for 14 minutes; retried once. The retry failed in 1 minute with `NO INTERNET in this Kaggle session ([Errno -3] Temporary failure in name resolution)`, which confirms it is the account setting, not a network blip.
- **Fallback at the time:** sub-pixel Ken Burns (F12); the final film later used Gemini Omni on all 10 shots (EXPERIMENTS E05).

## F14. A local network blip abandoned a running Kaggle job
- **What broke:** after phone verification fixed F13, the job was pushed and queued, but one `kaggle kernels status` call from this machine timed out (`ConnectTimeoutError ... api.kaggle.com`), and the pipeline stopped waiting while the GPU job carried on.
- **Fixed:** status polling now retries on errors, and `KAGGLE_RESUME=1` reattaches to the running kernel without uploading or pushing again.

## F15. Kaggle GPU queue longer than the time left
- **What broke:** after phone verification fixed F13, the 4th Wan 2.2 push sat in `KernelWorkerStatus.QUEUED` for more than 76 minutes on deadline day (`outputs/kaggle_run4.log`). Kaggle shows no queue position, so the wait cannot be predicted.
- **Cause:** shared free GPU capacity; likely high demand (many cohort members on the same deadline), not confirmed.
- **Worked around:** Gemini Omni (1.2 and 1.1 Flash) on all 10 shots (EXPERIMENTS E05); sub-pixel Ken Burns stays as the fallback. I stopped the local waiter so a late Wan result could not overwrite accepted clips; `KAGGLE_RESUME=1 python -m pipeline shots` reattaches to it later.

## F16. Forced regeneration returned the same bad take
- **What broke:** after the speed-up, s02, s04 and s09 came back longer than before (s09: 4.5 s → 8.2 s, repeated words). `--force --only s09` returned byte-identical clips three times.
- **Cause:** Addis AI's `client_request_id` is an idempotency key; the pipeline built it from a hash of the text, voice and settings, so a forced rerun sent the same id and got the cached clip back (`meta.idempotent_replay`).
- **Fixed:** `--force` now adds a timestamp nonce to the request id, so it gets a genuinely new take. s09 came back at 4.3 s on the first new try, s02 at 7.9 s on the first, and s04 at 7.8 s on the third (8.5 s and 9.3 s before it). Normal runs keep the stable id, so retries after a network error are still safe.

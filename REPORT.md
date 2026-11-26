# The Open Door: report

**Assignment 1, AI-Content Generation (Heritage Short)** · Repository: https://github.com/MuhidinM/heritage-short · Film: final 79 s cut in the repo at `outputs/film/` · public post (the 85 s cut viewers commented on): https://youtube.com/shorts/kQg8PvU8x6M

## 1. What I set out to make, and for whom
A 79-second illustrated film about how guests came to our house when I was young, how we
treated them, and how it made everyone feel: the Ethiopian hospitality I grew up with. The
coffee ceremony is only the occasion; the subject is the guests. The shoes at the door carry it
visually: a full row when the guests arrive, and only our family's three pairs at the end.

**Audience:** my family and Ethiopians of my generation at home and abroad, watching on a phone,
with English subtitles for viewers who don't know Ethiopia. **What they should feel:** the warmth
of being welcome in someone's home, and, for those who grew up with it, *"that was our house too."*
Narration is in Amharic (Addis AI voice Muaz), first person, an adult remembering.

The pipeline: one `storyboard.json` (10 shots, validated against a JSON Schema) drives five
stages: narration, keyframes, shots, music, assembly. Each stage caches by a hash of its inputs
and logs every call to `runs.jsonl`. `python -m pipeline film` rebuilds the film.

## 2. What I learned from my audience
**User test 1, radio cut** (voice and placeholder music only; 4 family members and friends via WhatsApp and Telegram; run late, after the pictures): "Voice is nice, just a bit slow." · "Sounds good. Maybe a little too AI-ish in some parts." · "The pauses are weird sometimes." · "Not bad actually." Two of four pointed at pacing, which matched a YouTube viewer's "sluggish" comment, so the narration was sped up and the pauses shortened (below). "AI-ish" is the limit of a synthetic Amharic voice: next time I'd record my own.

**User test 2, the published Short** (4 viewer comments on YouTube, 26 Nov): two named the intended feeling and all four praised the story. One wrote "It took me back to the good old days", and another that it "gave me goosebumps and reminded me of my childhood". One found "the sluggish conversation" the only flaw, so I sped up the narration (speed 0.9 → 1.0, breath 0.8 → 0.5 s; film 85.2 → 79.4 s). One said the story was lovely but wished it were "made with your own hands", not AI. I didn't "fix" that: it's a fair objection. The film keeps its AI label, and if I made it again, the faces would be hand-drawn and AI would be used only for motion and assembly. Caveat: four self-selected friends and family commenting in public lean positive.

**Author review, before the tests.** Listening and watching as the person whose memory this
is changed the storyboard visibly (each change is a storyboard edit; the regenerated lines and shots are in `runs.jsonl`):
- **Spoken Amharic:** I rewrote the narration from written to spoken Amharic, dropping the bookish "ነበር" endings, and fixed six spelling errors that the voice was reading literally (FAILURES F07–F08).
- **The dua:** it moved from my mother to my father, as it really was in our house; shot s08 now shows all six people praying together, seated on the majlis.
- **The ending:** I removed the line "That is the Ethiopia I grew up in", because it made that Ethiopia sound gone. It was replaced by "በራችን ዛሬም ክፍት ነው። Our door is still open."
- **The shoes:** they moved outside the door, and the count matches the cast (6, then 3) (EXPERIMENTS E02).
- **The images:** they had to show *our* kind of room (the majlis, people sitting on it, the door always open), which drove the master-plate method (EXPERIMENTS E04c).

## 3. The hardest problem: keeping one room and one family across ten shots
The first keyframes were generated shot by shot from reference sheets. Each was plausible
alone, but together they broke: the house and the majlis changed between shots, s05 became a
modern room with a jug instead of a jebena and coffee poured onto the tray, s10 grew a second
door, and the mother changed clothes (EXPERIMENTS E04). The **cause** was that every shot asked
the model to re-imagine the room. Two independent critic agents reviewed my prompts and found
two hidden causes. The character sheets show each person several times, sitting on straw mats,
so the model copied duplicates and mats into the room. And the mother and one neighbour both
wore blue, so they blurred together.

**Solution:** a continuity bible (`refs/BIBLE.md`: one room, a fixed seating map, fixed clothes,
real prop designs, the door always open) and a chain of *edits* instead of generations:
`room_window.jpg` → `plate.jpg` (door opened, cups made handleless) → `plate_seated.jpg` (five
people in fixed seats) → every shot adds only the boy and the action. 13 Nano Banana Pro
generations gave 9 accepted images, and the room is identical across all ten shots
(`outputs/keyframes/contact_sheet.jpg`). Along the way, Cloudflare's free quota ran out (F10),
and the Gemini API turned out to have no free image tier (F11).

## 4. Suggested practices, tested honestly
**One that beat my instinct: the JSON contract between stages.** My instinct was to fix
things by hand in an editor. The contract made every fix a one-line storyboard change. When
I corrected six Amharic spellings, only those six lines were sent to Addis AI again; the other
four were cache hits (33 narration cache hits in total, `runs.jsonl`). The same applied when
the dua moved to the father: one keyframe, one clip, one re-mix.

**One that did not, as written: "a reference sheet before keyframes".** It fixed the *style*
(E01: drawn characters stayed consistent, photoreal rooms did not), but on its own it did not
keep the *room* or the *cast* consistent (E04). The sheets even caused duplicates. What
worked was the sheet *plus* a master plate that every shot edits (E04c). So the practice
helped, but it was not enough by itself.

**Also tested:** "Wan 2.2 on a free Kaggle GPU". The script is wired (`kaggle/wan/`), but it
was blocked three ways: the kernel had no internet until the account was phone-verified (F13),
a local network blip abandoned one run (F14), and the GPU queue then ran past 76 minutes on
deadline day (F15). Ken Burns was the fallback the brief
allows, and my first version shook, because FFmpeg's zoompan snaps to whole pixels. A sub-pixel
renderer fixed it (E09).

## 5. Ceiling work
- **Open vs frontier motion (E05):** all ten shots animated with Gemini Omni (1.2 Flash, and 1.1 Flash while 1.2's per-model quota was spent); sub-pixel Ken Burns was the fallback until the quotas allowed the rest. Omni kept the illustrated style and the characters, about 60 s per clip. Its failures were specific: slow pull-backs invented off-frame space (shelves, a TV), and a fast laugh made the father's cup vanish. The fix that worked was a still camera, slow motion, and "every cup stays in its hand", which regenerated s07 cleanly. Wan 2.2 is wired but produced no clips (blocked). Caveat: one generation per shot, judged by me, so this shows feasibility, not a measured quality ranking.
- **Voice choice (E03, E08):** Dawit vs Muaz on the same two lines, then speed probes through the API (speed 0.8 makes a line 28% longer; `stability` is silently ignored). Muaz was chosen by ear, by me only; no blind test was run (low confidence, E03).
- **Score (E06):** three Lyria candidates with Ethiopian instruments and a timed structure that follows the story.
- **A reusable method:** the master-plate edit chain plus the continuity bible keeps a cast consistent across shots with no LoRA training.

## 6. What I would build next
1. Swap in Wan 2.2 clips for the calm shots once a GPU is free, and run a blind preference test (5+ people) of Wan vs Omni vs Ken Burns on the same shot, with cost and latency from `runs.jsonl`.
2. An Afaan Oromo version through Addis AI's Oromo voices, documenting where the voice fails.
3. Wire the frontier models through `render_gemini()` once billing or the cohort key is available, so `manual` steps become API calls and a clean clone regenerates every frame.

_Word count: ~1,000._

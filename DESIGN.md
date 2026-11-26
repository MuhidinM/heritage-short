# Design

## Audience and intent (written 26 Nov 2026, before any shot was generated)

**Who will watch:** my family and Ethiopians of my generation, at home and abroad, on their
phones (WhatsApp, Telegram, TikTok). A second audience is people who don't know Ethiopia,
watching with English subtitles.

**Where:** on a phone, vertical, often with the sound on low. So the story has to read from
the pictures and subtitles, and the narration has to be calm and clear.

**What they should feel at the end:** the warmth of being welcome in someone's home, and,
for those who grew up with it, *"that was our house too."* What they should understand:
in the Ethiopia I grew up in, a guest was served first, the eldest before the young, and the
door stayed open.

**What this film is not:** a film about coffee. The coffee ceremony is the occasion that
opens the door; the subject is the guests and how we treated them.

## Choices and reasons

| Choice | Reason |
|---|---|
| Hand-drawn storybook style, not photoreal | It reads as a memory, and AI keeps illustrated characters far more consistent than realistic faces. My first reference images mixed photoreal rooms with drawn people; see EXPERIMENTS E01. |
| The shoes at the door as the recurring image | One object shows arrival (a full row) and departure (only ours left) without dialogue. |
| Characters seen mostly from behind or in profile | Faces drift between AI shots; backs, hands and profiles stay consistent. |
| Fictional mother and boy, inspired by my mother | No real person's face or voice is generated, so no likeness consent is needed (see ETHICS.md). |
| Amharic narration, first person, adult remembering | It is my family's language, and the "I" makes it a memory rather than a documentary. |
| The dua is never heard | It is private; the music carries the moment. |
| Six people, six pairs of shoes | The shoe count must match who is in the room: family of three, three neighbours. |

Every shot's reason is in `storyboard.json` (`shots[].reason`).

## Author review (me, as the person whose memory this is), before the user tests
| What I noticed | Where | What changed in the storyboard |
|---|---|---|
| The narration read like written Amharic ("ነበር" endings); six words were misspelled and the voice read them literally | radio cut v1–v3 | All 10 lines rewritten in spoken Amharic (`shots[].narration.text`); spellings fixed; only those 6 lines regenerated (FAILURES F07–F08) |
| Sentence endings cut off; one "maa" sound and one repeated phrase | radio cut | `voice.end_marker`, `voice.gap_s` (0.8 s breath), an 80 ms fade (E07) |
| Too slow | radio cut | `voice.addis_speed` 0.85 → 0.9 (E08) |
| The placeholder music sounded like scary static | radio cut | soft major pad (F09); later the Lyria score (E06) |
| The dua was my father's, not my mother's; everyone should be present | keyframes | s08 narration and keyframe changed to the father with all six praying (E04c) |
| "That is the Ethiopia I grew up in" made that Ethiopia sound gone | script | removed; ending replaced with "በራችን ዛሬም ክፍት ነው። Our door is still open." (s10 + end card) |
| The house, majlis, clothes and door kept changing | keyframes v1 | master-plate method + `refs/BIBLE.md` (E04, E04c) |
| The video shook | film v1 | sub-pixel Ken Burns (E09) |
| Most shots were still pictures (no fire, no pour, nobody talking) | film v2 | Omni motion on all 10 shots (E05) |
| In s07 the father's cup disappears from his hand as he laughs | film v3 | s07 regenerated with cups pinned and a still camera (E05) |

## User test 1: the radio cut

Narration and placeholder music on a black screen, with English subtitles (`outputs/film/radio_cut.mp3` / `.mp4`), sent on WhatsApp and Telegram to 4 family members and friends (Amharic speakers; my primary audience). **Note on timing:** this test ran late, after the keyframes and the first public cut, not before the pictures as the brief suggests; my own listening (the author review above) did that job earlier.

| Who (audience fit) | Where | What they said | What I will change |
|---|---|---|---|
| Family/friend 1 | radio cut sent on WhatsApp / Telegram | "Voice is nice, just a bit slow." | Faster narration |
| Family/friend 2 | radio cut sent on WhatsApp / Telegram | "Sounds good. Maybe a little too AI-ish in some parts." | Not fixable with this voice: a known limit of synthetic Amharic TTS (Addis AI Muaz). Disclosed, not hidden. Next time: record my own voice, with consent noted in ETHICS. |
| Family/friend 3 | radio cut sent on WhatsApp / Telegram | "The pauses are weird sometimes." | Shorter, more even pauses |
| Family/friend 4 | radio cut sent on WhatsApp / Telegram | "Not bad actually." | None |

**What this test changed:** it confirmed the pacing fix already made after user test 2 (listeners heard the 81 s radio cut built at speed 0.9 / gap 0.8): `voice.addis_speed` 0.9 → 1.0 and `voice.gap_s` 0.8 → 0.5 s (narration 67.3 → 61.8 s). Two of four listeners (slow, odd pauses) and one viewer ("sluggish conversation") pointed at the pacing, so it was the one change with agreement across both tests. Caveat: 4 family and friends lean positive, and "AI-ish" can't be measured; a blind test against a human narrator would.

## User test 2: the near-final cut

Public YouTube Short (https://youtube.com/shorts/kQg8PvU8x6M), comments from viewers in my audience (Ethiopian family and friends), 26 Nov 2026.

| Who | Where | What they said | What I will change |
|---|---|---|---|
| Viewer 1 | YouTube comment | "It's a really lovely story however I wish it was not made with ai!! I would have enjoyed it much more had it been made with your own hands" | The story landed; the AI itself was the objection. That is a disclosure and craft question, not a fix: the film keeps its AI label and end card, and the report reflects on it. Next time: hand-drawn keyframes for the faces, with AI only for motion and assembly. |
| Viewer 2 | YouTube comment | "It's very nice just the sluggish conversation... but everything else is topnotch" | Narration pacing: the voice speed (0.9) plus a 0.8 s gap per line reads as slow. Changed: see below. |
| Viewer 3 | YouTube comment | "It took me back to the good old days❤" | None: this is the intended feeling (DESIGN: "that was our house too"). |
| Viewer 4 | YouTube comment | "Very nice video. It gave me goosebumps and reminded me of my childhood." | None: the intended feeling again (memory, childhood). |

**What the four comments add up to:** 2 of 4 name the intended feeling (childhood, "the good old days"); all 4 praise the story; 1 of 4 found the narration slow; 1 of 4 objected to AI itself. Caveat: 4 people, self-selected friends and family commenting in public, so they lean positive; strangers might react differently.

**Changes made because of this test:** the narration was sped up for the "sluggish conversation" comment: `voice.addis_speed` 0.9 → 1.0 and `voice.gap_s` (the breath after each line) 0.8 → 0.5 s in `storyboard.json`. Narration went from 67.3 s to 61.8 s and the film from 85.2 s to 79.4 s. The first regeneration made three lines *longer* (s09 went from 4.5 s to 8.2 s: repeated words), so those were regenerated until each was shorter than its old version (F16). The AI objection is answered in the report's reflection, not by a change to the film.

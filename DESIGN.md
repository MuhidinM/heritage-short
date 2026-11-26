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
| Most shots were still pictures (no fire, no pour, nobody talking) | film v2 | Omni motion on 9 of 10 shots (E05); s09 keeps a gentle pan |
| In s07 the father's cup disappears from his hand as he laughs | film v3 | s07 regenerated with cups pinned and a still camera (E05) |

## User test 1: the radio cut

Narration and placeholder music on a black screen, with English subtitles (`outputs/film/radio_cut.mp4`).

| Who (audience fit) | Where | What they said | What I will change |
|---|---|---|---|
| _person 1_ | | | |
| _person 2_ | | | |
| _person 3_ | | | |

**Changes made to the storyboard because of this test:** _(link to the commit/diff)_

## User test 2: the near-final cut

| Who | Where | What they said | What I will change |
|---|---|---|---|
| _person 1_ | | | |
| _person 2_ | | | |
| _person 3_ | | | |

**Changes made because of this test:**

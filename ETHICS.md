# Ethics: consent, labelling, licences

## Consent
| Person in the film | Real or fictional | Face generated? | Voice generated? | Consent |
|---|---|---|---|---|
| The mother | Fictional character, inspired by my mother's ceremony | Yes, as an illustrated character not modelled on her likeness | No | Not required: no real likeness. |
| The boy | Fictional, represents me as a child | Yes, illustrated, not my likeness | No | Not required (it is me) |
| Father and three neighbours | Fictional | Illustrated, seen from behind/side | No | Not required |
| Narrator | Synthetic voice (Addis AI voice `am-muaz` (Muaz)), speaking my words | — | Yes, a stock synthetic voice, not a clone of a real person | Not required; no voice cloning |

No real person's face or voice is replicated. If that changes (e.g. cloning my own voice), the
consent record goes here before generation.

## Labelling
- The film ends with an on-screen card: **"Made with AI"**.
- The post will be published with the platform's AI-content label switched on.
- Provenance metadata and watermarks (SynthID, C2PA) are left intact; the pipeline does not strip metadata.

## Licences
| Model / asset | Used for | Licence / terms | Output use |
|---|---|---|---|
| Nano Banana (Gemini app) | First character/room/prop/shoe sheets in `refs/` | Google Generative AI terms | Personal/creative use; SynthID watermark kept |
| Nano Banana Pro (`gemini-3-pro-image`, AI Studio, Google AI Pro) | Master plates and final keyframes | Google Generative AI terms | Personal/creative use; SynthID kept |
| Gemini Omni 1.2 / 1.1 Flash (AI Studio, Google AI Pro) | Moving shots s01–s10 | Google Generative AI terms | Personal/creative use; SynthID kept; native audio stripped (only my narration and the score are heard) |
| Lyria 3 Pro Preview (AI Studio, Google AI Pro) | The score (3 candidates, 1 used) | Google Generative AI terms | Personal/creative use; SynthID audio watermark kept |
| FLUX.2 klein via Cloudflare Workers AI | First-pass keyframes (rejected, kept as evidence) | Cloudflare terms; BFL model licence | Not in the final film |
| Wan 2.2 TI2V-5B | Open-model motion path (wired, blocked) | Apache 2.0 | Not in the final film |
| Addis AI Voices 2, voice Muaz | Amharic narration | Addis AI terms: output may be used commercially; AI disclosure required | Allowed, disclosed by the end card and the post label |
| Gemini TTS / Meta MMS-TTS | Considered for comparison; not used in the film | Gemini API terms / CC-BY-NC 4.0 | Not used |

No living artist's name is used in any prompt; the style is described by its qualities
(hand-drawn, ink outlines, soft painterly colours).

## Viewer comments
User-test quotes come from public YouTube comments and messages from family and friends; they are quoted anonymously (Viewer 1–4, Family/friend 1–4).

## Private data
No family names, addresses or photos are sent to any model. The free tiers of some providers
may use inputs for training, so prompts contain only invented, general descriptions.

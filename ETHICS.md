# ETHICS.md: consent, licences, labelling

## Who the film is about, and what is shown
The film is about my parents. No real person is shown or voiced.
- **Pictures:** AI-made illustrations of hands, objects and places. Faces are not shown in detail. No photo of anyone was used as an input.
- **Voice:** Gemini's preset voice "Sulafat" reads my own words. No voice was cloned.
- **Text:** the story and narration are my own words, written first in Amharic and narrated in English.
- **End card:** dedicates the film to my mother and father and says "Made with AI".

## Consent record
Neither parent is shown or voiced, but the film is about them and is shared publicly, so I asked for their consent.

| Person | Role in the film | How I asked | Their answer | Date | Proof |
|---|---|---|---|---|---|
| Mother | Subject of the story (not shown or voiced) | By phone call. I explained my plan: a short film about her and what I learned from her, made with AI, using illustrated pictures and no real face or voice. | Agreed. | About 25 November 2026 (the day the assignment was given) | Verbal consent in a phone call. I have no written or recorded copy. |
| Father | Subject of the story (not shown or voiced) | By phone call. I explained the same plan. | Agreed. | About 25 November 2026 | Verbal consent in a phone call. I have no written or recorded copy. |

After the film was made, both of them watched it and were happy with it.

Because the proof is verbal only, I record that limit here plainly. No real face, photo or voice of either parent appears in the film, so nothing of theirs was generated or used.

## Privacy
No full names or identifying details of my parents are in the narration, prompts or subtitles. The only family text sent to online services is the narration text and the image prompts.

## Licences (as I understand them; last checked: TODO date)
| Tool | Used for | Licence or terms |
|---|---|---|
| Gemini 3.8 Flash TTS (Google Gemini API) | narration | Google's Gemini API terms |
| FLUX.1 schnell via Cloudflare Workers AI | keyframes | Apache 2.0 on the model page (to confirm), plus Cloudflare's terms |
| My own score generator (`pipeline/make_score.py`, numpy) | music | my own code; numpy is BSD-licensed; the audio it makes is mine |
| FFmpeg (a GPL build) | assembly | used as an external command-line tool, not redistributed |
| Pillow | end card text | HPND |

Tried but not used: ACE-Step 1.5 and Wan 2.2 (no working GPU route, see FAILURES.md F1 and F2).

## Labelling
- The film ends with a 3-second end card: "Made with AI".
- The public post says it was made with AI, and I switch on the platform's AI label if it offers one.
- I did not remove any watermark or provenance metadata.
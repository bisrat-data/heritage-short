# Experiments

## E1: Which score sits best under the voice?
- **Hypothesis:** a slow, low-tempo pad (calm) leaves the most room for the narration, so it will suit a calm family story better than a brighter or sadder score.
- **Change:** same seed (7) and same 72 s length for all three; only the preset changed (calm, warm, tender). Generated with `pipeline/make_score.py`, listened to each, then mixed the chosen one under the narration.
- **Result (evidence):** I listened to all three files in `outputs/music/`.
  - calm: slow and soft, nothing competes with the voice.
  - warm: a bit brighter and faster, nicer but more noticeable under the voice.
  - tender: sadder and slower, too heavy for this story.
- **Decision and why:** calm. I did not want the background music to disturb the story, and the story itself is calm. (`score.wav` is the calm file; the ACE-Step attempt failed, see F1 in FAILURES.md.)

## E2: Ducking
- **Hypothesis:** sidechain compression (threshold 0.02, ratio 6, attack 300 ms, release 1500 ms) keeps words clear without the music pumping.
- **Change:** compared placeholder drone mix with the final mix on phone speaker.
- **Result:** calm: slow and soft, nothing competes with the voice.
  - warm: a bit brighter and faster, nicer but more noticeable under the voice.
  - tender: sadder and slower, too heavy for this story.

## E3: Cached re-run
- **Hypothesis:** a re-run changes only what changed.
- **Change:** second `run_all` with no edits.
- **Result:** narration 7.6 s, keyframes 4.8 s, shots 3.7 s, all "cache hit" (versus 79.3 s, 35.3 s and 77.7 s for the first full run).
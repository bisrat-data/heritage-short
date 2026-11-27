# EXPERIMENTS.md

Three experiments are logged here. The brief suggests about ten. I did not run the rest, and I do not invent results for them.

## E1: Which score sits best under the voice?
- **Why I ran it:** a teammate told me to add background music (DESIGN.md, user test 1), and the AI music tools had failed (FAILURES.md F1).
- **Hypothesis:** a slow, low-tempo pad (calm) leaves the most room for the narration, so it suits a calm family story better than a brighter or sadder score.
- **Change:** same seed (7) and same length (72 s) for all three. Only the preset changed: calm, warm, tender. Generated with `pipeline/make_score.py`. I listened to each, then mixed the chosen one under the narration.
- **Result (evidence):** I listened to the three files in `outputs/music/`.
  - calm: slow and soft, nothing competes with the voice.
  - warm: a bit brighter and faster, nicer but more noticeable under the voice.
  - tender: sadder and slower, too heavy for this story.
- **Decision and why:** calm. The story is calm and the music must not disturb it. `score.wav` is the calm file. (The ACE-Step attempt failed, see FAILURES.md F1.)

## E2: Does ducking keep the words clear?
- **Hypothesis:** sidechain compression (threshold 0.02, ratio 6, attack 300 ms, release 1500 ms) keeps the narration clear without the music pumping.
- **Change:** compared the film made with the placeholder drone against the final mix, listening on a phone speaker.
- **Result (evidence):** TODO. Write only what you actually heard: were the words clear while the music played, and did the music rise back in the pauses? Name the file you listened to and the time in it.
- **Decision and why:** TODO (keep the settings, or change them, and why).

## E3: Does the cache skip unchanged work?
- **Hypothesis:** a second run with no edits regenerates nothing.
- **Change:** ran `python -m pipeline.run_all` again with no edits.
- **Result (evidence):** every stage printed `cache hit`. Times of the second run: narration TODO s, keyframes TODO s, shots TODO s. First full run, from `runs.jsonl`: narration 79.3 s, keyframes 35.3 s, shots 77.7 s.
- **Decision and why:** keep hash-based caching. It saves free-tier quota and lets me change one shot and rebuild only that shot.

## Ideas I did not run
Narration style text on and off; image steps 4 versus 8 on one shot; a shorter pause after each shot (0.4 s instead of 0.9 s); a different Gemini voice for one line.
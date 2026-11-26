# Failures

## F1: ACE-Step music failed on every hosted route
- **Stage:** music
- **Saw:** Hugging Face demo: "model not initialized" and it failed again on retry. acemusic.ai asked me to upgrade. Kaggle notebook did not run for me [add the actual error]. Colab also failed [add error].
- **Tried:** all four routes, screenshots kept. Spent most of a day on it.
- **Fix:** wrote my own generator (`pipeline/make_score.py`, numpy) with 3 presets (calm, warm, tender), chose one, and wired it into `music.py` with caching and logging.
- **Next time:** build the offline fallback first and treat the AI model as an upgrade.

## F2: Wan 2.2 video not generated
- **Saw:** the Kaggle GPU setup did not complete [add reason].
- **Fix:** animated the keyframes with FFmpeg Ken Burns (push in, pan, pull back), which the brief allows. 18 clips in 77.7 s total on CPU.

## F3: End card text invisible on Windows
- **Saw:** the last seconds showed no readable text. `assemble.py` loaded a Linux font path, Pillow fell back to a tiny default font.
- **Fix:** a list of font paths (Linux, Windows, macOS) with a sized fallback. Checked by opening `endcard_v.png`.

## F4: Edit broke assemble.py
- **Saw:** `IndentationError`, then the build functions were missing after a bad paste.
- **Fix:** restored `concat`, `build_film`, `build_radio`, `main`. Also joined the end card with a re-encoding concat filter instead of stream copy.

## F5: Windows encoding error
- **Saw:** `UnicodeDecodeError: 'charmap' codec ... 0x8d` when a one-line check opened `storyboard.json` without an encoding.
- **Fix:** open with `encoding="utf-8"`; the pipeline already does.

## F6: Slow TTS call
- **Saw:** shot_06 narration took 30.3 s versus about 6 s for the others.
- **Handled by:** the retry wrapper and caching, so it ran once and is never repeated.

## F7: Seeds not logged for keyframes
- **Saw:** `runs.jsonl` shows `seed: null` for FLUX calls, so a keyframe cannot be reproduced exactly. Known gap.
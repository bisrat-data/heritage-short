# FAILURES.md

## F1: Every route to AI music failed
- **Stage:** music
- **What I saw:**
  - acemusic.ai made a track but showed "Upgrade to download" for MP3 and WAV.
  - The Hugging Face ACE-Step demo showed "Failed to create sample: 5Hz LM not initialized", then "Model not fully initialized. Missing components: model, vae, text_tokenizer, text_encoder", on every retry.
  - Colab showed "Failed to assign a backend. No backend with GPU available."
  - Kaggle's GPU queue never started my notebook: position 907, later 902, 853, 852 and 842. I also tried the install and start cells on a CPU session, as a teammate suggested, and they did not finish in the time I had.
- **What I tried:** all four routes, in different modes and with different settings (Simple and Custom mode, Thinking off, instrumental on). Screenshots kept. Most of a day went into this.
- **Fix:** I wrote my own generator (`pipeline/make_score.py`, numpy) with three presets (calm, warm, tender), compared them (EXPERIMENTS.md E1), chose one, and connected it to `music.py` with caching and logging.
- **Next time:** build the offline fallback first, and treat the AI music model as an upgrade, not the plan.

## F2: Wan 2.2 video was never generated
- **What I saw:** I never got a GPU session (see F1), so Wan 2.2 did not run.
- **Fix:** animated the keyframes with FFmpeg Ken Burns moves (push in, pan, pull back), which the brief allows. 18 clips (9 shots, two shapes) took 77.7 s in total.

## F3: End card text was unreadable on Windows
- **What I saw:** the last seconds showed no readable text. `assemble.py` loaded a Linux font path, so on Windows Pillow fell back to a tiny default font.
- **Fix:** a list of font paths (Linux, Windows, macOS) with a sized fallback. I checked the result by opening the end card picture.

## F4: A bad paste broke assemble.py
- **What I saw:** an `IndentationError`, and then the build functions were missing after a bad paste.
- **Fix:** restored `concat`, `build_film`, `build_radio` and `main`. I also joined the end card with a re-encoding concat instead of a stream copy.

## F5: Windows text encoding error
- **What I saw:** `UnicodeDecodeError: 'charmap' codec ... 0x8d` when a one-line check opened `storyboard.json` without an encoding.
- **Fix:** open the file with `encoding="utf-8"`. The pipeline already does this.

## F6: One slow narration call
- **What I saw:** the shot_06 narration took about 30 s, against about 6 s for the others (`runs.jsonl`).
- **Handled by:** nothing was needed. The slow call is cached, so it ran once and is never repeated.

## F7: Keyframe seeds are not logged
- **What I saw:** `runs.jsonl` shows `seed: null` for the image calls, because the pipeline does not send a seed to the image model. A keyframe therefore cannot be reproduced exactly.
- **Status:** a known gap. The fix would be to send and log a seed, if the provider accepts one.

## F8: The end card was cut off the final film
- **What I saw:** the film came out at 67.5 s instead of 71.4 s, because the last FFmpeg step used `-shortest` and the audio was shorter than the picture.
- **Fix:** padded the audio so it covers the end card and removed `-shortest`. I checked with `ffprobe`: the film is now 71.4 s.
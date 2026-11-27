# ARCHITECTURE.md

## The idea

`storyboard.json` is the single contract. Every stage reads it and writes files into `outputs/`.
Stages never call each other; they only share files. So I can run, fix or replace one stage without touching the others.

```
storyboard.json -> validate -> narration -> keyframes -> shots -> music -> assemble -> films
                       |            |            |          |        |         |
                   schema/      wav + meta    jpg + meta  mp4 + meta  wav     mp4 + srt
                                  every model call -> runs.jsonl
```

## Contracts between stages

| Stage | Script | Reads | Writes |
|---|---|---|---|
| validate | `pipeline/validate.py` | `storyboard.json`, `schema/storyboard.schema.json` | stops the run if the plan breaks the schema |
| narration | `pipeline/narration.py` | each shot's narration text, voice and style | one `.wav` per shot, plus a `.meta.json` with its duration |
| keyframes | `pipeline/keyframes.py` | each shot's image prompt, the style block, model and steps | one square `.jpg` per shot (FLUX.1 schnell on Cloudflare, 4 steps) |
| shots | `pipeline/shots.py` | keyframe, camera move, narration length | one vertical and one horizontal `.mp4` per shot (FFmpeg Ken Burns) |
| music | `pipeline/music.py`, `pipeline/make_score.py` | music settings (preset, seed, length) | `outputs/music/score.wav` |
| assemble | `pipeline/assemble.py` | everything above | `film_vertical.mp4`, `film_horizontal.mp4`, `subtitles_en.srt` |

`pipeline/run_all.py` runs them in this order. `pipeline/common.py` holds the shared helpers (paths, fingerprints, retries, logging).

## How the timing works

Narration is made first, because the spoken length sets each shot's length: shot length = narration length + a short lead-in + a short tail, and never below the minimum shot length. Subtitles are timed from the narration.

## Caching

Each output has a sidecar `<file>.meta.json` holding a fingerprint (a SHA-256 hash) of exactly the inputs that made it: for narration the text, voice and style; for keyframes the prompt, style block, model and steps; for shots the keyframe, camera move, length and shape.
On the next run the stage recomputes the fingerprint. If it matches and the file exists, the stage prints `cache hit` and skips the work.
So changing one narration line rebuilds only that shot's audio and that shot's two clips. Assembly is cheap and deterministic, so it always runs.

## Retries and failure handling

- `retry()` repeats a failed call up to 4 times, waiting 3 s, then 6 s, then 12 s, because free tiers often answer "too many requests" or "server busy". Client errors such as a wrong key are not retried, because repeating them cannot help.
- If a stage still fails, the run stops with a clear message. Because of caching, running again continues from where it stopped.
- `MOCK=1` makes every model stage produce a cheap placeholder, so the plumbing can be tested without keys.

## Fallbacks I chose, and why

| Planned | What happened | What I used instead |
|---|---|---|
| Wan 2.2 video on a free GPU | I never got a GPU session (FAILURES.md F1, F2) | FFmpeg Ken Burns moves over each keyframe |
| ACE-Step music | the hosted demo, acemusic.ai, Colab and Kaggle all failed (F1) | my own score generator, `make_score.py` (numpy), three presets, cached and logged |

The score is made by code, not by an AI music model. That is a limit, and I say so plainly.

## Logging and secrets

- `runs.jsonl` gets one JSON line per model call: time, stage, model, parameters, seed, latency, cost, status and a `mock` flag.
- Keys live in `.env`, which is listed in `.gitignore`. Only `.env.example` (empty values) is committed.

## Audio and video details

- Both shapes (9:16 and 16:9) are made from the same square keyframes, cropped around the centre.
- Music is ducked under the voice with FFmpeg `sidechaincompress` (threshold 0.02, ratio 6, attack 300 ms, release 1500 ms), then normalised to about -14 LUFS.
- English subtitles are burned in, with margins that keep them inside the vertical safe area.
- A 3-second end card says "For my mother and father / Made with AI". The finished film is 71.4 s.

## Known limits

- Keyframe seeds are not logged (FAILURES.md F7), so a keyframe cannot be reproduced exactly.
- The moving shots are Ken Burns moves, not generated video.
- Only one structured user test is on record, and its replies were short (DESIGN.md).
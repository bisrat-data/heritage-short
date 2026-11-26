# Architecture

## The idea

`storyboard.json` is the single contract. Every stage reads it and writes files into `outputs/`.
Stages never call each other. They only share files, so any stage can be run, fixed or replaced alone.

```
storyboard.json -> validate -> narration -> keyframes -> shots -> music -> assemble -> films
                       |            |            |          |        |         |
                   schema/      wav + meta    jpg + meta  mp4 + meta  wav     mp4 + srt
                                         every model call -> runs.jsonl
```

## Contracts between stages

| Stage | Input it needs | Output it promises |
|---|---|---|
| validate | storyboard.json | stops the run if the storyboard breaks the schema or a rule |
| narration | `shots[].narration`, `config.narration` | one `.wav` per shot, plus `.meta.json` with its duration |
| keyframes | `shots[].image_prompt`, `config.style_block`, `config.keyframes` | one square `.jpg` per shot |
| shots | keyframe, `camera`, narration duration, `config.pacing` | one vertical and one horizontal `.mp4` per shot |
| music | `music_cues` | `outputs/music/score.wav` (or a placeholder) |
| assemble | all of the above | `film_vertical.mp4`, `film_horizontal.mp4`, `subtitles_en.srt` |

Narration is generated first because the spoken length sets each shot's length:
shot length = narration length + lead-in + tail (never below `min_shot_seconds`).

## Caching

Each output has a sidecar `<file>.meta.json` holding a fingerprint (SHA-256) of exactly the inputs that made it:
the text, voice, style and model for narration; the prompt, style block, model and steps for keyframes;
the keyframe's own fingerprint, camera, length and shape for shots.
On the next run, the stage recomputes the fingerprint. If it matches and the file exists, it prints `cache hit` and skips the work.
Change one narration line, and only that shot's audio and that shot's two clips are rebuilt.
Assembly is cheap and deterministic, so it always runs.

## Retries and failure handling

- `common.retry` repeats a failed call up to 4 times, waiting 3 s, 6 s, 12 s (free tiers often answer 429 or 5xx).
  Client errors such as 401 or 400 are not retried, because repeating them cannot help.
- A stage that still fails stops the run with a clear message. Because of caching, running again continues from where it stopped.
- If a shot asks for a Wan 2.2 clip that does not exist, `shots.py` falls back to a Ken Burns move over the keyframe,
  so the film can always be finished.
- If no chosen score exists, `music.py` makes a quiet placeholder so the pipeline and the radio cut still run.

## Logging and secrets

- `runs.jsonl`: one JSON line per model call with timestamp, stage, model, parameters, seed, latency, cost, status and a `mock` flag.
- Keys live in `.env`, which is listed in `.gitignore`. Only `.env.example` (empty values) is committed.

## Audio and video details

- Both shapes come from the same square keyframes, cropped around the centre (so subjects are composed in the middle).
- Music is ducked under the voice with FFmpeg `sidechaincompress` (threshold 0.02, ratio 6, attack 300 ms, release 1500 ms),
  then normalised with `loudnorm` to about -14 LUFS, true peak -1 dB.
- English subtitles are burned in with margins that keep them inside the vertical safe area.
- The end card says the film was made with AI.

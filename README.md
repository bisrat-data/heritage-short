# For My Mother and Father: a Heritage Short

A 60-90 second film, narrated in English (my story was first written in Amharic) with English subtitles, about what my mother and
father taught me. The film is made by a small pipeline in code: one file, `storyboard.json`,
is the contract between every stage. Change one shot in the storyboard, run again, and only
that shot is regenerated.

## Run it (one command)

```bash
git clone <this repository> && cd heritage-short
pip install -r requirements.txt          # requests, jsonschema, Pillow
# also install FFmpeg (https://ffmpeg.org) so that `ffmpeg` and `ffprobe` work in the terminal
cp .env.example .env                     # then paste your keys into .env (never commit .env)
make film                                # validate -> narration -> keyframes -> shots -> music -> assemble
```

Result: `outputs/film_vertical.mp4` (9:16) and `outputs/film_horizontal.mp4` (16:9).

No keys yet? `make mock` runs the whole pipeline with placeholder pictures and sound,
so you can check that everything is wired correctly (placeholder runs are marked `"mock": true` in `runs.jsonl`).

| Command | What it does |
|---|---|
| `make smoke` | Calls each provider once and logs latency. Run this first. |
| `make validate` | Checks `storyboard.json` against `schema/storyboard.schema.json` |
| `make radio` | Narration over placeholder music on black (for the first user test) |
| `make film` | The whole pipeline |
| `make costs` | Summarises `runs.jsonl` per stage (paste into COSTS.md) |

Keys needed in `.env`: `GEMINI_API_KEY` (Google AI Studio), `CLOUDFLARE_ACCOUNT_ID` and `CLOUDFLARE_API_TOKEN` (Workers AI).

## What each stage does

| Stage | Script | Reads | Writes | Tool |
|---|---|---|---|---|
| validate | `pipeline/validate.py` | storyboard.json, schema | pass or fail | JSON Schema |
| narration | `pipeline/narration.py` | `narration`, voice, style | `outputs/narration/shot_XX.wav` | Gemini 3.8 Flash TTS |
| keyframes | `pipeline/keyframes.py` | `image_prompt`, style block | `outputs/keyframes/shot_XX.jpg` | FLUX.1 schnell on Cloudflare Workers AI |
| shots | `pipeline/shots.py` | keyframe, camera, narration length | `outputs/shots/{v,h}/shot_XX.mp4` | FFmpeg (Ken Burns), or a Wan 2.2 clip if present |
| music | `pipeline/music.py` | music cue | `outputs/music/score.wav` (placeholder until the ACE-Step score exists) | ACE-Step 1.5 on Kaggle |
| assemble | `pipeline/assemble.py` | everything above | both films, `subtitles_en.srt` | FFmpeg |

Every model call adds one line to `runs.jsonl` (model, parameters, latency, status).

## Change one shot and regenerate only that shot

1. Edit one `image_prompt` or one `narration` in `storyboard.json`.
2. Run `make film`.
3. Only that shot's call is repeated; every other stage prints `cache hit`.

You can also force one shot: `python -m pipeline.narration --only shot_03`.

## Documents

`DESIGN.md` (audience and user tests), `ARCHITECTURE.md` (contracts, caching, failures),
`EXPERIMENTS.md`, `FAILURES.md`, `COSTS.md`, `ETHICS.md` (consent, licences, AI label).

## Cost

Everything runs on free tiers. Measured numbers are in `COSTS.md`.

## Status

Written and tested with placeholder outputs: validation, caching, logging, assembly, both aspect ratios, subtitles, ducking, loudness, end card.
Not yet connected: the Wan 2.2 and ACE-Step Kaggle notebooks, and Addis AI as an alternative narration voice.

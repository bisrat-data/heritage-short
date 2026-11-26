# Architecture

## Contract
`storyboard.json` is the single source of truth: 9 shots, each with narration text, image prompt, camera move,
subtitle and reason; plus `config` (fps, pacing, end card) and `music_cues`. `schema/storyboard.schema.json` defines it.
`pipeline/validate.py` checks it before every run and stops with a readable list of errors.

## Stages (one script each, all import `pipeline/common.py`)
validate, narration.py, keyframes.py, shots.py, music.py (+ make_score.py), assemble.py. `run_all.py` runs them in order and
stops with "Fix it, then run again" if one fails.

## Caching
Each output has a `.meta.json` holding a hash of its inputs (`sha()` of prompt, params, text). `is_cached()` skips a stage
only if the file exists AND the hash matches. Edit one shot and only its narration, keyframe and clips rerun.
Evidence: a second run took seconds (narration 8.5 s, keyframes 4.0 s, shots 3.2 s) versus 79/35/78 s on first generation.

## Failure handling
`retry()` retries 429 and 5xx errors with doubling waits (3, 6, 12 s) and does not retry client errors.
Every model call is logged by `log_run()` to `runs.jsonl` (stage, model, params, seed, latency, cost, status).
Because outputs are cached, a crash mid-run costs nothing: finished stages are skipped.
Fallbacks chosen after real failures: Ken Burns instead of Wan 2.2, own synth instead of ACE-Step (see FAILURES.md).

## Assembly
Audio: narration mixed on top; music ducked by `sidechaincompress`; loudnorm to -14 LUFS, true peak -1 dB.
Video: shots concatenated, English subtitles burned in, 3 s end card appended, exported 9:16 and 16:9.
Known gaps: keyframe seed is not logged; costs for free-tier calls are logged as null.
# The Heritage Short

A 60–90 s vertical and horizontal short film about family love and what I learned from my parents,
narrated by AI, with an original score, English subtitles and a "Made with AI" end card.
A written storyboard (`storyboard.json`) is turned into narration, keyframes, moving shots, a score and a finished edit by code.

## Run it (one command)
    pip install -r requirements.txt
    cp .env.example .env     # then add your keys (see .env.example)
    python -m pipeline.run_all        # or: make film
Needs Python 3.12, FFmpeg on PATH. Output: `outputs/film_vertical.mp4`, `outputs/film_horizontal.mp4`, `outputs/subtitles_en.srt`.
`MOCK=1` runs every model stage with placeholders and no keys.

## What it does
validate -> narration (Gemini TTS) -> keyframes (Cloudflare FLUX.1 schnell) -> shots (FFmpeg Ken Burns)
-> music (own numpy synth) -> assemble (FFmpeg: ducking, subtitles, loudness -14 LUFS, end card, both ratios).
Change one shot in `storyboard.json` and only that shot regenerates; everything else is a cache hit.

## What it costs
$0 spent: all free tiers. First full run: about 80 s narration + 35 s images + 78 s shots + 5 s music on top of assembly (~4 min);
a re-run with no changes takes seconds. List-price equivalent under one cent for images. Details in `COSTS.md`.

## Files
README, ARCHITECTURE, DESIGN, EXPERIMENTS, FAILURES, COSTS, ETHICS, REPORT, `runs.jsonl` (one line per model call).
Secrets live only in `.env` (git-ignored).

## Change one shot and regenerate only that shot

1. Edit one narration line or one image prompt in `storyboard.json`.
2. Run `python -m pipeline.run_all`.
3. Only that shot's narration, image and clips are rebuilt. Every other stage prints `cache hit`, and `runs.jsonl` gets one new line per model call.

## Why the score is made by code

I tried ACE-Step on a hosted demo, acemusic.ai, Colab and Kaggle, and none gave me a working GPU or download (see FAILURES.md F1). So the score is made by my own generator, `pipeline/make_score.py`, with three presets (calm, warm, tender). It is an algorithmic score, not an AI music model.
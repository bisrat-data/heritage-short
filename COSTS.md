# Costs and measurements

Measured from `runs.jsonl` (real runs only; early placeholder "mock" runs are excluded).

| Stage | Model | Calls | Total latency (s) | Average (s) | Output |
|---|---|---|---|---|---|
| narration | gemini-3.8-flash-tts (voice Sulafat) | 9 | 79.3 | 8.8 (median ~6.0, one 30.3 s outlier on shot_06) | 56.7 s audio, 660 characters |
| keyframes | Cloudflare flux-1-schnell, 4 steps | 9 | 35.3 | 3.9 (first call 8.7) | 9 images |
| shots | ffmpeg Ken Burns (CPU) | 18 (9 vertical + 9 horizontal) | 77.7 | 4.3 | 68.4 s of video per ratio |
| music | numpy synth (own code) | 1 | 5.2 | 5.2 | 72 s stereo score |
| assemble | ffmpeg | per run | [paste from terminal] | | 2 MP4 + SRT |

Smoke test (first run of each provider): ffmpeg 0.04 s, Gemini TTS 6.1 s, Cloudflare FLUX 3.9 s.

## Free-tier limits I met
| Service | What I found |
|---|---|
| Gemini API (TTS) | Worked on the free key; one call took 30 s (slow response, no failure). [add any 429 you saw] |
| Cloudflare Workers AI | Worked on the free daily allowance; no quota error in 9 images. |
| ACE-Step (HF demo, acemusic.ai, Kaggle, Colab) | Failed on all four, see FAILURES.md. |

## List-price equivalent (checked 26 Nov 2026)
- Images: Cloudflare lists flux-1-schnell at $0.0000528 per 512x512 tile plus $0.0001056 per step. For 9 images at 4 steps that is about $0.004 (512x512) to $0.006 (1024x1024), so under one cent. [state your image size]
- TTS: 660 characters / 56.7 s audio. [look up Gemini TTS price on ai.google.dev pricing and multiply; write the number and date]
- Music, Ken Burns, assembly: $0 (run locally).
Actual money spent: $0.

## GPU minutes
0 measured. No Kaggle/Colab job completed (see FAILURES.md), so Wan 2.2 and ACE-Step used no GPU time here.

## Frontier comparison
No frontier model access, so none made.
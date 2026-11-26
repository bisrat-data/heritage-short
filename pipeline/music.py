"""Stage: music.

Original score synthesised in code (pipeline/make_score.py, numpy only, MIT-free of
any third-party model). ACE-Step was tried first on the HF demo, acemusic.ai, Kaggle
and Colab; all four failed (see FAILURES.md), so this stage is the fallback backend.
Output: outputs/music/score.wav. Cached by a hash of preset, seed and duration.
"""
import time
import wave

from pipeline.common import OUT, is_cached, log_run, sha, write_meta
from pipeline.make_score import SR, render

PRESET, SEED, SECONDS = "calm", 7, 72


def main():
    folder = OUT / "music"
    folder.mkdir(parents=True, exist_ok=True)
    out = folder / "score.wav"
    key = sha({"preset": PRESET, "seed": SEED, "seconds": SECONDS, "v": 1})
    if is_cached(out, key):
        print("[music] score: cache hit")
        return
    print(f"[music] synthesising score (preset={PRESET}, seed={SEED})")
    t0 = time.time()
    audio = render(PRESET, SECONDS, SEED)
    with wave.open(str(out), "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((audio * 32767).astype("<i2").tobytes())
    write_meta(out, key, preset=PRESET)
    log_run("music", "numpy-synth", {"preset": PRESET, "seconds": SECONDS},
            time.time() - t0, seed=SEED, cost_usd=0.0)


if __name__ == "__main__":
    main()
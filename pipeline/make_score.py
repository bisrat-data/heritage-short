import argparse, json, time, wave
import numpy as np

SR = 44100
PRESETS = {  # name: (bpm, chord roots as MIDI, minor/major flags)
    "calm":   (60, [(57, "m"), (53, "M"), (48, "M"), (55, "M")]),   # Am F C G
    "warm":   (72, [(48, "M"), (55, "M"), (57, "m"), (53, "M")]),   # C G Am F
    "tender": (54, [(50, "m"), (46, "M"), (53, "M"), (48, "M")]),   # Dm Bb F C
}

def hz(m): return 440.0 * 2 ** ((m - 69) / 12)

def env(n, attack, release):
    t = np.arange(n) / SR
    return np.clip(np.minimum(t / attack, (n / SR - t) / release), 0, 1)

def pad(freq, dur, detune):
    t = np.arange(int(dur * SR)) / SR
    y = sum(a * np.sin(2 * np.pi * (freq + detune) * (i + 1) * t)
            for i, a in enumerate((1.0, 0.35, 0.15)))
    return y * env(len(t), 2.5, 3.0)

def pluck(freq, dur=1.6):
    t = np.arange(int(dur * SR)) / SR
    return np.sin(2 * np.pi * freq * t) * np.exp(-3.5 * t)

def render(preset, duration, seed):
    bpm, prog = PRESETS[preset]
    rng = np.random.default_rng(seed)
    beat = 60 / bpm
    chord_len = beat * 8
    n = int(duration * SR)
    out = np.zeros((n, 2))
    i, t0 = 0, 0.0
    while t0 < duration:
        root, q = prog[i % len(prog)]
        third = 3 if q == "m" else 4
        notes = [root, root + third, root + 7, root + 12]
        for k, m in enumerate(notes):
            for ch, d in ((0, 0.25), (1, -0.25)):
                seg = pad(hz(m), chord_len + 3, d) * 0.12
                s = int(t0 * SR); e = min(n, s + len(seg))
                out[s:e, ch] += seg[: e - s]
        for b in range(8):  # soft arpeggio, one note per beat
            m = notes[b % 4] + 12
            seg = pluck(hz(m)) * (0.10 + 0.04 * rng.random())
            s = int((t0 + b * beat) * SR)
            if s >= n: break
            e = min(n, s + len(seg))
            out[s:e, 0] += seg[: e - s] * 0.9
            out[s:e, 1] += seg[: e - s] * 1.1
        t0 += chord_len; i += 1
    out *= env(n, 3.0, 5.0)[:, None]          # fade in / out
    out *= 0.6 / max(1e-9, np.abs(out).max())  # headroom
    return out

if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--preset", default="calm", choices=PRESETS)
    p.add_argument("--duration", type=float, default=72)
    p.add_argument("--seed", type=int, default=7)
    p.add_argument("--out", default="outputs/music/score.wav")
    a = p.parse_args()
    t = time.time()
    audio = render(a.preset, a.duration, a.seed)
    with wave.open(a.out, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((audio * 32767).astype("<i2").tobytes())
    print(json.dumps({"stage": "music", "model": "numpy-synth", "preset": a.preset,
                      "seed": a.seed, "duration": a.duration,
                      "latency_s": round(time.time() - t, 2), "cost_usd": 0.0}))
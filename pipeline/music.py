"""Stage: music.

Your real score is made with ACE-Step on Kaggle/Colab (open weights, free GPU) and
saved as outputs/music/score.wav. Until that file exists, this stage writes a
quiet placeholder drone (outputs/music/placeholder.wav) so the pipeline and the
radio cut still run end to end. Assembly uses score.wav when present.
"""
import time

from pipeline.common import OUT, is_cached, load_storyboard, log_run, run, sha, write_meta

DRONE = ("0.10*sin(2*PI*110*t)+0.07*sin(2*PI*164.8*t)+0.05*sin(2*PI*220*t)"
         "*(0.6+0.4*sin(2*PI*0.15*t))")


def main():
    sb = load_storyboard()
    folder = OUT / "music"
    folder.mkdir(parents=True, exist_ok=True)
    score = folder / "score.wav"
    if score.exists():
        print("[music] using your chosen score: outputs/music/score.wav")
        return
    out = folder / "placeholder.wav"
    seconds = max(c["duration_seconds"] for c in sb["music_cues"]) + 60
    key = sha({"drone": DRONE, "seconds": seconds})
    if is_cached(out, key):
        print("[music] placeholder: cache hit")
        return
    print("[music] no score.wav yet: writing a placeholder drone (replace it with ACE-Step)")
    t0 = time.time()
    run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i",
         f"aevalsrc='{DRONE}':d={seconds}:s=44100", "-af", "lowpass=f=900,volume=0.9",
         "-ac", "2", out])
    write_meta(out, key)
    log_run("music", "ffmpeg-placeholder-drone", {"seconds": seconds}, time.time() - t0)


if __name__ == "__main__":
    main()

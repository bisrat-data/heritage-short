"""Stage: moving shots.

Default engine 'kenburns': a slow pan/zoom over the keyframe, made with FFmpeg
(free, instant, fully repeatable). A shot marked "motion_engine": "wan" uses a clip
you generated on Kaggle and saved as outputs/wan/<shot_id>.mp4; if that file is
missing the shot falls back to Ken Burns, so the film can always be finished.

Each shot is made twice: vertical 1080x1920 (v) and horizontal 1920x1080 (h).
Shot length = narration length + lead-in + tail (narration sets the timing).
"""
import argparse
import time

from pipeline.common import (OUT, duration, file_sha, is_cached, load_storyboard, log_run,
                             read_meta, run, sha, write_meta)

SIZES = {"v": (1080, 1920), "h": (1920, 1080)}


def shot_seconds(sb, shot):
    p = sb["config"]["pacing"]
    narr = read_meta(OUT / "narration" / f"{shot['id']}.wav")["duration"]
    return max(p["min_shot_seconds"], round(narr + p["lead_in_seconds"] + p["tail_seconds"], 2))


def zoompan(camera, frames):
    n = frames
    centre_x, centre_y = "(iw-iw/zoom)/2", "(ih-ih/zoom)/2"
    if camera == "push_in":
        return f"z='1+0.12*on/{n}':x='{centre_x}':y='{centre_y}'"
    if camera == "pull_back":
        return f"z='1.12-0.12*on/{n}':x='{centre_x}':y='{centre_y}'"
    if camera == "pan_left":
        return f"z='1.12':x='(iw-iw/zoom)*(1-on/{n})':y='{centre_y}'"
    if camera == "pan_right":
        return f"z='1.12':x='(iw-iw/zoom)*on/{n}':y='{centre_y}'"
    return f"z='1.0':x='{centre_x}':y='{centre_y}'"


def kenburns(image, out, aspect, camera, seconds, fps):
    w, h = SIZES[aspect]
    frames = int(round(seconds * fps))
    crop = "crop=w=ih*9/16:h=ih" if aspect == "v" else "crop=w=iw:h=iw*9/16"
    big = f"scale={int(w * 1.5)}:{int(h * 1.5)}"
    fade = f"fade=t=in:st=0:d=0.4,fade=t=out:st={seconds - 0.4}:d=0.4"
    vf = (f"{crop},{big},zoompan={zoompan(camera, frames)}:d={frames}:s={w}x{h}:fps={fps},"
          f"{fade},format=yuv420p")
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", image, "-vf", vf, "-frames:v", frames,
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-r", fps, out])


def wan_clip(src, out, aspect, seconds, fps):
    """Fit a pre-generated Wan clip to the target size and length."""
    w, h = SIZES[aspect]
    vf = (f"scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},"
          f"tpad=stop_mode=clone:stop_duration={seconds},format=yuv420p")
    run(["ffmpeg", "-y", "-loglevel", "error", "-i", src, "-vf", vf, "-t", seconds,
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-r", fps, "-an", out])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", help="regenerate just this shot id")
    args = ap.parse_args()
    sb = load_storyboard()
    fps = sb["config"]["fps"]
    for shot in sb["shots"]:
        if args.only and shot["id"] != args.only:
            continue
        image = OUT / "keyframes" / f"{shot['id']}.jpg"
        seconds = shot_seconds(sb, shot)
        wan = OUT / "wan" / f"{shot['id']}.mp4"
        engine = "wan" if (shot["motion_engine"] == "wan" and wan.exists()) else "kenburns"
        if shot["motion_engine"] == "wan" and engine == "kenburns":
            print(f"[shots] {shot['id']}: Wan clip missing, falling back to Ken Burns")
        for aspect in SIZES:
            out = OUT / "shots" / aspect / f"{shot['id']}.mp4"
            out.parent.mkdir(parents=True, exist_ok=True)
            src = wan if engine == "wan" else image
            key = sha({"src": file_sha(src), "engine": engine, "camera": shot["camera"],
                       "seconds": seconds, "aspect": aspect, "fps": fps})
            if is_cached(out, key):
                print(f"[shots] {shot['id']} {aspect}: cache hit")
                continue
            print(f"[shots] {shot['id']} {aspect}: rendering {seconds:.1f}s ({engine}) ...")
            t0 = time.time()
            if engine == "wan":
                wan_clip(src, out, aspect, seconds, fps)
            else:
                kenburns(src, out, aspect, shot["camera"], seconds, fps)
            latency = time.time() - t0
            write_meta(out, key, seconds=seconds, engine=engine)
            log_run("shots", f"ffmpeg-{engine}", {"shot": shot["id"], "aspect": aspect,
                    "camera": shot["camera"], "seconds": seconds}, latency)


if __name__ == "__main__":
    main()

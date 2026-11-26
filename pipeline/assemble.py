"""Stage: assembly (FFmpeg only, deterministic).

Builds, from the storyboard and the earlier stages' outputs:
  * the film in both shapes: outputs/film_vertical.mp4 (9:16), outputs/film_horizontal.mp4 (16:9)
  * English subtitles burned in (also saved as outputs/subtitles_en.srt)
  * music ducked under the narration (sidechain compression), loudness about -14 LUFS
  * an end card that says the film was made with AI
Use --radio for the radio cut: narration over placeholder music on a black screen.
"""
import argparse
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from pipeline.common import OUT, duration, is_mock, load_storyboard, read_meta, run

SIZES = {"v": (1080, 1920), "h": (1920, 1080)}
NAMES = {"v": "film_vertical.mp4", "h": "film_horizontal.mp4"}
# Subtitle size is in libass script units (288 tall); MarginV keeps text inside the safe area.
SUB_STYLE = {
    "v": "FontName=DejaVu Sans,FontSize=9,Bold=1,Outline=2,Shadow=0,Alignment=2,MarginV=48,MarginL=25,MarginR=25",
    "h": "FontName=DejaVu Sans,FontSize=11,Bold=1,Outline=2,Shadow=0,Alignment=2,MarginV=16,MarginL=40,MarginR=40",
}
WORK = OUT / "work"


def srt_time(t):
    ms = int(round(t * 1000))
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def build_timeline(sb):
    lead = sb["config"]["pacing"]["lead_in_seconds"]
    items, t = [], 0.0
    for shot in sb["shots"]:
        clip = OUT / "shots" / "v" / f"{shot['id']}.mp4"
        narr = OUT / "narration" / f"{shot['id']}.wav"
        if not clip.exists() or not narr.exists():
            raise SystemExit(f"Missing output for {shot['id']}: run the earlier stages first (make film).")
        dur = duration(clip)
        items.append({"id": shot["id"], "start": t, "dur": dur, "narr": narr,
                      "narr_start": t + lead, "narr_dur": read_meta(narr)["duration"],
                      "text": shot["subtitle_en"]})
        t += dur
    return items, t


def write_srt(items):
    lines = []
    for i, it in enumerate(items, 1):
        lines += [str(i), f"{srt_time(it['narr_start'])} --> {srt_time(it['narr_start'] + it['narr_dur'] + 0.3)}",
                  it["text"], ""]
    path = OUT / "subtitles_en.srt"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path


def music_file():
    score = OUT / "music" / "score.wav"
    return score if score.exists() else OUT / "music" / "placeholder.wav"


def mix_audio(parts, music, total, out_wav):
    """parts = [(wav_path, start_seconds)]. Narration on top, music ducked under it."""
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-stream_loop", "-1", "-t", f"{total}", "-i", music]
    for wav, _ in parts:
        cmd += ["-i", wav]
    fmt = "aformat=sample_rates=44100:channel_layouts=stereo"
    f = [f"[0:a]{fmt},volume=0.8[mus]"]
    labels = []
    for i, (_, start) in enumerate(parts, 1):
        f.append(f"[{i}:a]{fmt},adelay={int(start * 1000)}:all=1[n{i}]")
        labels.append(f"[n{i}]")
    if len(labels) == 1:
        f.append(f"{labels[0]}anull[narr]")
    else:
        f.append(f"{''.join(labels)}amix=inputs={len(labels)}:normalize=0[narr]")
    f += ["[narr]asplit=2[nsc][nmix]",
          "[mus][nsc]sidechaincompress=threshold=0.02:ratio=6:attack=300:release=1500[duck]",
          "[duck][nmix]amix=inputs=2:normalize=0:duration=longest[mix]",
          f"[mix]afade=t=out:st={max(total - 2, 0)}:d=2,loudnorm=I=-14:TP=-1:LRA=11[out]"]
    cmd += ["-filter_complex", ";".join(f), "-map", "[out]", "-t", f"{total}", "-ar", "44100", out_wav]
    run(cmd)


def end_card(sb, aspect, out):
    w, h = SIZES[aspect]
    img = Image.new("RGB", (w, h), (28, 20, 16))
    d = ImageDraw.Draw(img)
    size = int(h * 0.034) if aspect == "v" else int(h * 0.06)
    font = None
    for path in ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
                 "C:/Windows/Fonts/arialbd.ttf", "C:/Windows/Fonts/arial.ttf",
                 "/System/Library/Fonts/Helvetica.ttc"):
        try:
            font = ImageFont.truetype(path, size)
            break
        except OSError:
            continue
    if font is None:
        font = ImageFont.load_default(size=size)
    lines = sb["config"]["end_card"]["lines"]
    y = h // 2 - (len(lines) - 1) * size
    for line in lines:
        d.text((w // 2, y), line, fill=(245, 232, 210), anchor="mm", font=font)
        y += int(size * 2)
    png = WORK / f"endcard_{aspect}.png"
    img.save(png)
    secs = sb["config"]["end_card"]["seconds"]
    fps = sb["config"]["fps"]
    vf = f"fade=t=in:st=0:d=0.5,fade=t=out:st={secs - 0.5}:d=0.5,format=yuv420p"
    run(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-framerate", fps, "-t", secs, "-i", png,
         "-vf", vf, "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-r", fps, out])

    

def concat(files, out):
    lst = WORK / (out.stem + "_list.txt")
    lst.write_text("".join(f"file '{Path(f).resolve()}'\n" for f in files), encoding="utf-8")
    run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", out])


def build_film(sb):
    items, total = build_timeline(sb)
    srt = write_srt(items)
    card_secs = sb["config"]["end_card"]["seconds"]
    parts = [(it["narr"], it["narr_start"]) for it in items]
    mix = WORK / "mix.wav"
    mix_audio(parts, music_file(), total + card_secs, mix)
    for aspect in SIZES:
        nosub = WORK / f"{aspect}_nosub.mp4"
        sub = WORK / f"{aspect}_sub.mp4"
        card = WORK / f"{aspect}_card.mp4"
        full = WORK / f"{aspect}_full.mp4"
        concat([OUT / "shots" / aspect / f"{it['id']}.mp4" for it in items], nosub)
        vf = f"subtitles=outputs/subtitles_en.srt:force_style='{SUB_STYLE[aspect]}'"
        run(["ffmpeg", "-y", "-loglevel", "error", "-i", nosub, "-vf", vf, "-c:v", "libx264",
             "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-r", sb["config"]["fps"], sub])
        end_card(sb, aspect, card)
        run(["ffmpeg", "-y", "-loglevel", "error", "-i", sub, "-i", card, "-filter_complex",
             "[0:v][1:v]concat=n=2:v=1:a=0[v]", "-map", "[v]", "-c:v", "libx264",
             "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", full])
        final = OUT / NAMES[aspect]
        run(["ffmpeg", "-y", "-loglevel", "error", "-i", full, "-i", mix, "-c:v", "copy",
             "-af", "apad", "-c:a", "aac", "-b:a", "192k", "-t", f"{total + card_secs}",
             "-movflags", "+faststart", final])
        print(f"[assemble] {final.name}: {duration(final):.1f}s")
    print(f"[assemble] subtitles: {srt.name}")


def build_radio(sb):
    gap, t, parts = 1.2, 0.5, []
    for shot in sb["shots"]:
        narr = OUT / "narration" / f"{shot['id']}.wav"
        parts.append((narr, t))
        t += read_meta(narr)["duration"] + gap
    total = round(t + 1.0, 2)
    mix = WORK / "radio_mix.wav"
    mix_audio(parts, music_file(), total, mix)
    final = OUT / "radio_cut.mp4"
    run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", f"color=c=black:s=720x1280:r=25:d={total}",
         "-i", mix, "-c:v", "libx264", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-c:a", "aac",
         "-b:a", "160k", "-shortest", final])
    print(f"[assemble] radio cut: {final.name}, {duration(final):.1f}s (placeholder music: {music_file().name})")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--radio", action="store_true", help="narration over placeholder music on black")
    args = ap.parse_args()
    sb = load_storyboard()
    WORK.mkdir(parents=True, exist_ok=True)
    if args.radio:
        build_radio(sb)
    else:
        build_film(sb)


if __name__ == "__main__":
    main()
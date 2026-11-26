"""Stage: narration. One WAV file per shot, made from storyboard narration_am.

Cache: a shot's audio is only regenerated when its text, voice, style, model or
provider changes. Run one shot only:  python -m pipeline.narration --only shot_03
"""
import argparse
import base64
import time

import requests

from pipeline.common import (OUT, duration, is_cached, is_mock, load_storyboard, log_run,
                             need_env, retry, run, sha, write_meta)

GEMINI_URL = "https://generativelanguage.googleapis.com/v1beta/interactions"


def gemini_tts(text, cfg, api_key):
    """Gemini 3.8 TTS through the Interactions API (the text is read verbatim)."""
    content = {"type": "text", "text": text}
    if cfg["style"]:
        content["annotations"] = [{"type": "speech_metadata", "style": cfg["style"]}]
    payload = {
        "model": cfg["model"],
        "input": [{"type": "user_input", "content": [content]}],
        "response_format": {"type": "audio"},
        "generation_config": {"speech_config": [{"voice": cfg["voice"]}]},
    }

    def call():
        r = requests.post(GEMINI_URL, json=payload, timeout=180,
                          headers={"x-goog-api-key": api_key, "Content-Type": "application/json"})
        r.raise_for_status()
        return r.json()

    data = retry(call, label="gemini tts")
    audio = None
    for step in data.get("steps", []):
        if step.get("type") == "model_output":
            for block in step.get("content", []):
                if block.get("type") == "audio":
                    audio = block.get("data")      # keep the LAST audio block
    if not audio:
        raise RuntimeError(f"No audio in the response: {str(data)[:300]}")
    return base64.b64decode(audio)                 # unary replies are WAV with a header


def addis_tts(text, cfg):
    raise NotImplementedError(
        "Addis AI is not wired in yet. Paste its API documentation (URL, headers, request "
        "and response format) and add the call here. Until then use provider 'gemini'.")


def mock_tts(text, out_path):
    """Placeholder: a quiet tone whose length follows the text length."""
    seconds = max(2.0, round(0.085 * len(text), 2))
    run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i",
         f"sine=frequency=220:sample_rate=24000:duration={seconds}",
         "-af", "volume=0.15", "-ac", "1", out_path])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", help="regenerate just this shot id, e.g. shot_03")
    args = ap.parse_args()
    sb = load_storyboard()
    cfg = sb["config"]["narration"]
    folder = OUT / "narration"
    folder.mkdir(parents=True, exist_ok=True)
    api_key = None if is_mock() or cfg["provider"] != "gemini" else need_env("GEMINI_API_KEY")

    for shot in sb["shots"]:
        if args.only and shot["id"] != args.only:
            continue
        out = folder / f"{shot['id']}.wav"
        key = sha({"text": shot["narration"], **cfg, "mock": is_mock()})
        if is_cached(out, key):
            print(f"[narration] {shot['id']}: cache hit")
            continue
        print(f"[narration] {shot['id']}: generating ...")
        t0 = time.time()
        if is_mock():
            mock_tts(shot["narration"], out)
        elif cfg["provider"] == "gemini":
            out.write_bytes(gemini_tts(shot["narration"], cfg, api_key))
        else:
            out.write_bytes(addis_tts(shot["narration"], cfg))
        latency = time.time() - t0
        dur = duration(out)
        write_meta(out, key, duration=dur)
        log_run("narration", "mock-sine" if is_mock() else cfg["model"],
                {"shot": shot["id"], "chars": len(shot["narration"]), "voice": cfg["voice"],
                 "style": cfg["style"], "provider": cfg["provider"]},
                latency, audio_seconds=round(dur, 2))
        print(f"  done in {latency:.1f}s, audio {dur:.1f}s")
        time.sleep(1 if not is_mock() else 0)   # be gentle with free-tier rate limits


if __name__ == "__main__":
    main()

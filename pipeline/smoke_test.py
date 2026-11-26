"""Smoke test: call every provider ONCE and log latency to runs.jsonl.

Run this first. It tells you early which accounts and keys work.
  python -m pipeline.smoke_test
Kaggle (GPU notebook) cannot be tested from here: open a notebook yourself and
check that the GPU shows up.
"""
import base64
import os
import shutil
import time

import requests

from pipeline.common import log_run, retry


def check(name, fn):
    t0 = time.time()
    try:
        info = fn()
        dt = time.time() - t0
        print(f"PASS  {name}: {info} ({dt:.1f}s)")
        log_run("smoke", name, {}, dt)
    except Exception as exc:  # noqa: BLE001
        dt = time.time() - t0
        print(f"FAIL  {name}: {exc}")
        log_run("smoke", name, {}, dt, status=f"error: {str(exc)[:200]}")


def ffmpeg_ok():
    for tool in ("ffmpeg", "ffprobe"):
        if not shutil.which(tool):
            raise RuntimeError(f"{tool} not found on PATH")
    return "ffmpeg and ffprobe found"


def gemini_ok():
    key = os.environ.get("GEMINI_API_KEY")
    if not key:
        raise RuntimeError("GEMINI_API_KEY missing in .env")
    payload = {"model": "gemini-3.8-flash-tts",
               "input": [{"type": "user_input", "content": [{"type": "text", "text": "Hello, this is a test."}]}],
               "response_format": {"type": "audio"},
               "generation_config": {"speech_config": [{"voice": "Kore"}]}}

    def call():
        r = requests.post("https://generativelanguage.googleapis.com/v1beta/interactions", json=payload,
                          headers={"x-goog-api-key": key}, timeout=120)
        r.raise_for_status()
        return r.json()

    data = retry(call, tries=2, label="gemini smoke")
    ok = any(b.get("type") == "audio" for s in data.get("steps", []) for b in s.get("content", []))
    if not ok:
        raise RuntimeError("reply had no audio block")
    return "test sentence spoken"


def cloudflare_ok():
    acct, tok = os.environ.get("CLOUDFLARE_ACCOUNT_ID"), os.environ.get("CLOUDFLARE_API_TOKEN")
    if not (acct and tok):
        raise RuntimeError("CLOUDFLARE_ACCOUNT_ID / CLOUDFLARE_API_TOKEN missing in .env")
    url = f"https://api.cloudflare.com/client/v4/accounts/{acct}/ai/run/@cf/black-forest-labs/flux-1-schnell"

    def call():
        r = requests.post(url, headers={"Authorization": f"Bearer {tok}"},
                          json={"prompt": "a small green hill, hand-painted", "steps": 4}, timeout=120)
        r.raise_for_status()
        return r.json()

    data = retry(call, tries=2, label="cloudflare smoke")
    size = len(base64.b64decode(data["result"]["image"]))
    return f"image received ({size // 1024} KB)"


if __name__ == "__main__":
    check("ffmpeg", ffmpeg_ok)
    check("gemini-3.8-flash-tts", gemini_ok)
    check("cloudflare-flux-1-schnell", cloudflare_ok)

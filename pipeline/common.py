"""Shared helpers: paths, storyboard loading, caching, retries, logging.

Every stage script imports this file. Keeping these helpers in one place means
every stage logs and caches in exactly the same way.
"""
import hashlib
import json
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "outputs"
RUNS = ROOT / "runs.jsonl"
STORYBOARD = ROOT / "storyboard.json"
SCHEMA = ROOT / "schema" / "storyboard.schema.json"


def load_env():
    """Read KEY=VALUE lines from .env into os.environ (secrets stay out of git)."""
    env_file = ROOT / ".env"
    if env_file.exists():
        for line in env_file.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                key, value = line.split("=", 1)
                os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


load_env()


def is_mock():
    """MOCK=1 makes every model stage produce a cheap placeholder (no API keys needed)."""
    return os.environ.get("MOCK") == "1"


def need_env(name):
    value = os.environ.get(name)
    if not value:
        sys.exit(f"Missing {name}. Put it in your .env file (see .env.example).")
    return value


def load_storyboard(validate=True):
    sb = json.loads(STORYBOARD.read_text(encoding="utf-8"))
    if validate:
        from pipeline.validate import validate_storyboard
        errors = validate_storyboard(sb)
        if errors:
            print("storyboard.json is not valid:")
            for e in errors:
                print("  -", e)
            sys.exit(1)
    return sb


def sha(obj):
    """Short fingerprint of any JSON-able value. Same inputs -> same fingerprint."""
    data = json.dumps(obj, sort_keys=True, ensure_ascii=False).encode("utf-8")
    return hashlib.sha256(data).hexdigest()[:16]


def file_sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()[:16]


def meta_path(out_path):
    return Path(str(out_path) + ".meta.json")


def is_cached(out_path, key):
    """True if the output exists AND was made from exactly these inputs."""
    out_path = Path(out_path)
    mp = meta_path(out_path)
    if not (out_path.exists() and mp.exists()):
        return False
    try:
        return json.loads(mp.read_text())["key"] == key
    except Exception:
        return False


def write_meta(out_path, key, **extra):
    meta_path(out_path).write_text(json.dumps({"key": key, **extra}, indent=2), encoding="utf-8")


def read_meta(out_path):
    return json.loads(meta_path(out_path).read_text())


def log_run(stage, model, params, latency_s, status="ok", seed=None, cost_usd=None, **extra):
    """Append ONE line to runs.jsonl for every model call (the assignment requires this)."""
    line = {
        "ts": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
        "stage": stage,
        "model": model,
        "params": params,
        "seed": seed,
        "latency_s": round(latency_s, 3),
        "cost_usd": cost_usd,
        "status": status,
        "mock": is_mock(),
        **extra,
    }
    with open(RUNS, "a", encoding="utf-8") as f:
        f.write(json.dumps(line, ensure_ascii=False) + "\n")


def retry(fn, tries=4, base_delay=3.0, label="call"):
    """Call fn(); if it fails, wait and try again (waits get longer each time).

    Free tiers often answer 429 (too many requests) or 5xx (server busy), so a
    short wait usually fixes it. Client mistakes (400, 401, 403) are not retried.
    """
    last = None
    for attempt in range(1, tries + 1):
        try:
            return fn()
        except Exception as exc:  # noqa: BLE001
            last = exc
            status = getattr(getattr(exc, "response", None), "status_code", None)
            if status is not None and status < 500 and status != 429:
                raise
            if attempt == tries:
                break
            wait = base_delay * (2 ** (attempt - 1))
            print(f"  {label} failed ({exc}); retry {attempt}/{tries - 1} in {wait:.0f}s")
            time.sleep(wait)
    raise last


def run(cmd, quiet=True):
    """Run a command (list of strings). Show ffmpeg's error text if it fails."""
    res = subprocess.run([str(c) for c in cmd], capture_output=True, text=True, cwd=ROOT)
    if res.returncode != 0:
        print("COMMAND FAILED:", " ".join(str(c) for c in cmd))
        print(res.stderr[-1500:])
        sys.exit(1)
    return res.stdout


def duration(path):
    out = run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path])
    return float(out.strip())


def shot_ids(sb):
    return [s["id"] for s in sb["shots"]]

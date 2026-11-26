"""Summarise runs.jsonl per stage (calls, total and average latency, audio seconds).
Paste the table into COSTS.md.   python -m pipeline.costs_report
"""
import json
from collections import defaultdict

from pipeline.common import RUNS

rows = defaultdict(lambda: {"calls": 0, "secs": 0.0, "audio": 0.0, "errors": 0})
for line in RUNS.read_text(encoding="utf-8").splitlines() if RUNS.exists() else []:
    r = json.loads(line)
    if r.get("mock"):
        continue                                   # placeholder runs are not real measurements
    s = rows[r["stage"]]
    s["calls"] += 1
    s["secs"] += r["latency_s"]
    s["audio"] += r.get("audio_seconds", 0) or 0
    s["errors"] += 0 if r["status"] == "ok" else 1
print("| Stage | Calls | Errors | Total latency (s) | Average (s) | Audio made (s) |")
print("|---|---|---|---|---|---|")
for stage, s in rows.items():
    print(f"| {stage} | {s['calls']} | {s['errors']} | {s['secs']:.1f} | {s['secs'] / s['calls']:.1f} | {s['audio']:.1f} |")

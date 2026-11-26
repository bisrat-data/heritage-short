"""Run the whole pipeline with one command:  make film   (or: python -m pipeline.run_all)

Order: validate -> narration -> keyframes -> shots -> music -> assemble.
Each stage skips work whose inputs have not changed (see ARCHITECTURE.md).
  --radio-only  : only the radio cut (validate -> narration -> music -> assemble --radio)
  --mock        : placeholder outputs, no API keys needed (tests the plumbing)
"""
import argparse
import os
import subprocess
import sys
import time

from pipeline.common import ROOT


def stage(name, *args):
    print(f"\n=== {name} ===")
    t0 = time.time()
    res = subprocess.run([sys.executable, "-m", f"pipeline.{name}", *args], cwd=ROOT)
    if res.returncode != 0:
        sys.exit(f"Stage '{name}' failed. Fix it, then run again: finished stages are cached.")
    print(f"--- {name} finished in {time.time() - t0:.1f}s")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--radio-only", action="store_true")
    ap.add_argument("--mock", action="store_true")
    args = ap.parse_args()
    if args.mock:
        os.environ["MOCK"] = "1"
    stage("validate")
    stage("narration")
    if args.radio_only:
        stage("music")
        stage("assemble", "--radio")
        return
    stage("keyframes")
    stage("shots")
    stage("music")
    stage("assemble")
    print("\nDone. Your film: outputs/film_vertical.mp4 and outputs/film_horizontal.mp4")


if __name__ == "__main__":
    main()

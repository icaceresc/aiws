"""Turn-end latency of aiews_hook.py stop with the live loop off and on. Run from the repo root.

Usage: python -B evals/aiews-09400/s3-live-loop/bench_stop.py --work DIR [--runs N]
Cases: a repository without registered controls; a registry repository with an uncommitted change checked for the
first time (a new change each run, so never cached); the same change again (cached). Continuity and memory are off,
so the numbers isolate guard + live loop. Writes DIR/bench.json.
"""
from __future__ import annotations

import argparse
import json
import os
import statistics
import subprocess
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from run_live import fixture, git  # noqa: E402

HOOK = REPO / "deployment" / "continuity" / "aiews-continuity" / "hooks" / "aiews_hook.py"


def stop(cwd: Path, live: bool) -> float:
    env = dict(os.environ, AIEWS_MEMORY="off", AIEWS_CONTINUITY="off")
    if not live:
        env["AIEWS_LIVE_LOOP"] = "off"
    started = time.perf_counter()
    subprocess.run([sys.executable, "-B", str(HOOK), "stop", "--runtime", "claude"],
                   input=json.dumps({"session_id": "bench", "cwd": str(cwd)}).encode(), capture_output=True, env=env,
                   timeout=60)
    return (time.perf_counter() - started) * 1000


def stats(values: list[float]) -> dict:
    values = sorted(values)
    return {"p50_ms": round(statistics.median(values)), "max_ms": round(values[-1]), "n": len(values)}


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--work", required=True)
    parser.add_argument("--runs", type=int, default=8)
    args = parser.parse_args(argv)
    work = Path(args.work).resolve()
    work.mkdir(parents=True)
    plain = work / "plain"
    plain.mkdir()
    git(plain, "init", "-q")
    registry = work / "registry"
    fixture(registry)
    out = {}
    for live in (False, True):
        arm = "on" if live else "off"
        out[f"plain_{arm}"] = stats([stop(plain, live) for _ in range(args.runs)])
        first, again = [], []
        for i in range(args.runs):
            (registry / "src" / "note.py").write_text(f"NOTE = {i}{arm!r}\n", encoding="utf-8")
            first.append(stop(registry, live))
            again.append(stop(registry, live))
        out[f"registry_first_{arm}"] = stats(first)
        out[f"registry_cached_{arm}"] = stats(again)
    (work / "bench.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(out, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

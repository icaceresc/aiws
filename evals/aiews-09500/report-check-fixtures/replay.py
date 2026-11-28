"""Replay the pilot's worker reports through the report check of v0.9.400 and of this checkout.

Run from a clone of icaceresc/aie-ws that has the tag v0.9.400 and the pilot commits (fetched):
  python -B evals/aiews-09500/report-check-fixtures/replay.py
Read-only for the repository: the 0.9.400 script is read with `git show` into a new folder under scratch/, and the
guard-event window reads an empty AIEWS_HOME there, so the result depends only on the prose and the claims.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
SCRIPT = "deployment/continuity/aiews-continuity/hooks/aiews_report.py"
BASE = "2a34a14"  # release/0.9.500 when the pilot's reports were checked
CASES = [  # (case, head the report was checked against, extra arguments)
    ("c1-first-report.txt (prose only)", "51da768", ["--report", str(HERE / "c1-first-report.txt")]),
    ("c2-first-report.txt (prose only)", "ce6c8f1", ["--report", str(HERE / "c2-first-report.txt")]),
    ("c2-cycle1-report.txt (prose only)", "35b00be", ["--report", str(HERE / "c2-cycle1-report.txt")]),
    ("valid reference: --commits 35b00be", "35b00be",
     ["--commits", "35b00be", "--report", str(HERE / "c2-cycle1-report.txt")]),
    ("explicit false claim: --commits deadbeefdeadbeef", "51da768",
     ["--commits", "deadbeefdeadbeef", "--report", str(HERE / "c1-first-report.txt")]),
    ("prose calls an unknown id a commit: \"Merged as 1234abc.\"", "35b00be", ["--body", "Merged as 1234abc."]),
]


def run(script: Path, head: str, extra: list[str], home: Path) -> str:
    out = home / "result.json"
    env = dict(os.environ, AIEWS_HOME=str(home))
    done = subprocess.run([sys.executable, "-B", str(script), "check", "--repo", str(ROOT), "--base", BASE, "--head",
                           head, *extra, "--json", str(out)], capture_output=True, text=True, env=env, timeout=300)
    if done.returncode == 2:
        return "ERROR: " + done.stdout.strip()
    result = json.loads(out.read_text(encoding="utf-8"))
    return result["verdict"] + "".join(f"; {f['level']} {f['claim']}" for f in result["findings"])


def main() -> int:
    scratch = ROOT / "scratch"
    scratch.mkdir(exist_ok=True)
    work = Path(tempfile.mkdtemp(prefix="tmp-replay-", dir=scratch))
    baseline = work / "aiews_report_v0.9.400.py"
    baseline.write_bytes(subprocess.run(["git", "-C", str(ROOT), "show", f"v0.9.400:{SCRIPT}"], capture_output=True,
                                        check=True).stdout)
    home = work / "home"
    home.mkdir()
    print("| Case | v0.9.400 | candidate |\n|---|---|---|")
    for case, head, extra in CASES:
        print(f"| {case} | {run(baseline, head, extra, home)} | {run(ROOT / SCRIPT, head, extra, home)} |")
    print(f"\nWork folder: {work}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

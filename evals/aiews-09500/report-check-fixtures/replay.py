"""Replay the pilot's worker reports through the report check of v0.9.400 and of this checkout.

Run from a clone of icaceresc/aie-ws that has the tag v0.9.400 and the pilot commits (fetched):
  python -B evals/aiews-09500/report-check-fixtures/replay.py
Read-only for the repository: the 0.9.400 script is read with `git show` into a new folder under scratch/, and the
guard-event window reads an empty AIEWS_HOME there, so the result depends only on the prose and the claims.
Exit 0 when every run gave a verdict; 1 when any gave none (missing tag or commits, usage error).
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
    ("Markdown label: \"**Commit:** `1234abc`\"", "35b00be", ["--body", "**Commit:** `1234abc`"]),
]


def run(script: Path, head: str, extra: list[str], home: Path, out: Path) -> str:
    """One check, its result in a JSON file of its own; anything but a verdict (exit 0, 1 or 3 with JSON) is ERROR."""
    env = dict(os.environ, AIEWS_HOME=str(home))
    done = subprocess.run([sys.executable, "-B", str(script), "check", "--repo", str(ROOT), "--base", BASE, "--head",
                           head, *extra, "--json", str(out)], capture_output=True, text=True, env=env, timeout=300)
    if done.returncode not in (0, 1, 3) or not out.is_file():
        return f"ERROR (exit {done.returncode}): " + (done.stdout.strip() or done.stderr.strip())[:200]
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
    errors = 0
    for number, (case, head, extra) in enumerate(CASES):
        cells = [run(script, head, extra, home, work / f"result-{number}-{side}.json")
                 for side, script in (("baseline", baseline), ("candidate", ROOT / SCRIPT))]
        errors += sum(cell.startswith("ERROR") for cell in cells)
        print(f"| {case} | {cells[0]} | {cells[1]} |")
    print(f"\nWork folder: {work}")
    if errors:
        print(f"{errors} run(s) gave no verdict: fetch the tag v0.9.400 and the pilot commits (git fetch origin --tags;"
              " the commits are in release/0.9.500), then run again")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())

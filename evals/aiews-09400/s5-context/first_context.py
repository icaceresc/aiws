"""First-call context of a real Claude Code session with the plugin before and after step 5. Run from the repo root.

Usage: python -B evals/aiews-09400/s5-context/first_context.py --before PLUGIN_DIR --work DIR [--runs N]
Starts headless sessions (`claude -p "Reply with OK."`, Haiku) in this repository (it has an active plan), loading
the aiews-continuity plugin from PLUGIN_DIR (before) and from this checkout (after) with `--plugin-dir`. Agent Memory
reads a copy of the workstation store under DIR (the live store is never written). Real ORCA_* variables are removed.
Measures each session's first-call context with tools/token_meter.py; writes DIR/first-context.json.
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "tools"))
import token_meter as tm  # noqa: E402

AFTER = REPO / "deployment" / "continuity" / "aiews-continuity"


def session(plugin: Path, home: Path) -> str:
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("ORCA_")}
    env["AIEWS_HOME"] = str(home)
    done = subprocess.run(["claude", "-p", "Reply with OK.", "--plugin-dir", str(plugin), "--model", "haiku",
                           "--output-format", "json", "--max-budget-usd", "0.5"], cwd=REPO, env=env,
                          capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=600,
                          stdin=subprocess.DEVNULL)
    return json.loads(done.stdout).get("session_id", "")


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--before", required=True)
    parser.add_argument("--work", required=True)
    parser.add_argument("--runs", type=int, default=2)
    args = parser.parse_args(argv)
    work = Path(args.work).resolve()
    home = work / "home"
    (home / "memory").mkdir(parents=True)
    live = Path.home() / ".aiews" / "memory" / "memory.db"
    if live.is_file():
        shutil.copyfile(live, home / "memory" / "memory.db")  # a copy: the hooks may write their own bookkeeping
    ids = {"before": [], "after": []}
    for _ in range(args.runs):
        ids["before"].append(session(Path(args.before).resolve(), home))
        ids["after"].append(session(AFTER, home))
    sessions = {s.session: s for s in tm.claude_sessions(Path.home() / ".claude" / "projects")}
    out = {arm: [{"session": i[:8], "first_context": sessions[i].first_context if i in sessions else None}
                 for i in v] for arm, v in ids.items()}
    (work / "first-context.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(out))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

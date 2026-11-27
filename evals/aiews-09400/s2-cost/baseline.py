"""Token baseline of this workstation's Claude Code sessions, with tools/token_meter.py. Read-only, offline.

Usage (repository root): python -B evals/aiews-09400/s2-cost/baseline.py [--claude-dir DIR] [--until ISO] --out FILE.json

Writes aggregates only: no message text, and working folders only for this project's own AIEWS work (other projects
appear in totals and distributions, never by path). Groups:
  all          every session with model usage
  by_model     per main model of the session
  orca_tasks   sessions started by an Orca dispatch (task id in the first prompt), grouped per task
  aiews        sessions whose folder is AIEWS work (Orca aie-ws workspaces, the aie-ws checkout, the Upgrader bot)
  first_call   the input context of each session's first main call: the fixed load before any work
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "tools"))
import token_meter as tm  # noqa: E402

AIEWS_FOLDERS = [str(Path.home() / "orca" / "workspaces" / "aie-ws"), "C:/Dev/aie-ws",
                 str(Path.home() / ".orca" / "bots" / "aiews-upgrader")]


def group(sessions: list[tm.Session]) -> dict:
    return tm.summary(sessions, None, True)["all"] if sessions else {"sessions": 0}


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--claude-dir", default=str(Path.home() / ".claude" / "projects"))
    parser.add_argument("--until")
    parser.add_argument("--out", required=True)
    args = parser.parse_args(argv)
    sessions = tm.claude_sessions(Path(args.claude_dir))
    if args.until:
        limit = tm.stamp(args.until, end=True)
        sessions = [s for s in sessions if (s.first or "")[:19] <= limit]
    by_model: dict[str, list[tm.Session]] = {}
    for s in sessions:
        by_model.setdefault(max(s.models, key=s.models.get) if s.models else "", []).append(s)
    tasks: dict[str, list[tm.Session]] = {}
    for s in sessions:
        if s.task:
            tasks.setdefault(s.task, []).append(s)
    per_task = []
    for members in tasks.values():
        u = tm.Usage()
        for s in members:
            u.add(s.total)
        per_task.append(u)
    aiews = [s for s in sessions if any(tm.under(s.cwd, f) for f in AIEWS_FOLDERS)]
    result = {
        "source": "Claude Code transcripts (~/.claude/projects), tools/token_meter.py",
        "window": {"first": min((s.first for s in sessions), default=""), "last": max((s.last for s in sessions),
                                                                                   default="")},
        "sessions": len(sessions),
        "all": group(sessions),
        "by_model": {k or "(none)": group(v) for k, v in sorted(by_model.items())},
        "orca_tasks": {"tasks": len(per_task),
                       "sessions_per_task": tm.distribution([len(v) for v in tasks.values()]),
                       "in_eq_per_task": tm.distribution([u.in_eq for u in per_task]),
                       "output_per_task": tm.distribution([u.output for u in per_task]),
                       "calls_per_task": tm.distribution([u.calls for u in per_task])},
        "aiews": {"all": group(aiews),
                  "sessions": [{"session": s.session[:8], "task": s.task, "first": s.first,
                                "folder": os.path.basename(os.path.normpath(s.cwd)), "calls": s.total.calls,
                                "in_eq": round(s.total.in_eq), "output": s.total.output,
                                "first_context": s.first_context, "subagents": s.subagents}
                               for s in sorted(aiews, key=lambda s: s.first)]},
        "first_call": {k or "(none)": tm.distribution([s.first_context for s in v if s.first_context])
                       for k, v in sorted(by_model.items())},
        "unknown": "Codex, Antigravity and OpenCode sessions: none on this workstation (Codex not installed) or not "
                   "read (Antigravity, OpenCode).",
    }
    Path(args.out).write_text(json.dumps(result, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({k: result[k] for k in ("window", "sessions")}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

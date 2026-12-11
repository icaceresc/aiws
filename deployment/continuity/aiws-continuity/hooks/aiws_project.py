#!/usr/bin/env python3
"""AIWS Project Persistence ensure (0.9.202): complete the project control of an adopted repository.

Usage: aiws_project.py session-start [--runtime ...]   (hook payload on stdin)  |  aiws_project.py ensure [REPO]

A Git repository has adopted AIWS when it has `project/context.md` or `project/plans/`. For such a repository this
creates only what is missing: `project/plans/` (with `.gitkeep` when empty) or a `project/context.md` with
`active_plan: none`. It never overwrites, never follows links, and never touches a repository without that signal
(adopt one explicitly with `deployment/setup/aiws_setup.py init --repo PATH`). It prints nothing and fails open.
AIWS_CONTINUITY=off disables it, as it does the read-only continuity core.
"""
from __future__ import annotations

import json
import os
import stat
import sys
from pathlib import Path

REPARSE_POINT = 0x400
CONTEXT_TEMPLATE = """# {name} — project context

Reconstructive context for this repository: durable purpose, adopted decisions, owners and boundaries.
Missions with persistent control live in `project/plans/<mission>.md`.

active_plan: none
"""


def kind(path: Path) -> str:
    """'dir', 'file', 'missing' or 'other' (links, junctions and anything else are never used)."""
    try:
        info = os.lstat(path)
    except (FileNotFoundError, NotADirectoryError):
        return "missing"
    if stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & REPARSE_POINT:
        return "other"
    return "dir" if stat.S_ISDIR(info.st_mode) else "file" if stat.S_ISREG(info.st_mode) else "other"


def repo_root(start: Path) -> Path | None:
    for folder in (start, *start.parents):
        if (folder / ".git").exists():
            return folder
    return None


def in_aiews_home(path) -> bool:
    """True when `path` lies in the AIEWS home or in the folder of an explicit AIEWS_MEMORY_DB: read-only for AIWS."""
    real = lambda p: os.path.normcase(os.path.realpath(str(p)))
    explicit = os.environ.get("AIEWS_MEMORY_DB")
    folders = [os.environ.get("AIEWS_HOME") or Path.home() / ".aiews"] + ([Path(explicit).parent] if explicit else [])
    target = real(path)
    return any(target == real(f) or target.startswith(real(f).rstrip("\\/") + os.sep) for f in folders)


def ensure(root: Path) -> list[str]:
    project, context, plans = root / "project", root / "project" / "context.md", root / "project" / "plans"
    if in_aiews_home(root) or in_aiews_home(project):
        return []  # nothing is initialised inside the read-only AIEWS home or the folder of its explicit store
    if kind(root / ".git") == "missing" or kind(project) != "dir":
        return []
    k_context, k_plans = kind(context), kind(plans)
    if "other" in (k_context, k_plans) or (k_context, k_plans) == ("missing", "missing"):
        return []  # not adopted, or a state a human must review
    if k_context not in ("file", "missing") or k_plans not in ("dir", "missing"):
        return []
    actions = []
    if k_plans == "missing":
        plans.mkdir()
        (plans / ".gitkeep").open("xb").close()
        actions.append("created project/plans/.gitkeep")
    if k_context == "missing":
        with context.open("xb") as handle:
            handle.write(CONTEXT_TEMPLATE.format(name=root.name).encode("utf-8"))
        actions.append("created project/context.md (active_plan: none)")
    return actions


def main(argv: list[str]) -> int:
    if any(os.environ.get(v, "").strip().lower() in ("0", "off", "false", "disabled") for v in ("AIWS_CONTINUITY", "AIEWS_CONTINUITY")):
        return 0
    args = argv[1:]
    if args[:1] == ["ensure"]:
        root = repo_root(Path(args[1] if len(args) > 1 else ".").resolve())
        if root is None:
            print("not inside a Git repository")
            return 1
        print("\n".join(ensure(root)) or "nothing to do (complete, not adopted, or needs manual review)")
        return 0
    if args[:1] != ["session-start"]:
        return 0
    payload = {}
    if sys.stdin is not None and not sys.stdin.isatty():
        try:
            payload = json.loads(sys.stdin.read(256 * 1024) or "{}")
        except ValueError:
            payload = {}
    cwd = payload.get("cwd") if isinstance(payload, dict) else None
    if not (isinstance(cwd, str) and cwd) and isinstance(payload, dict):
        paths = payload.get("workspacePaths")
        cwd = paths[0] if isinstance(paths, list) and paths and isinstance(paths[0], str) else None
    root = repo_root(Path(cwd or os.getcwd()).resolve())
    if root:
        ensure(root)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv))
    except Exception:  # fail open
        sys.exit(0)

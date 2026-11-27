#!/usr/bin/env python3
"""Token use per session and per task, from what the agents' own CLIs write. Read-only, offline, stdlib only.

Usage (from anywhere; paths default to the user's agent homes):
  python -B tools/token_meter.py sessions [filters] [--json FILE]          one row per session
  python -B tools/token_meter.py tasks    [filters] [--json FILE]          one row per Orca task (or workspace)
  python -B tools/token_meter.py summary  [filters] [--group-by KEY]       totals and p50/p90/max per session
Filters: --since/--until ISO-8601 (UTC), --cwd PATH (that folder and below), --session ID (repeatable),
         --task ID (repeatable), --agent claude|codex, --claude-dir DIR (default ~/.claude/projects),
         --codex-dir DIR (default $CODEX_HOME/sessions or ~/.codex/sessions)
Output never contains message text: only numbers, ids, models, timestamps, branches and working folders
(`--hide-paths` replaces folders and branch names with a short hash). A date alone in --until covers that day.

Sources
  Claude Code: `<projects>/<project>/<session>.jsonl`. Every assistant line carries `message.usage`; a message
    written in several lines (one per content block) repeats the same usage, so each `message.id` counts once.
    Subagents: `<project>/<session>/subagents/agent-*.jsonl` (and older inline lines with `isSidechain`), counted
    in the parent session and reported apart. A resumed or forked session copies its parent's history: each message
    id counts once, in the earliest session. Fields: input_tokens, cache_creation_input_tokens (split into 5 m and
    1 h writes when given), cache_read_input_tokens, output_tokens.
  Codex: `<sessions>/YYYY/MM/DD/rollout-*.jsonl`. The last `token_count` event's `total_token_usage` is the
    session total (input_tokens includes cached_input_tokens; reasoning_output_tokens is part of output_tokens);
    `calls` counts turns there (Codex does not record model requests).
    Read from Codex's documented rollout format; not exercised on the work machine (no Codex there).
  Antigravity and OpenCode: not read (their local formats were not verified); reported as UNKNOWN, never zero.

Task: an Orca worker's first prompt carries `Your task ID is: task_...` and `--dispatch-id ctx_...`; sessions
with the same task id form one task. A session without one is its own task, keyed by its working folder.

Input-equivalent tokens (`in_eq`): one number to compare input cost across sessions with different caching, using
Anthropic's published price multipliers relative to base input: cache write 5 m x1.25, cache write 1 h x2, cache
read x0.1 (uncached input x1). Output is reported apart (its price per token differs by model). For Codex,
cached input x0.1 is used the same way, an approximation. This is not money and not a subscription quota; pass
`--prices FILE` (JSON {"model-prefix": {"input": USD per Mtok, "output": USD per Mtok}}) for a USD estimate.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import statistics
import sys
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path

TASK_ID = re.compile(r"Your task ID is:\s*(task_[0-9a-zA-Z]+)")
DISPATCH_ID = re.compile(r"--dispatch-id\s+(ctx_[0-9a-zA-Z]+)")
MULT = {"input": 1.0, "cache_write_5m": 1.25, "cache_write_1h": 2.0, "cache_read": 0.1}
FIELDS = ("input", "cache_write_5m", "cache_write_1h", "cache_read", "output")


@dataclass
class Usage:
    input: int = 0
    cache_write_5m: int = 0
    cache_write_1h: int = 0
    cache_read: int = 0
    output: int = 0
    calls: int = 0

    def add(self, other: "Usage") -> None:
        for name in (*FIELDS, "calls"):
            setattr(self, name, getattr(self, name) + getattr(other, name))

    @property
    def in_eq(self) -> float:
        return sum(getattr(self, k) * m for k, m in MULT.items())

    @property
    def context(self) -> int:
        """Every input token the model read (cached or not)."""
        return self.input + self.cache_write_5m + self.cache_write_1h + self.cache_read

    def row(self) -> dict:
        return {**{k: getattr(self, k) for k in FIELDS}, "calls": self.calls, "context": self.context,
                "in_eq": round(self.in_eq)}


@dataclass
class Session:
    agent: str
    session: str
    path: str
    cwd: str = ""
    branch: str = ""
    task: str = ""
    dispatch: str = ""
    first: str = ""
    last: str = ""
    models: dict = field(default_factory=dict)
    main: Usage = field(default_factory=Usage)
    sub: Usage = field(default_factory=Usage)
    subagents: int = 0
    first_context: int = 0  # input tokens read by the session's first main call: its fixed load
    first_stamp: str = ""
    records: dict = field(default_factory=dict)  # message id -> (usage, subagent, model, first stamp), until settled

    @property
    def total(self) -> Usage:
        u = Usage()
        u.add(self.main)
        u.add(self.sub)
        return u

    def see(self, stamp: str) -> None:
        if stamp:
            self.first = min(self.first, stamp) if self.first else stamp
            self.last = max(self.last, stamp) if self.last else stamp


def claude_usage(raw: dict) -> Usage:
    split = raw.get("cache_creation") if isinstance(raw.get("cache_creation"), dict) else None
    write = int(raw.get("cache_creation_input_tokens") or 0)
    w1h = int(split.get("ephemeral_1h_input_tokens") or 0) if split else 0
    return Usage(input=int(raw.get("input_tokens") or 0), cache_write_5m=max(0, write - w1h), cache_write_1h=w1h,
                 cache_read=int(raw.get("cache_read_input_tokens") or 0), output=int(raw.get("output_tokens") or 0),
                 calls=1)


def text_of(content) -> str:
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return " ".join(c.get("text", "") for c in content if isinstance(c, dict) and isinstance(c.get("text"), str))
    return ""


def read_claude_file(path: Path, session: Session, sidechain_file: bool) -> None:
    seen: dict[str, tuple[Usage, bool, str]] = {}
    try:
        handle = path.open("r", encoding="utf-8", errors="replace")
    except OSError:
        return
    with handle:
        for line in handle:
            if '"usage"' not in line and '"cwd"' not in line and "task ID" not in line:
                continue
            try:
                event = json.loads(line)
            except ValueError:
                continue
            if not isinstance(event, dict):
                continue
            session.see(event.get("timestamp") or "")
            if not sidechain_file:
                if not session.cwd and isinstance(event.get("cwd"), str):
                    session.cwd = event["cwd"]
                if isinstance(event.get("gitBranch"), str) and event["gitBranch"]:
                    session.branch = event["gitBranch"]
                if event.get("type") == "user" and not session.task:
                    text = text_of((event.get("message") or {}).get("content"))
                    task, dispatch = TASK_ID.search(text), DISPATCH_ID.search(text)
                    if task:
                        session.task = task.group(1)
                    if dispatch:
                        session.dispatch = dispatch.group(1)
            message = event.get("message")
            if event.get("type") != "assistant" or not isinstance(message, dict):
                continue
            usage = message.get("usage")
            model = message.get("model") or ""
            if not isinstance(usage, dict) or model == "<synthetic>":
                continue
            key = message.get("id") or event.get("requestId") or event.get("uuid") or f"{path}:{len(seen)}"
            stamp_ = event.get("timestamp") or ""
            previous = seen.get(key)
            seen[key] = (claude_usage(usage), sidechain_file or bool(event.get("isSidechain")), model,
                         previous[3] if previous else stamp_)
    session.records.update(seen)


def settle(sessions: list[Session]) -> None:
    """Count every message once across all files: a resumed or forked session copies its parent's history, so a
    message id already counted by an earlier session is dropped from the later one."""
    claimed: set[str] = set()
    for session in sorted(sessions, key=lambda s: (s.first or "", s.last or "", s.session)):
        for key, (usage, side, model, stamp_) in sorted(session.records.items(), key=lambda kv: kv[1][3]):
            if key in claimed:
                continue
            claimed.add(key)
            (session.sub if side else session.main).add(usage)
            session.models[model] = session.models.get(model, 0) + usage.calls
            if not side and stamp_ and (not session.first_stamp or stamp_ < session.first_stamp):
                session.first_stamp, session.first_context = stamp_, usage.context
        session.records = {}


def claude_sessions(root: Path) -> list[Session]:
    read = []
    if not root.is_dir():
        return read
    for project in sorted(p for p in root.iterdir() if p.is_dir()):
        for path in sorted(project.glob("*.jsonl")):
            session = Session("claude", path.stem, str(path))
            read_claude_file(path, session, False)
            subs = sorted((project / path.stem / "subagents").glob("*.jsonl"))
            for sub in subs:
                read_claude_file(sub, session, True)
            session.subagents = len(subs)
            read.append(session)
    settle(read)
    return [s for s in read if s.total.calls]


def codex_events(handle):
    """Only the lines the meter uses, so a long rollout is never held whole in memory."""
    for line in handle:
        if '"session_meta"' in line or '"turn_context"' in line or '"token_count"' in line or (
                '"response_item"' in line and "task ID" in line):
            yield line


def codex_sessions(root: Path) -> list[Session]:
    out = []
    if not root.is_dir():
        return out
    for path in sorted(root.rglob("rollout-*.jsonl")):
        session = Session("codex", path.stem, str(path))
        total, turns = None, 0
        try:
            handle = path.open("r", encoding="utf-8", errors="replace")
        except OSError:
            continue
        with handle:
            lines = list(codex_events(handle))
        for line in lines:
            try:
                event = json.loads(line)
            except ValueError:
                continue
            if not isinstance(event, dict):
                continue
            session.see(event.get("timestamp") or "")
            payload = event.get("payload") if isinstance(event.get("payload"), dict) else {}
            kind = event.get("type")
            if kind == "session_meta":
                session.session = str(payload.get("id") or session.session)
                session.cwd = str(payload.get("cwd") or session.cwd)
                git = payload.get("git") if isinstance(payload.get("git"), dict) else {}
                session.branch = str(git.get("branch") or session.branch)
            elif kind == "turn_context":
                turns += 1  # Codex: `calls` counts turns, not model requests (not exposed)
                model = str(payload.get("model") or "")
                if model:
                    session.models[model] = session.models.get(model, 0) + 1
                session.cwd = session.cwd or str(payload.get("cwd") or "")
            elif kind == "event_msg" and payload.get("type") == "token_count":
                info = payload.get("info") if isinstance(payload.get("info"), dict) else {}
                if isinstance(info.get("total_token_usage"), dict):
                    total = info["total_token_usage"]
            elif kind == "response_item" and not session.task:
                text = json.dumps(payload)
                task, dispatch = TASK_ID.search(text), DISPATCH_ID.search(text)
                if task:
                    session.task = task.group(1)
                if dispatch:
                    session.dispatch = dispatch.group(1)
        if total is None:
            continue
        cached = int(total.get("cached_input_tokens") or 0)
        session.main = Usage(input=max(0, int(total.get("input_tokens") or 0) - cached), cache_read=cached,
                             output=int(total.get("output_tokens") or 0), calls=turns)
        out.append(session)
    return out


def under(path: str, folder: str) -> bool:
    if not path:
        return False
    a = os.path.normcase(os.path.normpath(path))
    b = os.path.normcase(os.path.normpath(folder))
    return a == b or a.startswith(b.rstrip("\\/") + os.sep)


def stamp(value: str, end: bool = False) -> str:
    """ISO-8601 to a comparable UTC string (accepts a date or a full timestamp)."""
    value = value.strip()
    if len(value) == 10:
        value += "T23:59:59" if end else "T00:00:00"  # a date alone covers that whole day
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S")


def select(sessions: list[Session], args) -> list[Session]:
    out = []
    since = stamp(args.since) if args.since else ""
    until = stamp(args.until, end=True) if args.until else ""
    for s in sessions:
        last, first = (s.last or "")[:19], (s.first or "")[:19]
        if since and last and last < since:
            continue
        if until and first and first > until:
            continue
        if args.cwd and not any(under(s.cwd, c) for c in args.cwd):
            continue
        if args.session and not any(s.session.startswith(x) for x in args.session):
            continue
        if args.task and s.task not in args.task:
            continue
        if args.agent and s.agent != args.agent:
            continue
        out.append(s)
    return out


def shown(path: str, hide: bool) -> str:
    return ("h-" + hashlib.sha256(os.path.normcase(path).encode("utf-8")).hexdigest()[:8]) if hide and path else path


def session_row(s: Session, hide: bool) -> dict:
    return {"agent": s.agent, "session": s.session, "task": s.task, "dispatch": s.dispatch, "cwd": shown(s.cwd, hide),
            "branch": shown(s.branch, hide), "first": s.first, "last": s.last, "models": s.models, "subagents": s.subagents,
            "first_context": s.first_context, "total": s.total.row(), "main": s.main.row(),
            "subagent_total": s.sub.row()}


def tasks(sessions: list[Session], hide: bool) -> list[dict]:
    groups: dict[str, list[Session]] = {}
    for s in sessions:
        groups.setdefault(s.task or f"session:{s.session}", []).append(s)
    rows = []
    for key, members in groups.items():
        u = Usage()
        for s in members:
            u.add(s.total)
        rows.append({"task": key, "sessions": len(members), "agents": sorted({s.agent for s in members}),
                     "cwd": shown(members[0].cwd, hide), "first": min(s.first for s in members),
                     "last": max(s.last for s in members), "total": u.row()})
    return sorted(rows, key=lambda r: r["first"])


def distribution(values: list[float]) -> dict:
    if not values:
        return {"n": 0}
    values = sorted(values)
    q = lambda p: values[min(len(values) - 1, int(round(p * (len(values) - 1))))]
    return {"n": len(values), "p50": round(statistics.median(values)), "p90": round(q(0.9)), "max": round(values[-1]),
            "sum": round(sum(values))}


def summary(sessions: list[Session], group_by: str | None, hide: bool) -> dict:
    groups: dict[str, list[Session]] = {}
    for s in sessions:
        key = {"agent": s.agent, "branch": shown(s.branch, hide), "cwd": shown(s.cwd, hide), "day": (s.first or "")[:10],
               "model": max(s.models, key=s.models.get) if s.models else "", None: "all"}[group_by]
        groups.setdefault(key or "(none)", []).append(s)
    out = {}
    for key, members in sorted(groups.items()):
        u = Usage()
        for s in members:
            u.add(s.total)
        out[key] = {"sessions": len(members), "total": u.row(),
                    "per_session_in_eq": distribution([s.total.in_eq for s in members]),
                    "per_session_output": distribution([s.total.output for s in members]),
                    "per_session_context": distribution([s.total.context for s in members]),
                    "per_session_calls": distribution([s.total.calls for s in members]),
                    "first_call_context": distribution([s.first_context for s in members if s.first_context]),
                    "subagent_share_in_eq": round(sum(s.sub.in_eq for s in members) / u.in_eq, 3) if u.in_eq else 0}
    return out


def usd(sessions: list[Session], prices: dict) -> float | None:
    total = 0.0
    for s in sessions:
        u = s.total
        model = max(s.models, key=s.models.get) if s.models else ""
        price = next((v for k, v in prices.items() if model.startswith(k)), None)
        if price is None:
            return None
        total += (u.in_eq * price["input"] + u.output * price["output"]) / 1e6
    return round(total, 4)


def table(rows: list[dict], columns: list[tuple[str, str]]) -> str:
    cells = [[h for h, _ in columns]] + [[str(r(row) if callable(r) else row.get(r, "")) for _, r in columns]
                                         for row in rows]
    widths = [max(len(c[i]) for c in cells) for i in range(len(columns))]
    return "\n".join("  ".join(c[i].ljust(widths[i]) for i in range(len(columns))) for c in cells)


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("command", choices=("sessions", "tasks", "summary"))
    parser.add_argument("--since")
    parser.add_argument("--until")
    parser.add_argument("--cwd", action="append")
    parser.add_argument("--session", action="append")
    parser.add_argument("--task", action="append")
    parser.add_argument("--agent", choices=("claude", "codex"))
    parser.add_argument("--group-by", choices=("agent", "branch", "cwd", "day", "model"))
    parser.add_argument("--claude-dir", default=str(Path.home() / ".claude" / "projects"))
    parser.add_argument("--codex-dir",
                        default=str(Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex") / "sessions"))
    parser.add_argument("--prices")
    parser.add_argument("--hide-paths", action="store_true")
    parser.add_argument("--json")
    args = parser.parse_args(argv)

    found = []
    if args.agent in (None, "claude"):
        found += claude_sessions(Path(args.claude_dir))
    if args.agent in (None, "codex"):
        found += codex_sessions(Path(args.codex_dir))
    chosen = select(found, args)
    hide = args.hide_paths
    if args.command == "sessions":
        data = [session_row(s, hide) for s in sorted(chosen, key=lambda s: s.first)]
        text = table(data, [("first", "first"), ("agent", "agent"), ("session", lambda r: r["session"][:8]),
                            ("task", "task"), ("calls", lambda r: r["total"]["calls"]),
                            ("in_eq", lambda r: r["total"]["in_eq"]), ("context", lambda r: r["total"]["context"]),
                            ("output", lambda r: r["total"]["output"]), ("subagents", "subagents"),
                            ("first ctx", "first_context"), ("cwd", "cwd")])
    elif args.command == "tasks":
        data = tasks(chosen, hide)
        text = table(data, [("first", "first"), ("task", "task"), ("sessions", "sessions"),
                            ("calls", lambda r: r["total"]["calls"]), ("in_eq", lambda r: r["total"]["in_eq"]),
                            ("output", lambda r: r["total"]["output"]), ("cwd", "cwd")])
    else:
        data = summary(chosen, args.group_by, hide)
        rows = [{"group": k, **v} for k, v in data.items()]
        text = table(rows, [("group", "group"), ("sessions", "sessions"),
                            ("in_eq p50", lambda r: r["per_session_in_eq"].get("p50", "")),
                            ("in_eq p90", lambda r: r["per_session_in_eq"].get("p90", "")),
                            ("in_eq sum", lambda r: r["total"]["in_eq"]),
                            ("output p50", lambda r: r["per_session_output"].get("p50", "")),
                            ("output sum", lambda r: r["total"]["output"]),
                            ("subagent share", "subagent_share_in_eq")])
    unknown = "Antigravity and OpenCode: UNKNOWN (not read by this tool)."
    if args.prices:
        estimate = usd(chosen, json.loads(Path(args.prices).read_text(encoding="utf-8")))
        text += "\n" + (f"USD estimate (your price table): {estimate}" if estimate is not None
                        else "USD estimate: UNKNOWN (a model has no price in the table)")
    print(text if chosen else "No session matched.")
    print(unknown)
    if args.json:
        Path(args.json).write_text(json.dumps({"command": args.command, "sessions_read": len(found),
                                               "selected": len(chosen), "data": data, "unknown": unknown},
                                              indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

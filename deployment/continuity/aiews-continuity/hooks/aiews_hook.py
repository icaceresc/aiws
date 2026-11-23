#!/usr/bin/env python3
"""AIEWS hook entry for Claude Code and Codex: one process per event (0.9.302).

Usage: aiews_hook.py session-start|stop [--runtime claude|codex]   (hook payload on stdin)

It runs, in this order and in one Python process, the three read-mostly parts that used to be three separate hook
processes: Project Persistence ensure (`aiews_project`), the continuity core (`aiews_continuity`) and Agent Memory
(`aiews_memory`), and prints one merged hook answer. Fewer processes matter most on Windows, where each Codex hook is a
PowerShell start and several agents starting at once multiplied them.

Every part, and every import, fails open on its own: an error in one never hides the others, and nothing here blocks
the session. The event has a budget (BUDGET seconds, inside the 15 s the hook files grant): the continuity answer is
produced first; Agent Memory runs only with what is left, and its lock and git waits are cut to fit, so a slow `git`
never makes the harness discard an answer that was ready. The parts keep their own switches: `AIEWS_CONTINUITY=off`
pauses ensure and continuity, `AIEWS_MEMORY=off` (or `aiews_memory.py disable`) pauses memory. The individual scripts
remain the CLI and the entry for Antigravity and OpenCode.
"""
from __future__ import annotations

import json
import os
import sys
import threading
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
DEBUG = os.environ.get("AIEWS_CONTINUITY_DEBUG") == "1" or os.environ.get("AIEWS_MEMORY_DEBUG") == "1"
BUDGET = 11.0  # seconds for the whole event; the hook files give 15
MEMORY_MIN = 2.0  # memory is skipped (with a note) when less than this is left
LIMIT = 9800  # UTF-16 units of one merged answer: Claude Code caps a hook's context at 10,000 characters
MEMORY_FIXED = 1600  # what the memory part always needs (header, CLI line, how-to), so the plan is framed to fit


def units(text: str) -> int:
    return len(text.encode("utf-16-le")) // 2


def guarded(label: str, part):
    try:
        return part()
    except Exception:  # fail open, part by part
        if DEBUG:
            import traceback
            print(f"aiews_hook: {label} failed", file=sys.stderr)
            traceback.print_exc()
        return ""


def read_payload() -> dict:
    if sys.stdin is None or sys.stdin.isatty():
        return {}
    try:
        payload = json.loads(sys.stdin.read(256 * 1024) or "{}")
    except ValueError:
        return {}
    return payload if isinstance(payload, dict) else {}


def main(argv: list[str]) -> int:
    started = time.monotonic()
    args = argv[1:]
    event = args[0] if args else ""
    runtime = args[args.index("--runtime") + 1] if "--runtime" in args[:-1] else "claude"
    if event not in ("session-start", "stop"):
        return 0
    payload = read_payload()
    texts: list[str] = []

    if os.environ.get("AIEWS_CONTINUITY", "").strip().lower() not in ("0", "off", "false", "disabled"):
        def continuity_root():
            import aiews_continuity as continuity
            return continuity, continuity.repo_root(continuity.payload_start(payload).resolve())

        def ensure_part() -> str:  # complete project/ first, so the read below sees the final state
            if event == "session-start":
                import aiews_project as project
                _, root = continuity_root()
                if root is not None:
                    project.ensure(root)
            return ""

        def continuity_part() -> str:
            continuity, root = continuity_root()
            if root is None:
                return ""
            continuity.MAX_OUTPUT = min(continuity.MAX_OUTPUT, LIMIT - MEMORY_FIXED)  # leave room for memory
            return continuity.session_start(root) if event == "session-start" else continuity.stop(root, payload)

        guarded("project ensure", ensure_part)  # its failure or a race never costs the continuity read
        texts.append(guarded("continuity", continuity_part))

    def memory_part() -> str:
        left = BUDGET - (time.monotonic() - started)
        import aiews_memory as memory  # a missing or broken module costs only this part
        if memory.disabled():
            return ""
        if left < MEMORY_MIN:
            memory.note_skip(event, f"hook budget used up by continuity ({BUDGET - left:.1f} s), memory skipped")
            return ""
        memory.GIT_SECONDS = max(1, min(memory.GIT_SECONDS, left / 4))  # each git process fits the rest of the budget
        memory.HOOK_LOCK_SECONDS = max(1, min(memory.HOOK_LOCK_SECONDS, int(left / 4)))
        memory.CONTEXT_ROOM = LIMIT - sum(units(x) for x in texts if x) - MEMORY_FIXED  # one shared output cap
        try:
            return memory.hook(event, runtime, payload)
        except Exception as error:  # fail open, but leave a note: nothing is skipped in silence
            memory.note_skip(event, f"{type(error).__name__}: {error}")
            raise

    # Memory runs in a thread so that the answer already prepared is printed at the budget even if memory is slow
    # (a very large store, a stuck disk): the process then exits without waiting for it. SQLite recovers from a
    # transaction cut off this way.
    result: list[str] = []
    worker = threading.Thread(target=lambda: result.append(guarded("memory", memory_part)), daemon=True)
    worker.start()
    worker.join(max(0.5, BUDGET - (time.monotonic() - started)))
    timed_out = worker.is_alive()
    if timed_out:
        try:
            import aiews_memory as memory
            memory.note_skip(event, f"memory did not finish inside the {BUDGET:.0f} s event budget; its part is skipped")
        except Exception:
            pass
    texts.append(result[0] if result and not timed_out else "")
    text = "\n\n".join(t for t in texts if t)
    if text:
        if event == "session-start":
            data = {"hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": text}}
        else:
            data = {"decision": "block", "reason": text}
        print(json.dumps(data, ensure_ascii=True))
    if timed_out:
        sys.stdout.flush()
        os._exit(0)  # do not wait for the memory thread
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv))
    except Exception:  # fail open
        sys.exit(0)

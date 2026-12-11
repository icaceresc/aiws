#!/usr/bin/env python3
"""AIWS hook entry for Claude Code and Codex: one process per event (0.9.302).

Usage: aiws_hook.py session-start|stop [--runtime claude|codex]   (hook payload on stdin)

It runs, in this order and in one Python process, the three read-mostly parts that used to be three separate hook
processes: Project Persistence ensure (`aiws_project`), the continuity core (`aiws_continuity`) and Agent Memory
(`aiws_memory`), and prints one merged hook answer. Fewer processes matter most on Windows, where each Codex hook is a
PowerShell start and several agents starting at once multiplied them.

Every part, and every import, fails open on its own: an error in one never hides the others, and nothing here blocks
the session. The whole event has a deadline (BUDGET seconds, inside the 15 s the hook files grant): a watchdog prints
whatever answer is ready when it passes and exits, so a slow `git`, a stuck disk or a very large store never makes the
harness discard a prepared answer. The merged answer also has one size cap (LIMIT UTF-16 units, under Claude Code's
10,000 characters): the continuity text is produced first, Agent Memory gets what is left, and Agent Memory is
dropped (with a note in `hook-skips.log`) rather than exceed the cap. The parts keep their own switches:
`AIWS_CONTINUITY=off` pauses ensure and continuity, `AIWS_MEMORY=off` (or `aiws_memory.py disable`) pauses memory.
The individual scripts remain the CLI and the entry for Antigravity.

At turn end it also runs the AIWS guard's exposure sensor (`aiws_guard.stop_scan`, 0.9.400) first: a session
credential printed into the transcript is reported before anything else (`AIWS_GUARD=off` pauses it). The guard's
pre-tool command check is its own hook entry (`aiws_guard.py pre-tool`), kept out of this process so a shell command
pays only for the guard.

Then, only in a repository with registered controls (`evidence/controls/`), the live Evidence Loop
(`aiws_verify/live.py`, 0.9.400) checks the uncommitted work against them; it waits at most LIVE_WAIT seconds and
otherwise finishes in the background for the next turn end (`AIWS_LIVE_LOOP=off` pauses it). Elsewhere it costs one
directory test.

After the session-start answer is printed, one `session.start` event goes to the local event record (`aiws_events.py`,
schema v1, 0.9.500): channel and version only; it never delays or changes the answer.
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
DEBUG = os.environ.get("AIWS_CONTINUITY_DEBUG") == "1" or os.environ.get("AIWS_MEMORY_DEBUG") == "1"
BUDGET = 11.0  # seconds for the whole event; the hook files give 15
ENSURE_MAX = 2.0  # seconds the project ensure may take before the readers go on without waiting for it
MEMORY_MIN = 2.0  # memory is skipped (with a note) when less than this is left
LIMIT = 9800  # UTF-16 units of one merged answer: Claude Code caps a hook's context at 10,000 characters
MEMORY_FIXED = 1600  # what the memory part always needs (header, CLI line, how-to, hint), so the plan is framed to fit
CUT = " ... [cut to fit the hook output cap; read project/ directly]"
LIVE_WAIT = 6.0  # seconds the turn end waits for the live Evidence Loop before leaving it to the background


def units(text: str) -> int:
    return len(text.encode("utf-16-le")) // 2


def fit(text: str, room: int) -> str:
    """`text` within `room` UTF-16 units (a plain notice; framed plan blocks are bounded by the continuity core)."""
    if units(text) <= room:
        return text
    keep = text
    while keep and units(keep) + units(CUT) > room:
        keep = keep[: int(len(keep) * 0.9)]
    return keep + CUT


def note(event: str, reason: str, wait: float = 0.3) -> None:
    """Write a line to Agent Memory's skip log, but never wait for the disk longer than `wait` seconds."""
    def write() -> None:
        try:
            import aiws_memory as memory
            if not memory.disabled():
                memory.note_skip(event, reason)
        except Exception:
            pass

    worker = threading.Thread(target=write, daemon=True)
    worker.start()
    worker.join(wait)


def guarded(label: str, part):
    try:
        return part()
    except Exception:  # fail open, part by part
        if DEBUG:
            import traceback
            print(f"aiws_hook: {label} failed", file=sys.stderr)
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


class Answer:
    """What has been prepared so far, printed exactly once: by the main flow, or by the watchdog at the deadline."""

    def __init__(self, event: str):
        self.event, self.guard, self.continuity, self.memory = event, "", "", ""
        self.lock, self.printed, self.dropped = threading.Lock(), False, False

    def text(self) -> str:
        mem, guard = self.memory, self.guard  # the guard and live-loop notices are short and always kept
        room = LIMIT - (units(guard) + 2 if guard else 0)
        framed = "===BEGIN AIWS-" in self.continuity  # framed plan blocks are bounded by the core and never cut here
        cont = self.continuity if framed else fit(self.continuity, room - (units(mem) + 2 if mem else 0))
        if mem and units(cont) + units(mem) + 2 > room:
            self.dropped = True  # never exceed the cap: the memory part goes, the continuity answer stays
            mem = ""
        return "\n\n".join(x for x in (guard, cont, mem) if x)

    def emit(self) -> None:
        with self.lock:
            if self.printed:
                return
            self.printed = True
            text = self.text()
            if text:
                if self.event == "session-start":
                    data = {"hookSpecificOutput": {"hookEventName": "SessionStart", "additionalContext": text}}
                else:
                    data = {"decision": "block", "reason": text}
                sys.stdout.write(json.dumps(data, ensure_ascii=True) + "\n")
            sys.stdout.flush()


def main(argv: list[str]) -> int:
    started = time.monotonic()
    args = argv[1:]
    event = args[0] if args else ""
    runtime = args[args.index("--runtime") + 1] if "--runtime" in args[:-1] else "claude"
    if event not in ("session-start", "stop"):
        return 0
    answer, done = Answer(event), threading.Event()

    def watchdog() -> None:  # the whole event, from the first read of stdin on, answers to the deadline
        if done.wait(max(0.5, BUDGET - (time.monotonic() - started))):
            return  # the event finished in time
        answer.emit()
        note(event, f"event budget of {BUDGET:.0f} s reached; the answer ready so far was printed")
        os._exit(0)

    threading.Thread(target=watchdog, daemon=True).start()
    payload = read_payload()

    if event == "stop":
        def guard_part() -> str:
            import aiws_guard as guard  # a missing or broken module costs only this part
            return guard.stop_scan(payload, runtime)

        answer.guard = guarded("guard", guard_part)

        def live_part() -> str:
            import aiws_continuity as continuity
            root = continuity.repo_root(continuity.payload_start(payload).resolve())
            if root is None or not (root / "evidence" / "controls").is_dir():
                return ""  # not a repository with registered controls: one directory test, nothing else
            source = HERE.parents[2] / "evidence-loop"  # a source checkout keeps the verifier in deployment/
            if not (HERE / "aiws_verify").is_dir() and (source / "aiws_verify").is_dir():
                sys.path.append(str(source))
            from aiws_verify.live import live_stop  # packaged beside this file since 0.9.400
            left = BUDGET - (time.monotonic() - started) - 3.0  # keep room for continuity and memory
            return live_stop(root, payload, wait=max(0.5, min(LIVE_WAIT, left)), channel=runtime)

        live = guarded("live loop", live_part)
        answer.guard = "\n\n".join(x for x in (answer.guard, live) if x)

    if (os.environ.get("AIWS_CONTINUITY") or os.environ.get("AIEWS_CONTINUITY") or "").strip().lower() not in ("0", "off", "false", "disabled"):
        def continuity_root():
            import aiws_continuity as continuity
            return continuity, continuity.repo_root(continuity.payload_start(payload).resolve())

        def ensure_part() -> str:  # complete project/ first, so the read below sees the final state
            if event == "session-start":
                import aiws_project as project  # its own repo discovery: ensure never depends on the continuity module
                cwd = payload.get("cwd")
                if not (isinstance(cwd, str) and cwd):
                    paths = payload.get("workspacePaths")
                    cwd = paths[0] if isinstance(paths, list) and paths and isinstance(paths[0], str) else None
                root = project.repo_root(Path(cwd or os.getcwd()).resolve())
                if root is not None:
                    project.ensure(root)
            return ""

        narrow = {"on": False}

        def continuity_part() -> str:
            continuity, root = continuity_root()
            if root is None:
                return ""
            if narrow["on"]:  # second pass, only when memory turned out to need room the first answer left no space for
                continuity.MAX_OUTPUT = min(continuity.MAX_OUTPUT, LIMIT - MEMORY_FIXED)
            return continuity.session_start(root) if event == "session-start" else continuity.stop(root, payload)

        ensurer = threading.Thread(target=lambda: guarded("project ensure", ensure_part), daemon=True)
        ensurer.start()
        ensurer.join(ENSURE_MAX)  # a stalled ensure (slow or synced disk) never costs the readers their time
        answer.continuity = guarded("continuity", continuity_part)

    def memory_part() -> str:
        left = BUDGET - (time.monotonic() - started)
        import aiws_memory as memory  # a missing or broken module costs only this part
        if memory.disabled():
            return ""
        if left < MEMORY_MIN:
            note(event, f"hook budget used up by continuity ({BUDGET - left:.1f} s), memory skipped")
            return ""
        memory.GIT_SECONDS = max(1, min(memory.GIT_SECONDS, left / 4))  # each git process fits the rest of the budget
        memory.HOOK_LOCK_SECONDS = max(1, min(memory.HOOK_LOCK_SECONDS, int(left / 4)))
        # recalled memories are counted in characters; an emoji is two UTF-16 units, so allow half. The continuity
        # answer counts only up to what it keeps after a narrowing pass (LIMIT - MEMORY_FIXED).
        kept = min(units(answer.continuity), LIMIT - MEMORY_FIXED)
        memory.CONTEXT_ROOM = max(0, (LIMIT - kept - MEMORY_FIXED) // 2)
        try:
            return memory.hook(event, runtime, payload)
        except Exception as error:  # fail open, but leave a note: nothing is skipped in silence
            note(event, f"{type(error).__name__}: {error}")
            raise

    answer.memory = guarded("memory", memory_part)
    if ((os.environ.get("AIWS_CONTINUITY") or os.environ.get("AIEWS_CONTINUITY") or "").strip().lower() not in ("0", "off", "false", "disabled") and answer.memory
            and event == "session-start" and units(answer.continuity) + units(answer.memory) + 2 > LIMIT):
        narrow["on"] = True  # memory speaks and the plan alone used its room: re-frame the plan to fit beside it
        narrowed = guarded("continuity (narrowed)", continuity_part)
        if narrowed:  # a failed second read keeps the answer already prepared (the cap then drops memory if needed)
            answer.continuity = narrowed
    answer.emit()  # the answer first: nothing below can delay it
    done.set()
    if answer.dropped:
        note(event, "merged answer would exceed the output cap; the memory part was dropped")
    paused = (os.environ.get("AIWS_CONTINUITY") or os.environ.get("AIEWS_CONTINUITY") or "").strip().lower() in ("0", "off", "false", "disabled")
    try:  # the local event record (schema v1), after the answer, loaded by path through the continuity core
        import aiws_continuity as continuity
        writer = continuity.events_writer()
        writer.import_guard_log()  # the guard's deny and canary lines since the last import, before this start
        if event == "session-start" and not paused:  # as in Antigravity: a paused continuity records no start
            writer.record("session.start", runtime)
    except Exception:
        pass
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv))
    except Exception:  # fail open
        sys.exit(0)

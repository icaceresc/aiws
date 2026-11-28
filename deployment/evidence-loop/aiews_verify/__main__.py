"""Evidence Loop CLI. An absolute script path also supports isolated source use."""

import argparse
import json
import math
import os
import sys
from pathlib import Path

if __package__ in (None, ""):
    sys.path.append(str(Path(__file__).resolve().parents[1]))

from aiews_verify import __version__, identity
from aiews_verify.execute import DEFAULT_TIMEOUT
from aiews_verify.gitio import Repository
from aiews_verify.hook import install_hook, pre_receive
from aiews_verify.integrate import integrate
from aiews_verify.live import install_precommit, live_check, live_stop
from aiews_verify.verify import check, control_check


LOOP_VERDICTS = ("PASS", "REVIEW", "FAIL", "SKIP", "ERROR")


def record_verdict(verdict, where):
    """The live loop's verdict in AIEWS's local event record (schema v1), only when this package ships inside the
    aiews-continuity plugin, whose `hooks/aiews_events.py` sits beside it; it is loaded from that exact path, never
    searched for. The standalone Evidence Loop has no such file: it records nothing and gains no dependency. Never
    changes the result or raises."""
    try:
        import importlib.util
        import stat
        source = Path(__file__).resolve().parents[1] / "aiews_events.py"
        info = os.lstat(source)
        if not stat.S_ISREG(info.st_mode) or getattr(info, "st_file_attributes", 0) & 0x400:
            return
        spec = importlib.util.spec_from_file_location("aiews_events", source)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        module.record("loop.verdict", "cli" if where == "pre-commit" else "unknown",
                      verdict=verdict if verdict in LOOP_VERDICTS else "ERROR", where=where)
    except Exception:
        pass


def timeout_value(text):
    try:
        value = float(text)
    except ValueError as exc:
        raise argparse.ArgumentTypeError("timeout must be a positive finite number") from exc
    if not math.isfinite(value) or value <= 0:
        raise argparse.ArgumentTypeError("timeout must be a positive finite number")
    return value


def parser():
    root = argparse.ArgumentParser(prog="aiews_verify")
    root.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    commands = root.add_subparsers(dest="command", required=True)
    check_cmd = commands.add_parser("check")
    check_cmd.add_argument("--base", required=True)
    check_cmd.add_argument("--candidate", required=True)
    check_cmd.add_argument("--out", type=Path)
    single = commands.add_parser("control-check")
    single.add_argument("--commit", required=True)
    single.add_argument("--control", required=True)
    single.add_argument("--methods", help="comma-separated test_* method names, each checked alone")
    single.add_argument("--mutations", type=json.loads,
                        help="JSON list of claim literals; each is mutated in src/ and the control re-run")
    gate = commands.add_parser("integrate")
    gate.add_argument("--target", required=True)
    gate.add_argument("--candidate", required=True)
    gate.add_argument("--base")
    gate.add_argument("--receipts", type=Path)
    for command in (check_cmd, single, gate):
        command.add_argument("--repo", required=True)
        command.add_argument("--timeout", type=timeout_value, default=DEFAULT_TIMEOUT)
    live = commands.add_parser("live-check", help="registered controls on uncommitted work (0.9.400)")
    live.add_argument("--repo", required=True)
    which = live.add_mutually_exclusive_group()
    which.add_argument("--staged", action="store_const", const="staged", dest="mode")
    which.add_argument("--worktree", action="store_const", const="worktree", dest="mode")
    live.add_argument("--timeout", type=timeout_value, default=DEFAULT_TIMEOUT)
    live.add_argument("--brief", action="store_true", help="no output unless a control fails (pre-commit)")
    pre = commands.add_parser("install-precommit", help="opt a repository into the live pre-commit gate")
    pre.add_argument("--repo", required=True)
    pre.add_argument("--python")
    stop = commands.add_parser("live-stop", help="turn-end hook: hook payload on stdin")
    stop.add_argument("--runtime", default="claude")
    install = commands.add_parser("install-hook")
    install.add_argument("--python")
    receive = commands.add_parser("_pre-receive")
    for command in (install, receive):
        command.add_argument("--bare", required=True)
        command.add_argument("--protect", required=True)
    return root


def emit_live_stop(runtime):
    """Antigravity's turn-end entry (Claude Code and Codex call live_stop from aiews_hook.py). Fails open."""
    try:
        payload = json.loads(sys.stdin.read(256 * 1024) or "{}")
        start = payload.get("cwd") or (payload.get("workspacePaths") or [os.getcwd()])[0]
        root = Repository(start).git("rev-parse", "--show-toplevel").stdout.decode("utf-8").strip()
        text = live_stop(root, payload)
    except Exception:
        return 0
    if text:
        decision = "continue" if runtime == "antigravity" else "block"
        print(json.dumps({"decision": decision, "reason": text}, ensure_ascii=True))
    return 0


def main(argv=None):
    args = parser().parse_args(argv)
    try:
        if args.command == "install-hook":
            path = install_hook(Repository(args.bare), args.protect, args.python)
            print(json.dumps({"hook": str(path), **identity()}, indent=2))
            return 0
        if args.command == "live-check":
            code, result = live_check(args.repo, args.mode or "worktree", args.timeout)
            record_verdict(result.get("verdict"), "pre-commit" if args.mode == "staged" else "turn-end")
            if args.brief:  # the pre-commit gate: silent unless a control fails
                if code == 1:
                    print("\n".join(f"- {f.get('id')}: {f.get('detail')}" for f in result.get("findings", [])
                                    if f.get("level") == "FAIL")[:2000], file=sys.stderr)
                return code
            print(json.dumps(result, indent=2, allow_nan=False))
            return code
        if args.command == "install-precommit":
            path = install_precommit(args.repo, args.python)
            print(json.dumps({"pre-commit": str(path), **identity()}, indent=2))
            return 0
        if args.command == "live-stop":
            return emit_live_stop(args.runtime)
        if args.command == "_pre-receive":
            updates = (line.decode("utf-8") for line in sys.stdin.buffer)
            return pre_receive(Repository(args.bare, quarantine=True), args.protect, updates)
        repo = Repository(args.repo)
        if args.command == "check":
            code, result = check(repo, args.base, args.candidate, args.timeout)
        elif args.command == "control-check":
            code, result = control_check(repo, args.commit, args.control, args.timeout, methods=args.methods,
                                         mutations=args.mutations)
        else:
            code, result = integrate(repo, args.target, args.candidate, args.base,
                                     args.receipts, args.timeout)
        payload = json.dumps(result, indent=2, allow_nan=False)
        if args.command == "check" and args.out is not None:
            args.out.write_text(payload + "\n", encoding="utf-8")
        print(payload)
        return code
    except Exception as exc:
        print(f"AIEWS Evidence Loop FAIL: {type(exc).__name__}: {str(exc)[:500]}", file=sys.stderr)
        if args.command == "live-check":
            record_verdict("ERROR", "pre-commit" if args.mode == "staged" else "turn-end")
        return 2


if __name__ == "__main__":
    sys.exit(main())

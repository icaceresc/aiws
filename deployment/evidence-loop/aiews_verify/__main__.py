"""Evidence Loop CLI. An absolute script path also supports isolated source use."""

import argparse
import json
import math
import sys
from pathlib import Path

if __package__ in (None, ""):
    sys.path.append(str(Path(__file__).resolve().parents[1]))

from aiews_verify import __version__, identity
from aiews_verify.execute import DEFAULT_TIMEOUT
from aiews_verify.gitio import Repository
from aiews_verify.hook import install_hook, pre_receive
from aiews_verify.integrate import integrate
from aiews_verify.verify import check, control_check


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
    install = commands.add_parser("install-hook")
    install.add_argument("--python")
    receive = commands.add_parser("_pre-receive")
    for command in (install, receive):
        command.add_argument("--bare", required=True)
        command.add_argument("--protect", required=True)
    return root


def main(argv=None):
    args = parser().parse_args(argv)
    try:
        if args.command == "install-hook":
            path = install_hook(Repository(args.bare), args.protect, args.python)
            print(json.dumps({"hook": str(path), **identity()}, indent=2))
            return 0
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
        return 2


if __name__ == "__main__":
    sys.exit(main())

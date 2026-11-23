#!/usr/bin/env python3
"""Keep the previous AIEWS plugin folders of Codex callable while an upgrade runs.

Codex deletes the previous version folder of a plugin it updates, but a Codex session that is already open keeps
running the hook command lines it loaded at start, which point at that folder. This wrapper snapshots every AIEWS
plugin version folder in the Codex plugin caches, runs the command you give it (normally `aiews_setup.py install`),
and puts back any snapshot folder the moment it has disappeared, so the old paths stay callable for open sessions.
It never writes into a folder that still exists (so it cannot race Codex's own deletion) and never touches anything
outside `<codex home>/plugins/cache/aiews-local/{aiews,aiews-continuity}/<version>`. The retained folders stay until
you delete them after those sessions end; the script prints them.

Usage (from the repository root):
  python -B tools/retain_previous_plugins.py [--codex-home DIR]... [--poll-ms 5] -- \\
      python -B deployment/setup/aiews_setup.py install --orca-bot <name>|none

Default homes: $CODEX_HOME (else ~/.codex) and Orca's managed account homes (%APPDATA%/orca/codex-accounts/*/home).
Standard library only; the snapshot lives in a new scratch/tmp-retain-<random> folder removed at the end.
"""
from __future__ import annotations

import argparse
import os
import secrets
import shutil
import subprocess
import sys
import threading
import time
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
PLUGINS = ("aiews", "aiews-continuity")
MARKET = "aiews-local"


def default_homes() -> list[Path]:
    homes = [Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex")]
    appdata = os.environ.get("APPDATA")
    if appdata:
        homes += sorted(Path(appdata, "orca", "codex-accounts").glob("*/home"))
    return [h for h in homes if h.is_dir()]


def version_dirs(home: Path) -> list[Path]:
    out = []
    for plugin in PLUGINS:
        cache = home / "plugins" / "cache" / MARKET / plugin
        if cache.is_dir():
            out += [d for d in sorted(cache.iterdir()) if d.is_dir() and not d.is_symlink()]
    return out


class Retainer:
    def __init__(self, homes: list[Path], scratch: Path, poll: float):
        self.entries: list[tuple[Path, Path]] = []  # (live path, snapshot)
        self.poll, self.restored, self.errors = poll, [], []
        self.stop = threading.Event()
        for n, home in enumerate(homes):
            for live in version_dirs(home):
                snap = scratch / str(n) / live.parent.name / live.name
                shutil.copytree(live, snap)
                self.entries.append((live, snap))
        self.thread = threading.Thread(target=self.watch, daemon=True)

    def restore_missing(self) -> None:
        for live, snap in self.entries:
            if not live.exists():  # only a folder that is gone: never write into one Codex may still be deleting
                try:
                    shutil.copytree(snap, live)
                    self.restored.append((str(live), time.monotonic()))
                except OSError as error:
                    self.errors.append(f"{live}: {error}")

    def watch(self) -> None:
        while not self.stop.is_set():
            self.restore_missing()
            time.sleep(self.poll)

    def __enter__(self):
        self.thread.start()
        return self

    def __exit__(self, *exc):
        self.stop.set()
        self.thread.join()
        self.restore_missing()


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--codex-home", action="append", default=[], help="a Codex home (repeatable)")
    ap.add_argument("--poll-ms", type=float, default=5)
    ap.add_argument("command", nargs=argparse.REMAINDER, help="-- then the command to run")
    args = ap.parse_args(argv)
    command = args.command[1:] if args.command[:1] == ["--"] else args.command
    if not command:
        ap.error("give the command to run after --")
    homes = [Path(h) for h in args.codex_home] or default_homes()
    scratch = REPO / "scratch" / f"tmp-retain-{secrets.token_hex(4)}"
    scratch.mkdir(parents=True)
    try:
        retainer = Retainer(homes, scratch, args.poll_ms / 1000)
        print(f"retain: watching {len(retainer.entries)} AIEWS plugin folder(s) in {len(homes)} Codex home(s)")
        with retainer:
            code = subprocess.run(command).returncode
        for live, _ in retainer.entries:
            print(f"retain: {live} {'present' if live.exists() else 'MISSING'}")
        print(f"retain: restored {len(retainer.restored)} time(s) while the command ran; "
              f"{len(retainer.errors)} restore error(s)")
        for error in retainer.errors:
            print(f"retain: ERROR {error}", file=sys.stderr)
        print("retain: delete the retained old-version folders above once the Codex sessions that were open end.")
        return code if not retainer.errors else (code or 3)
    finally:
        shutil.rmtree(scratch, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

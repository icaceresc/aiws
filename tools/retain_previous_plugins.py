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
  python -B tools/retain_previous_plugins.py [--codex-home DIR]... [--poll-ms 1] -- \\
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
    """For each AIEWS plugin version folder: a `snapshot` (full copy, scratch) and a `stage` (a second copy next to the
    Codex plugin cache, on the same volume). A vanished folder comes back by renaming the stage into place, which is
    atomic and takes about a millisecond; a fresh stage is then prepared from the snapshot."""

    def __init__(self, homes: list[Path], scratch: Path, poll: float):
        self.entries: list[tuple[Path, Path, Path]] = []  # (live path, snapshot, stage)
        self.poll, self.restored, self.errors = poll, [], []
        self.stop = threading.Event()
        for n, home in enumerate(homes):
            for live in version_dirs(home):
                snap = scratch / str(n) / live.parent.name / live.name
                shutil.copytree(live, snap)
                stage = home / "plugins" / f".aiews-retain-{scratch.name}" / f"{n}-{live.parent.name}-{live.name}"
                stage.parent.mkdir(parents=True, exist_ok=True)
                shutil.copytree(snap, stage)
                self.entries.append((live, snap, stage))
        self.thread = threading.Thread(target=self.watch, daemon=True)

    def restore_missing(self) -> None:
        for live, snap, stage in self.entries:
            if live.exists():  # never write into a folder Codex may still be deleting
                continue
            try:
                try:
                    os.rename(stage, live)  # atomic: the folder is complete the instant it exists
                except OSError:
                    shutil.copytree(snap, live)  # no stage left, or another volume
                self.restored.append((str(live), time.monotonic()))
                if not stage.exists():
                    shutil.copytree(snap, stage)  # ready for a second removal
            except OSError as error:
                self.errors.append(f"{live}: {error}")

    def verify_whole(self) -> None:
        """After the command: a folder that exists but lost files (a deletion that stopped half way) is replaced."""
        for live, snap, stage in self.entries:
            files = [f.relative_to(snap) for f in snap.rglob("*") if f.is_file()]
            if live.exists() and all((live / f).is_file() for f in files):
                continue
            try:
                if live.exists():
                    shutil.rmtree(live)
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
        self.verify_whole()
        for home in {stage.parent for _, _, stage in self.entries}:
            shutil.rmtree(home, ignore_errors=True)  # the stages of this run only


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--codex-home", action="append", default=[], help="a Codex home (repeatable)")
    ap.add_argument("--poll-ms", type=float, default=1)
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
        for live, _, _ in retainer.entries:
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

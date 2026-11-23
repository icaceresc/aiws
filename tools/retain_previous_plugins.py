#!/usr/bin/env python3
"""Keep the previous AIEWS plugin folders of Codex callable while an upgrade runs.

Codex deletes the previous version folder of a plugin it updates, but a Codex session that is already open keeps
running the hook command lines it loaded at start, which point at that folder. This wrapper snapshots every AIEWS
plugin version folder in the Codex plugin caches, runs the command you give it (normally `aiews_setup.py install`),
and puts back any snapshot folder the moment it has disappeared (an atomic rename from a copy prepared on the same
volume), so the old paths stay callable for open sessions. A folder Codex has half deleted and left that way for a
third of a second is completed from the snapshot; one that is still being deleted is never written into. It touches
only `<codex home>/plugins/cache/aiews-local/{aiews,aiews-continuity}/<version>` and a temporary
`<codex home>/plugins/.aiews-retain-*` staging folder it removes at the end. The retained old-version folders stay until
you delete them after the sessions that were open end; the script prints them. The gap while Codex deletes is a few
milliseconds (measured 9 ms and 4 ms on a real upgrade), not zero: closing the open Codex sessions first is the
alternative with no gap.

Usage (from the repository root; PowerShell or bash):
  python -B tools/retain_previous_plugins.py [--codex-home DIR]... [--poll-ms 1] -- python -B deployment/setup/aiews_setup.py install --orca-bot <name>|none

Homes watched: every `--codex-home` given, else the system home (`~/.codex`), `$CODEX_HOME` when set (a Codex or
Orca session exports its own) and Orca's managed account homes (`%APPDATA%/orca/codex-accounts/*/home`), each once.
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
PARTIAL_AFTER = 0.3  # seconds a folder must stay incomplete before it is completed from the snapshot


def default_homes() -> list[Path]:
    candidates = [Path.home() / ".codex"]
    if os.environ.get("CODEX_HOME"):
        candidates.append(Path(os.environ["CODEX_HOME"]))
    appdata = os.environ.get("APPDATA")
    if appdata:
        candidates += sorted(Path(appdata, "orca", "codex-accounts").glob("*/home"))
    return unique_homes(candidates)


def unique_homes(candidates: list[Path]) -> list[Path]:
    seen, homes = set(), []
    for home in candidates:
        key = os.path.normcase(os.path.realpath(str(home)))
        if home.is_dir() and key not in seen:
            seen.add(key)
            homes.append(home)
    return homes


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
        self.files: dict[Path, list[Path]] = {}
        self.before: dict[Path, set[str]] = {}  # plugin cache folder -> its version folders before the command
        self.incomplete: dict[Path, float] = {}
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
                self.files[live] = [f.relative_to(snap) for f in snap.rglob("*") if f.is_file()]
                self.before.setdefault(live.parent, {d.name for d in live.parent.iterdir() if d.is_dir()})
        self.thread = threading.Thread(target=self.watch, daemon=True)

    def whole(self, live: Path) -> bool:
        return all((live / f).is_file() for f in self.files[live])

    def restore_missing(self) -> None:
        for live, snap, stage in self.entries:
            try:
                if live.exists():  # never write into a folder Codex may still be deleting...
                    if self.whole(live):
                        self.incomplete.pop(live, None)
                    elif time.monotonic() - self.incomplete.setdefault(live, time.monotonic()) > PARTIAL_AFTER:
                        for rel in self.files[live]:  # ...but one left half deleted gets back the files it lost,
                            if not (live / rel).exists():  # never overwriting one that is there (the updater may own it)
                                (live / rel).parent.mkdir(parents=True, exist_ok=True)
                                shutil.copy2(snap / rel, live / rel)
                        self.incomplete.pop(live, None)
                        self.restored.append((str(live), time.monotonic()))
                    continue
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
        """After the command: a folder that still lacks files is replaced from the snapshot."""
        for live, snap, _ in self.entries:
            if live.exists() and self.whole(live):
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
        for stage_root in {stage.parent for _, _, stage in self.entries}:
            shutil.rmtree(stage_root, ignore_errors=True)  # the stages of this run only

    def retained(self) -> list[Path]:
        """Old-version folders kept next to a version that appeared during the command: the ones to delete later. With
        no new version (a repeated install, a failed one) nothing is listed, so the active version is never offered
        for deletion."""
        kept = []
        for live, _, _ in self.entries:
            appeared = {d.name for d in live.parent.iterdir() if d.is_dir()} - self.before[live.parent]
            if appeared and live.exists():
                kept.append(live)
        return kept


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--codex-home", action="append", default=[], help="a Codex home (repeatable)")
    ap.add_argument("--poll-ms", type=float, default=1)
    ap.add_argument("command", nargs=argparse.REMAINDER, help="-- then the command to run")
    args = ap.parse_args(argv)
    command = args.command[1:] if args.command[:1] == ["--"] else args.command
    if not command:
        ap.error("give the command to run after --")
    homes = unique_homes([Path(h) for h in args.codex_home]) if args.codex_home else default_homes()
    scratch = REPO / "scratch" / f"tmp-retain-{secrets.token_hex(4)}"
    scratch.mkdir(parents=True)
    try:
        retainer = Retainer(homes, scratch, args.poll_ms / 1000)
        print(f"retain: watching {len(retainer.entries)} AIEWS plugin folder(s) in {len(homes)} Codex home(s):")
        for home in homes:
            print(f"retain:   {home}")
        with retainer:
            code = subprocess.run(command).returncode
        print(f"retain: restored {len(retainer.restored)} time(s) while the command ran; "
              f"{len(retainer.errors)} restore error(s)")
        for error in retainer.errors:
            print(f"retain: ERROR {error}", file=sys.stderr)
        kept = retainer.retained()
        if kept:
            print("retain: old versions kept for open sessions; delete them once those sessions end:")
            for live in kept:
                print(f"retain:   {live}")
        else:
            print("retain: no previous version to keep (the plugin versions did not change).")
        return code if not retainer.errors else (code or 3)
    finally:
        shutil.rmtree(scratch, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

#!/usr/bin/env python3
"""Keep the previous AIEWS plugin folders of Codex callable while an upgrade runs.

Codex deletes the previous version folder of a plugin it updates, but a Codex session that is already open keeps
running the hook command lines it loaded at start, which point at that folder. This wrapper snapshots every AIEWS
plugin version folder in the Codex plugin caches, runs the command you give it (normally `aiews_setup.py install`),
and puts back any snapshot folder the moment it has disappeared (an atomic rename from a copy prepared on the same
volume), so the old paths stay callable for open sessions. A folder that still exists is never written into, even if Codex left it half deleted (that is only reported). It touches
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


def target_version() -> str:
    """The version this checkout installs (`distribution/plugin.json`): a folder of that version is what the updater is
    about to write, so it is never treated as an old one to keep."""
    try:
        import json
        return str(json.loads((REPO / "distribution" / "plugin.json").read_text(encoding="utf-8"))["version"])
    except (OSError, ValueError, KeyError):
        return ""
MARKET = "aiews-local"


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


def reparse(path: Path) -> bool:
    """A symbolic link or, on Windows, a reparse point (junction): never followed, copied or written through."""
    try:
        return path.is_symlink() or bool(getattr(path.lstat(), "st_file_attributes", 0) & 0x400)
    except FileNotFoundError:
        return False  # absent is not a link
    except OSError:
        return True


def tree_has_reparse(top: Path) -> bool:
    """True if anything under `top` is a link or junction, found without descending into it or copying it."""
    stack = [top]
    while stack:
        try:
            with os.scandir(stack.pop()) as entries:
                for entry in entries:
                    if reparse(Path(entry.path)):
                        return True
                    if entry.is_dir(follow_symlinks=False):
                        stack.append(Path(entry.path))
        except OSError:
            return True
    return False


class Retainer:
    """For each AIEWS plugin version folder: a `snapshot` (full copy, scratch) and a `stage` (a second copy next to the
    Codex plugin cache, on the same volume). A folder that has vanished comes back by renaming the stage into place,
    which is atomic and takes about a millisecond; a fresh stage is then prepared from the snapshot. A folder that
    still exists is never written into, whatever state it is in: it belongs to the updater until the command ends."""

    def __init__(self, homes: list[Path], scratch: Path, poll: float):
        self.entries: list[tuple[Path, Path, Path]] = []  # (live path, snapshot, stage)
        self.before: dict[Path, set[str]] = {}  # plugin cache folder -> its version folders before the command
        self.poll, self.restored, self.errors, self.partial = poll, [], [], []
        self.uncovered: list[Path] = []  # version folders behind a link that no watched folder covers
        self.partial_paths: set[Path] = set()
        self.skipped: list[Path] = []
        self.stop = threading.Event()
        for n, home in enumerate(homes):
            for live in version_dirs(home):
                if live.name == target_version():
                    continue  # the install target: replaced in place by the updater, never restored from a snapshot
                chain, cur = [], live
                while cur != home and cur != cur.parent:  # every component from the home down to the version folder
                    chain.append(cur)
                    cur = cur.parent
                if any(reparse(part) for part in chain):
                    self.skipped.append(live)
                    continue  # a link or junction is never watched, copied or restored through
                if tree_has_reparse(live):
                    self.skipped.append(live)
                    continue  # linked content inside the folder: never copied, watched or restored
                snap = scratch / str(n) / live.parent.name / live.name
                shutil.copytree(live, snap)
                stage = home / "plugins" / f".aiews-retain-{scratch.name}" / f"{n}-{live.parent.name}-{live.name}"
                stage.parent.mkdir(parents=True, exist_ok=True)
                shutil.copytree(snap, stage)
                self.entries.append((live, snap, stage))
                self.before.setdefault(live.parent, {d.name for d in live.parent.iterdir() if d.is_dir()})
        watched = {os.path.normcase(os.path.realpath(str(live))) for live, _, _ in self.entries}
        self.uncovered = [s for s in self.skipped if os.path.normcase(os.path.realpath(str(s))) not in watched]
        self.thread = threading.Thread(target=self.watch, daemon=True)

    def restore_missing(self) -> None:
        for live, snap, stage in self.entries:
            try:
                if live.exists() or reparse(live):
                    continue  # never write into a folder that is there, even half deleted
                try:
                    os.rename(stage, live)  # atomic: the folder is complete the instant it exists
                except OSError:
                    shutil.copytree(snap, live)  # no stage left, or another volume
                self.restored.append((str(live), time.monotonic()))
                if not stage.exists():
                    shutil.copytree(snap, stage)  # ready for a second removal
            except OSError as error:
                self.errors.append(f"{live}: {error}")

    def report_partial(self) -> None:
        """After the command, a folder that exists but lost files is only reported: the updater may have changed
        others, and nothing here overwrites what it owns."""
        for live, snap, _ in self.entries:
            missing = [f for f in snap.rglob("*") if f.is_file() and not (live / f.relative_to(snap)).is_file()]
            if live.exists() and missing:
                self.partial.append(f"{live} lacks {len(missing)} file(s) of the old version")
                self.partial_paths.add(live)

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
        self.report_partial()
        for stage_root in {stage.parent for _, _, stage in self.entries}:
            shutil.rmtree(stage_root, ignore_errors=True)  # the stages of this run only

    def retained(self) -> list[Path]:
        """Old-version folders kept next to a version that appeared during the command and holds files: the ones to
        delete later (the caller lists them only after a successful command)."""
        kept = []
        for live, _, _ in self.entries:
            appeared = [d for d in live.parent.iterdir() if d.is_dir() and d.name not in self.before[live.parent]]
            old_top = {c.name for c in live.iterdir()} if live.exists() else set()
            # evidence of a complete replacement: files, and every top-level entry the old version had
            if live.exists() and live not in self.partial_paths and any(
                    any(f.is_file() for f in d.rglob("*")) and old_top <= {c.name for c in d.iterdir()}
                                     for d in appeared):
                kept.append(live)
        return kept


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--codex-home", action="append", default=[], help="a Codex home (repeatable)")
    ap.add_argument("--poll-ms", type=float, default=1)
    ap.add_argument("--allow-unprotected", action="store_true",
                    help="run even if a plugin folder behind a link or junction cannot be protected")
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
        if retainer.uncovered and not args.allow_unprotected:
            for folder in retainer.uncovered:
                print(f"retain: NOT PROTECTED: {folder} is behind a link or junction that no watched home covers; "
                      "pass the home that really holds that cache with --codex-home, or close the Codex sessions "
                      "that use it. Nothing was run.", file=sys.stderr)
            return 5
        with retainer:
            code = subprocess.run(command).returncode
        print(f"retain: restored {len(retainer.restored)} time(s) while the command ran; "
              f"{len(retainer.errors)} restore error(s)")
        for error in retainer.errors:
            print(f"retain: ERROR {error}", file=sys.stderr)
        for note in retainer.partial:
            print(f"retain: WARNING {note}; a half-deleted old folder is not repaired here (reinstall that plugin or "
                  "restart the sessions that use it)", file=sys.stderr)
        kept = retainer.retained() if code == 0 else []
        if code != 0:
            print("retain: the command failed; nothing is offered for deletion.")
        elif kept:
            print("retain: old versions kept for open sessions; delete them once those sessions end:")
            for live in kept:
                print(f"retain:   {live}")
        elif code == 0:
            print("retain: no previous version to keep (the plugin versions did not change).")
        if retainer.partial and code == 0:
            print("retain: NOT CLEAN: an old plugin folder was left incomplete; sessions that use it may fail a hook. "
                  "Restart them or close them before relying on this upgrade (exit 4).", file=sys.stderr)
            return 4
        return code if not retainer.errors else (code or 3)
    finally:
        shutil.rmtree(scratch, ignore_errors=True)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

#!/usr/bin/env python3
"""AIEWS local event record, schema v1 (0.9.500): what the controls did, as closed metadata. Writers only.

One JSON line per event in `<AIEWS_HOME>/events/events-v1.jsonl` (`AIEWS_HOME`, else `~/.aiews`), written only when
the AIEWS home already exists (the setup engine owns it). The schema is closed: every value is an enum, a bounded
integer, a boolean, a UTC time or a version, so an event cannot carry content, a command, an argument, an output, a
credential name or value, a path, a repository, a session or an account. Emitters pass already-reduced metadata
(`record(kind, channel, **fields)`), never a hook payload. The schema is documented in `deployment/continuity/README.md`
(section "Local event record"); AIEWS Monitor is its intended reader, and nothing in AIEWS reads it.

The record is auxiliary. A control decides first and returns the same result whatever happens here: `record()` never
raises, never retries and returns False when the event was not written (invalid, no AIEWS home, a link in the way, the
lock held by another writer, a disk error). Append and rotation run in one local, non-blocking critical section (an
exclusive lock on `events-v1.lock`: `msvcrt.locking` on Windows, `fcntl.flock` elsewhere); a writer that finds the
lock taken drops only its own event. The file never exceeds LIMIT bytes: before an append that would pass it, the file
is renamed to `events-v1.jsonl.1` (replacing the previous one), so the record holds at most 2 x LIMIT bytes.
Standard library only; no network, no process.
"""
from __future__ import annotations

import json
import os
import re
import stat
import time
from pathlib import Path

SCHEMA = 1
NAME = "events-v1.jsonl"
LIMIT = 1024 * 1024        # bytes per file; one rotated file is kept
MAX_LINE = 512             # bytes of one event line
REPARSE_POINT = 0x400      # FILE_ATTRIBUTE_REPARSE_POINT (Windows junctions and symlinks)

CHANNELS = ("claude", "codex", "antigravity", "cli", "unknown")
GUARD_RULES = ("environment-exposure", "sandbox-disable", "hook-bypass", "process-by-name")
# Per kind: field -> allowed values (a tuple), a saturating integer range (lo, hi), or bool.
KINDS = {
    "guard.deny": {"rule": GUARD_RULES},
    "guard.exposure": {"vars": (1, 4096), "notified": bool},
    "guard.canary": {},
    "report.verdict": {"verdict": ("PASS", "REVIEW", "FAIL"), "fail": (0, 9999), "review": (0, 9999)},
    "loop.verdict": {"verdict": ("PASS", "REVIEW", "FAIL", "SKIP", "ERROR"), "where": ("pre-commit", "turn-end")},
    "session.start": {},
}
COMMON = ("v", "at", "kind", "channel", "aiews")
VERSION = re.compile(r"^[0-9]{1,4}\.[0-9]{1,4}\.[0-9]{1,6}$")
AT = re.compile(r"^[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z$")
MANIFESTS = (".claude-plugin/plugin.json", ".codex-plugin/plugin.json", ".antigravity-plugin/plugin.json")

_version: str | None = None


def plugin_version() -> str:
    """The version of the plugin this file ships in (its manifest beside `hooks/`), else "unknown"."""
    global _version
    if _version is None:
        _version = "unknown"
        plugin = Path(__file__).resolve().parent.parent
        for rel in MANIFESTS:
            try:
                value = json.loads((plugin / rel).read_text(encoding="utf-8")).get("version")
            except (OSError, ValueError, AttributeError):
                continue
            if isinstance(value, str) and VERSION.fullmatch(value):
                _version = value
                break
    return _version


def build(kind: str, channel: str, fields: dict, at: str | None = None, version: str | None = None) -> dict | None:
    """The event as it would be written, or None when it does not fit schema v1. Integers above their range saturate
    at the maximum (a count of "at least hi"); below it, or of another type, the event is invalid."""
    spec = KINDS.get(kind) if isinstance(kind, str) else None
    if spec is None or set(fields) != set(spec):
        return None
    event = {"v": SCHEMA, "at": at or time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "kind": kind,
             "channel": channel if channel in CHANNELS else "unknown", "aiews": version or plugin_version()}
    for name, allowed in spec.items():
        value = fields[name]
        if allowed is bool:
            if type(value) is not bool:
                return None
        elif isinstance(allowed, tuple) and len(allowed) == 2 and all(type(x) is int for x in allowed):
            if type(value) is not int or value < allowed[0]:
                return None
            value = min(value, allowed[1])
        elif not (isinstance(value, str) and value in allowed):
            return None
        event[name] = value
    return event if valid(event) else None


def valid(event) -> bool:
    """Whether a parsed line is a schema v1 event (the rule a reader applies; a line that fails it is skipped)."""
    if not isinstance(event, dict) or event.get("v") != SCHEMA or type(event.get("v")) is not int:
        return False
    spec = KINDS.get(event.get("kind")) if isinstance(event.get("kind"), str) else None
    if spec is None or list(event) != [*COMMON, *spec]:
        return False
    if not (isinstance(event["at"], str) and AT.fullmatch(event["at"]) and event["channel"] in CHANNELS
            and isinstance(event["aiews"], str) and (event["aiews"] == "unknown" or VERSION.fullmatch(event["aiews"]))):
        return False
    for name, allowed in spec.items():
        value = event[name]
        if allowed is bool:
            ok = type(value) is bool
        elif isinstance(allowed, tuple) and len(allowed) == 2 and all(type(x) is int for x in allowed):
            ok = type(value) is int and allowed[0] <= value <= allowed[1]
        else:
            ok = isinstance(value, str) and value in allowed
        if not ok:
            return False
    return True


def is_link(info: os.stat_result) -> bool:
    return stat.S_ISLNK(info.st_mode) or bool(getattr(info, "st_file_attributes", 0) & REPARSE_POINT)


def unlinked_dir(path: Path, parents: bool = True) -> bool:
    """A directory reached without any link or junction on its path, from the anchor to the leaf (or, with
    `parents=False`, only the leaf, for a folder created inside a directory already checked)."""
    for part in (*reversed(list(path.parents)[:-1]), path) if parents else (path,):
        info = os.lstat(part)
        if is_link(info):
            return False
    return stat.S_ISDIR(info.st_mode)


def folder() -> Path | None:
    """`<AIEWS_HOME>/events`, created only inside an existing AIEWS home; None when the home is missing or any part of
    the path is a link or junction. Another writer creating the folder at the same time is not an error."""
    home = Path(os.environ.get("AIEWS_HOME") or Path.home() / ".aiews").absolute()
    try:
        if not unlinked_dir(home):
            return None
        events = home / "events"
        events.mkdir(exist_ok=True)
        return events if unlinked_dir(events, parents=False) else None
    except OSError:
        return None


def open_plain(path: Path, flags: int) -> int | None:
    """An fd for `path` only when what was opened is a regular file with one hard link and is the same object the path
    names without following links (the check is bound to the opened file, not repeated on the name)."""
    try:
        if is_link(os.lstat(path)):  # Windows has no O_NOFOLLOW: never open (and create through) a link
            return None
    except FileNotFoundError:
        pass
    fd = os.open(path, flags, 0o600)
    try:
        opened, named = os.fstat(fd), os.lstat(path)
        same = (opened.st_dev, opened.st_ino) == (named.st_dev, named.st_ino)
        if same and stat.S_ISREG(opened.st_mode) and opened.st_nlink == 1 and not is_link(named):
            return fd
    except OSError:
        pass
    os.close(fd)
    return None


def lock(fd: int) -> bool:
    """A non-blocking exclusive lock on the lock file; False when another writer holds it."""
    try:
        if os.name == "nt":
            import msvcrt
            os.lseek(fd, 0, os.SEEK_SET)
            msvcrt.locking(fd, msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        return True
    except OSError:
        return False


def unlock(fd: int) -> None:
    try:
        if os.name == "nt":
            import msvcrt
            os.lseek(fd, 0, os.SEEK_SET)
            msvcrt.locking(fd, msvcrt.LK_UNLCK, 1)
        else:
            import fcntl
            fcntl.flock(fd, fcntl.LOCK_UN)
    except OSError:
        pass


def append(events: Path, line: bytes) -> bool:
    """Rotate if needed and append one line, both under the lock. Never raises.

    Rotation renames directory entries (`os.replace`), which never follows a link, so a link put in place of a file
    is moved, never written through; every file is written only through an fd checked by `open_plain`."""
    flags = os.O_RDWR | os.O_CREAT | getattr(os, "O_BINARY", 0) | getattr(os, "O_NOFOLLOW", 0)
    lock_path, data, old = events / "events-v1.lock", events / NAME, events / (NAME + ".1")
    try:
        lfd = open_plain(lock_path, flags)
    except OSError:
        return False
    if lfd is None:
        return False
    try:
        if not lock(lfd):
            return False  # another writer is in the critical section: drop only this event
        try:
            fd = open_plain(data, flags | os.O_APPEND)
            if fd is None:
                return False
            try:
                size = os.fstat(fd).st_size
            except OSError:
                os.close(fd)
                return False
            if size and size + len(line) + 1 > LIMIT:
                os.close(fd)
                os.replace(data, old)
                fd = open_plain(data, flags | os.O_APPEND)
                if fd is None:
                    return False
                size = 0
            try:
                if size:
                    os.lseek(fd, -1, os.SEEK_END)
                    if os.read(fd, 1) != b"\n":
                        line = b"\n" + line  # a torn last line (an earlier disk error) stays apart from this one
                view = memoryview(line)
                while view:
                    written = os.write(fd, view)
                    if written <= 0:
                        return False
                    view = view[written:]
            finally:
                os.close(fd)
            return True
        finally:
            unlock(lfd)
    except OSError:
        return False
    finally:
        os.close(lfd)


def record(kind: str, channel: str, **fields) -> bool:
    """Write one event; True when written. Never raises and never changes what the calling control does."""
    try:
        event = build(kind, channel, fields)
        if event is None:
            return False
        line = (json.dumps(event, ensure_ascii=True, separators=(",", ":")) + "\n").encode("ascii")
        if len(line) > MAX_LINE:
            return False
        events = folder()
        return append(events, line) if events is not None else False
    except Exception:
        return False

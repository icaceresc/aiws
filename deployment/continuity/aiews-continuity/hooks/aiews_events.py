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
Guard events reach the record at turn end and session start, not on the command path: `import_guard_log()` turns the
guard's own log lines into events through a crash-safe cursor (details below). Standard library only; no network, no
process.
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


def locked(events: Path, work):
    """Run `work()` inside the record's critical section; None when the lock is taken or anything fails."""
    flags = os.O_RDWR | os.O_CREAT | getattr(os, "O_BINARY", 0) | getattr(os, "O_NOFOLLOW", 0)
    try:
        lfd = open_plain(events / "events-v1.lock", flags)
    except OSError:
        return None
    if lfd is None:
        return None
    try:
        if not lock(lfd):
            return None  # another writer is in the critical section: this writer does nothing now
        try:
            return work()
        finally:
            unlock(lfd)
    except OSError:
        return None
    finally:
        os.close(lfd)


def write_block(events: Path, block: bytes, resume: int = 0) -> bool:
    """Append whole lines under the lock, rotating first if they would pass LIMIT. With `resume` > 0 the record already
    ends with block[:resume] (a write cut short): only the rest is written, so the lines come out whole and once.

    Rotation renames directory entries (`os.replace`), which never follows a link, so a link put in place of a file
    is moved, never written through; every file is written only through an fd checked by `open_plain`."""
    flags = os.O_RDWR | os.O_CREAT | getattr(os, "O_BINARY", 0) | getattr(os, "O_NOFOLLOW", 0)
    data, old = events / NAME, events / (NAME + ".1")
    fd = open_plain(data, flags | os.O_APPEND)
    if fd is None:
        return False
    try:
        size = os.fstat(fd).st_size
        if not resume and size and size + len(block) + 1 > LIMIT:
            os.close(fd)
            fd = -1
            os.replace(data, old)
            fd = open_plain(data, flags | os.O_APPEND)
            if fd is None:
                return False
            size = 0
        rest = block[resume:]
        if size and not resume:
            os.lseek(fd, -1, os.SEEK_END)
            if os.read(fd, 1) != b"\n":
                rest = b"\n" + rest  # a torn last line (an earlier disk error) stays apart from these
        view = memoryview(rest)
        while view:
            written = os.write(fd, view)
            if written <= 0:
                return False
            view = view[written:]
        return True
    finally:
        if fd is not None and fd >= 0:
            os.close(fd)


def append(events: Path, line: bytes) -> bool:
    """Rotate if needed and append one line, both under the lock. Never raises."""
    return bool(locked(events, lambda: write_block(events, line)))


def record(kind: str, channel: str, **fields) -> bool:
    """Write one event; True when written. Never raises and never changes what the calling control does."""
    try:
        line = encode(kind, channel, fields)
        events = folder() if line else None
        return append(events, line) if events is not None else False
    except Exception:
        return False


def encode(kind: str, channel: str, fields: dict, at: str | None = None) -> bytes | None:
    event = build(kind, channel, fields, at=at)
    if event is None:
        return None
    line = (json.dumps(event, ensure_ascii=True, separators=(",", ":")) + "\n").encode("ascii")
    return line if len(line) <= MAX_LINE else None


# ---------------------------------------------------------------------------------------------------------------------
# Guard events, imported at turn end (0.9.500, option C approved at the A2 gate).
#
# The guard's pre-tool hook runs on every shell command, so it writes nothing here: a denial or a canary answer is
# already one line in `<AIEWS_HOME>/guard/events.log` (the guard's own log). At turn end (Stop) and at session start the
# hooks call `import_guard_log()`, which turns the log's new `deny` and `canary` lines into schema-v1 events, keeping
# each line's time. A cursor (`guard-cursor-v1.json`, beside the record) holds which log file (by file id) and how far
# it was read. Everything runs inside the record's lock, so two importers never import the same line; a batch is first
# written into the cursor as pending, then appended, then the cursor is committed, so a hook cut at any point is
# completed by the next import exactly once (a pending batch already appended, in full or in part, is not repeated).

CURSOR = "guard-cursor-v1.json"
BATCH = 50          # guard log lines converted per batch (bounded pending text and recovery work)
BATCHES = 4         # batches per call: a backlog is finished over the next turn ends
GUARD_KINDS = {"deny": "guard.deny", "canary": "guard.canary"}


def file_id(path: Path):
    """(device, inode) of a regular, unlinked file, or None when absent or not such a file."""
    try:
        info = os.lstat(path)
    except FileNotFoundError:
        return None
    if is_link(info) or not stat.S_ISREG(info.st_mode):
        return None
    return [info.st_dev, info.st_ino]


def read_cursor(events: Path) -> dict:
    """The import cursor, or a fresh one (read both guard log files from their start) when absent or unreadable."""
    fresh = {"v": 1, "file": None, "offset": 0, "pending": None}
    path = events / CURSOR
    if file_id(path) is None:
        return fresh
    try:
        with open(path, "rb") as handle:
            data = json.loads(handle.read(64 * 1024).decode("ascii"))
    except (OSError, ValueError, UnicodeDecodeError):
        return fresh
    ok = (isinstance(data, dict) and data.get("v") == 1 and type(data.get("offset")) is int and data["offset"] >= 0
          and (data.get("file") is None or (isinstance(data["file"], list) and len(data["file"]) == 2
                                             and all(type(x) is int for x in data["file"])))
          and (data.get("pending") is None or (isinstance(data["pending"], str) and data["pending"].isascii())))
    return {k: data.get(k) for k in fresh} if ok else fresh


def write_cursor(events: Path, cursor: dict) -> None:
    """Replace the cursor atomically (a temporary file renamed over it)."""
    tmp = events / (CURSOR + ".tmp")
    flags = os.O_WRONLY | os.O_CREAT | os.O_TRUNC | getattr(os, "O_BINARY", 0) | getattr(os, "O_NOFOLLOW", 0)
    fd = open_plain(tmp, flags)
    if fd is None:
        raise OSError("cursor file refused")
    try:
        data = json.dumps(cursor, ensure_ascii=True, separators=(",", ":")).encode("ascii")
        view = memoryview(data)
        while view:
            view = view[os.write(fd, view):]
        # No fsync: a killed hook loses nothing the OS already took; only a power cut between the append and this
        # commit could leave an older cursor (then a batch may be imported twice). An fsync cost about 10 ms per commit.
    finally:
        os.close(fd)
    os.replace(tmp, events / CURSOR)


def tail_overlap(events: Path, block: bytes) -> int:
    """How much of `block` the record already ends with: len(block) when it was appended in full, a shorter prefix
    when a write was cut short, 0 when none of it is there."""
    path = events / NAME
    if file_id(path) is None:
        return 0
    with open(path, "rb") as handle:
        handle.seek(0, os.SEEK_END)
        size = handle.tell()
        handle.seek(max(0, size - len(block)))
        tail = handle.read()
    for n in range(min(len(block), len(tail)), 0, -1):
        if tail.endswith(block[:n]):
            return n
    return 0


def guard_lines(guard: Path, cursor: dict, limit: int):
    """Up to `limit` complete new lines of the guard log after the cursor, and the cursor position after them.

    Files are told apart by (device, inode), which a rename keeps: when `events.log` became `events.log.1`, reading
    goes on in `.1` from the same offset and then `events.log` from its start. A cursor that names neither file
    (first import, or two rotations in between) reads `.1` and `events.log` from their start."""
    log, old = guard / "events.log", guard / "events.log.1"
    log_id, old_id = file_id(log), file_id(old)
    if cursor["file"] is not None and cursor["file"] == log_id:
        plan = [(log, log_id, cursor["offset"])]
    elif cursor["file"] is not None and cursor["file"] == old_id:
        plan = [(old, old_id, cursor["offset"])] + ([(log, log_id, 0)] if log_id else [])
    else:
        plan = ([(old, old_id, 0)] if old_id else []) + ([(log, log_id, 0)] if log_id else [])
    lines, position = [], (cursor["file"], cursor["offset"])
    for path, fid, offset in plan:
        with open(path, "rb") as handle:
            handle.seek(offset)
            while len(lines) < limit:
                raw = handle.readline(MAX_LINE * 8)
                if not raw.endswith(b"\n"):
                    break  # a line still being written (or none): read it next time
                offset += len(raw)
                lines.append(raw)
                position = (fid, offset)
        if len(lines) >= limit:
            break
    return lines, position


def guard_events(lines: list[bytes]) -> bytes:
    """The schema-v1 lines for the guard log's deny and canary lines; anything else is skipped."""
    out = []
    for raw in lines:
        try:
            entry = json.loads(raw.decode("utf-8"))
        except (ValueError, UnicodeDecodeError):
            continue
        if not isinstance(entry, dict) or entry.get("kind") not in GUARD_KINDS:
            continue
        kind = GUARD_KINDS[entry["kind"]]
        fields = {"rule": entry.get("rule")} if kind == "guard.deny" else {}
        at = entry.get("at") if isinstance(entry.get("at"), str) and AT.fullmatch(entry.get("at")) else None
        channel = entry.get("runtime") if entry.get("runtime") in CHANNELS else "unknown"
        line = encode(kind, channel, fields, at=at) if at else None
        if line:
            out.append(line)
    return b"".join(out)


def import_batch(events: Path) -> int:
    """One batch under the lock: finish a pending batch if any, else convert up to BATCH new log lines. Returns the
    number of log lines consumed (0 when there is nothing new), or -1 when it could not finish (try next time)."""
    cursor = read_cursor(events)
    if cursor["pending"]:
        block = cursor["pending"].encode("ascii")
        done = tail_overlap(events, block)
        if done < len(block) and not write_block(events, block, resume=done):
            return -1
        cursor["pending"] = None
        write_cursor(events, cursor)
    lines, (fid, offset) = guard_lines(events.parent / "guard", cursor, BATCH)
    if not lines:
        return 0
    block = guard_events(lines)
    if block:
        write_cursor(events, {"v": 1, "file": fid, "offset": offset, "pending": block.decode("ascii")})
        if not write_block(events, block):
            return -1  # the pending batch is finished by the next import
    write_cursor(events, {"v": 1, "file": fid, "offset": offset, "pending": None})
    return len(lines)


def import_guard_log() -> int:
    """Import the guard log's new deny and canary lines; the number of log lines consumed. Never raises."""
    try:
        events = folder()
        if events is None or file_id(events.parent / "guard" / "events.log") is None and \
                file_id(events.parent / "guard" / "events.log.1") is None:
            return 0
        total = 0
        for _ in range(BATCHES):
            done = locked(events, lambda: import_batch(events))
            if not done or done < 0:
                break
            total += done
        return total
    except Exception:
        return 0

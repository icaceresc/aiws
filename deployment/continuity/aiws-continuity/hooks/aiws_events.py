#!/usr/bin/env python3
"""AIWS local event record, schema v1 (0.9.500): what the controls did, as closed metadata. Writers only.

One JSON line per event in `<AIWS_HOME>/events/events-v1.jsonl` (`AIWS_HOME`, else `~/.aiws`), written only when
the AIWS home already exists (the setup engine owns it). The schema is closed: every value is an enum, a bounded
integer, a boolean, a UTC time or a version, so an event cannot carry content, a command, an argument, an output, a
credential name or value, a path, a repository, a session or an account. Emitters pass already-reduced metadata
(`record(kind, channel, **fields)`), never a hook payload. The schema is documented in `deployment/continuity/README.md`
(section "Local event record"); AIWS Monitor is its intended reader, and nothing in AIWS reads it.

The record is auxiliary. A control decides first and returns the same result whatever happens here: `record()` never
raises, never retries and returns False when the event was not written (invalid, no AIWS home, a link in the way, the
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
COMMON = ("v", "at", "kind", "channel", "aiws")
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
             "channel": channel if channel in CHANNELS else "unknown", "aiws": version or plugin_version()}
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
            and isinstance(event["aiws"], str) and (event["aiws"] == "unknown" or VERSION.fullmatch(event["aiws"]))):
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


def refused(path: Path) -> bool:
    """True when `path` lies in the AIEWS home or in the folder of an explicit AIEWS_MEMORY_DB: both stay read-only for
    AIWS (Agent Memory applies the same rule). Self-contained: this file ships without aiws_memory in some layouts."""
    real = lambda p: os.path.normcase(os.path.realpath(str(p)))
    explicit = os.environ.get("AIEWS_MEMORY_DB")
    folders = [os.environ.get("AIEWS_HOME") or Path.home() / ".aiews"] + ([Path(explicit).parent] if explicit else [])
    target = real(path)
    return any(target == real(f) or target.startswith(real(f).rstrip("\\/") + os.sep) for f in folders)


def folder() -> Path | None:
    """`<AIWS_HOME>/events`, created only inside an existing AIWS home; None when the home is missing or any part of
    the path is a link or junction. Another writer creating the folder at the same time is not an error."""
    home = Path(os.environ.get("AIWS_HOME") or Path.home() / ".aiws").absolute()
    try:
        if not unlinked_dir(home):
            return None
        events = home / "events"
        if refused(events):  # the AIEWS store and its folder stay read-only here too
            return None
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


def write_all(fd: int, data: bytes) -> None:
    view = memoryview(data)
    while view:
        written = os.write(fd, view)
        if written <= 0:
            raise OSError("short write")
        view = view[written:]


def open_record(events: Path, length: int):
    """Under the lock: an fd of the record file ready to take `length` more bytes, its (device, inode) and the offset
    where they will start, or None. It rotates first when they would pass LIMIT, and keeps a torn last line (an earlier
    disk error) apart by writing a newline first.

    Rotation renames directory entries (`os.replace`), which never follows a link, so a link put in place of a file
    is moved, never written through; every file is written only through an fd checked by `open_plain`."""
    flags = os.O_RDWR | os.O_CREAT | getattr(os, "O_BINARY", 0) | getattr(os, "O_NOFOLLOW", 0) | os.O_APPEND
    data = events / NAME
    fd = open_plain(data, flags)
    if fd is None:
        return None
    try:
        info = os.fstat(fd)
        if info.st_size and info.st_size + length + 1 > LIMIT:
            os.close(fd)
            fd = -1
            os.replace(data, events / (NAME + ".1"))
            fd = open_plain(data, flags)
            if fd is None:
                return None
            info = os.fstat(fd)
        size = info.st_size
        if size:
            os.lseek(fd, -1, os.SEEK_END)
            if os.read(fd, 1) != b"\n":
                write_all(fd, b"\n")
                size += 1
        return fd, [info.st_dev, info.st_ino], size
    except OSError:
        if fd is not None and fd >= 0:
            os.close(fd)
        return None


def write_block(events: Path, block: bytes) -> bool:
    """Append whole lines under the lock (rotating first if needed). False when it could not."""
    target = open_record(events, len(block))
    if target is None:
        return False
    fd = target[0]
    try:
        write_all(fd, block)
        return True
    finally:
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
# already one line in `<AIWS_HOME>/guard/events.log` (the guard's own log). At turn end (Stop) and at session start the
# hooks call `import_guard_log()`, which turns the log's new `deny` and `canary` lines into schema-v1 events, keeping
# each line's time. A cursor (`guard-cursor-v1.json`, beside the record) holds which log file (by file id) and how far
# it was read. Everything runs inside the record's lock, so two importers never import the same line. A batch is
# written into the cursor as pending together with the exact place it will occupy in the record (file id and offset),
# then appended, then the cursor is committed; a hook cut at any point is finished by the next import from that place,
# exactly once, whatever other events were appended after it in between.

CURSOR = "guard-cursor-v1.json"
BATCH = 50          # guard log lines converted per batch (bounded pending text and recovery work)
BATCHES = 4         # batches per call: a backlog is finished over the next turn ends
LINE_CAP = MAX_LINE * 8  # longer guard log lines are skipped whole (they are not guard events)
GUARD_KINDS = {"deny": "guard.deny", "canary": "guard.canary"}


def file_id(path: Path):
    """[device, inode] of a regular, unlinked file, or None when absent or not such a file."""
    try:
        info = os.lstat(path)
    except FileNotFoundError:
        return None
    if is_link(info) or not stat.S_ISREG(info.st_mode):
        return None
    return [info.st_dev, info.st_ino]


def ints(value, n: int) -> bool:
    return isinstance(value, list) and len(value) == n and all(type(x) is int and x >= 0 for x in value)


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
    pending = data.get("pending") if isinstance(data, dict) else None
    ok = (isinstance(data, dict) and data.get("v") == 1 and type(data.get("offset")) is int and data["offset"] >= 0
          and (data.get("file") is None or ints(data["file"], 2))
          and (pending is None or (isinstance(pending, dict) and isinstance(pending.get("block"), str)
                                   and pending["block"].isascii() and ints(pending.get("at"), 3))))
    return {k: data.get(k) for k in fresh} if ok else fresh


def write_cursor(events: Path, cursor: dict) -> None:
    """Replace the cursor atomically: a new, uniquely named temporary file (never an existing one, so nothing another
    name links to is ever truncated), renamed over it."""
    tmp = events / f"{CURSOR}.{os.getpid()}.{time.monotonic_ns()}.tmp"
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_BINARY", 0) | getattr(os, "O_NOFOLLOW", 0)
    fd = os.open(tmp, flags, 0o600)
    try:
        try:
            write_all(fd, json.dumps(cursor, ensure_ascii=True, separators=(",", ":")).encode("ascii"))
        finally:
            os.close(fd)
        # No fsync: a killed hook loses nothing the OS already took; only a power cut between the append and this
        # commit could leave an older cursor (then a batch may be imported twice). An fsync cost about 10 ms per commit.
        os.replace(tmp, events / CURSOR)
    except BaseException:
        try:
            os.remove(tmp)
        except OSError:
            pass
        raise


def finish_pending(events: Path, pending: dict) -> bool:
    """Make the record hold the pending batch exactly once, from the place it was given. True when it does."""
    block = pending["block"].encode("ascii")
    dev, ino, offset = pending["at"]
    for name in (NAME, NAME + ".1"):  # the record may have rotated since
        path = events / name
        if file_id(path) != [dev, ino]:
            continue
        with open(path, "rb") as handle:
            handle.seek(0, os.SEEK_END)
            size = handle.tell()
            handle.seek(min(offset, size))
            there = handle.read(len(block))
        if there == block:
            return True  # appended in full, whatever came after it
        if size == offset or (name == NAME and size == offset + len(there) and block.startswith(there)):
            # Nothing written yet, or a write cut short with nothing after it: complete it in place.
            fd = open_plain(path, os.O_RDWR | os.O_APPEND | getattr(os, "O_BINARY", 0)
                            | getattr(os, "O_NOFOLLOW", 0))
            if fd is None:
                return False
            try:
                write_all(fd, block[len(there):])
            finally:
                os.close(fd)
            return True
        break  # a cut prefix followed by other lines: readers skip it as a torn line; append the batch whole
    return write_block(events, block)


def guard_lines(guard: Path, cursor: dict, limit: int):
    """Up to `limit` complete new lines of the guard log after the cursor, and the cursor position after them.

    Files are told apart by (device, inode), which a rename keeps: when `events.log` became `events.log.1`, reading
    goes on in `.1` from the same offset and then `events.log` from its start. A cursor that names neither file
    (first import, or two rotations in between) reads `.1` and `events.log` from their start; one past the end of its
    file (a log truncated in place) restarts that file. A line longer than LINE_CAP is skipped whole (as b"")."""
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
            if offset > os.fstat(handle.fileno()).st_size:
                offset = 0
            handle.seek(offset)
            while len(lines) < limit:
                raw = handle.readline(LINE_CAP)
                length, long_line = len(raw), False
                while raw and not raw.endswith(b"\n") and len(raw) == LINE_CAP:  # an oversized line: find its end
                    long_line = True
                    raw = handle.readline(LINE_CAP)
                    length += len(raw)
                if not raw.endswith(b"\n"):
                    break  # a line still being written (or none): read it next time
                offset += length
                lines.append(b"" if long_line else raw)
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


def import_batch(events: Path, guard: Path | None) -> int:
    """One batch under the lock: finish a pending batch if any, else convert up to BATCH new log lines. Returns the
    number of log lines consumed (0 when there is nothing new), or -1 when it could not finish (try next time)."""
    cursor = read_cursor(events)
    if cursor["pending"]:
        if not finish_pending(events, cursor["pending"]):
            return -1
        cursor["pending"] = None
        write_cursor(events, cursor)
    if guard is None:
        return 0
    lines, (fid, offset) = guard_lines(guard, cursor, BATCH)
    if not lines:
        return 0
    block = guard_events(lines)
    if block:
        target = open_record(events, len(block))
        if target is None:
            return -1
        fd, record_id, start = target
        try:
            write_cursor(events, {"v": 1, "file": fid, "offset": offset,
                                  "pending": {"block": block.decode("ascii"), "at": record_id + [start]}})
            write_all(fd, block)  # a cut here is finished from (record_id, start) by the next import
        finally:
            os.close(fd)
    write_cursor(events, {"v": 1, "file": fid, "offset": offset, "pending": None})
    return len(lines)


def import_guard_log() -> int:
    """Import the guard log's new deny and canary lines; the number of log lines consumed. Never raises."""
    try:
        events = folder()
        if events is None:
            return 0
        guard = events.parent / "guard"
        try:
            guard = guard if unlinked_dir(guard, parents=False) else None  # never through a link or junction
        except OSError:
            guard = None
        total = 0
        for _ in range(BATCHES):
            done = locked(events, lambda: import_batch(events, guard))
            if not done or done < 0:
                break
            total += done
        return total
    except Exception:
        return 0

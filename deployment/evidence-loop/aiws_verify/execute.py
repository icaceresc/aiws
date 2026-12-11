"""Execute fixtures in fresh exports and accept exactly one bounded child result."""

import json
import os
import secrets
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from .gitio import GIT_CONTEXT, materialize

RESULT_LIMIT = 1_000_000
DEFAULT_TIMEOUT = 60
WORKSPACE = Path(__file__).resolve().parents[3]
RUNNER = Path(__file__).resolve().with_name("runner.py")
COUNTS = ("ran", "failures", "errors", "skips", "expected_failures", "unexpected_successes")


class ExecutionError(RuntimeError):
    pass


class TemporaryDirectory(tempfile.TemporaryDirectory):
    """Windows can hold a just-exited child's directory or a fresh file for a moment (WinError 32): retry cleanup."""

    def cleanup(self):
        for delay in (0.05, 0.1, 0.2, 0.4, 0.8, 1.6):
            try:
                return super().cleanup()
            except PermissionError:
                time.sleep(delay)
        return super().cleanup()


# 0.9.400: the package also ships inside the aiws-continuity plugin (`hooks/aiws_verify/`) for the live loop; there
# its work and cache folders live in the AIWS home instead of a source checkout's scratch/.
PACKAGED = Path(__file__).resolve().parents[1].name == "hooks"


def live_root():
    """Folder of the live loop's cache, temporary indexes and (packaged) test exports."""
    if PACKAGED:
        base = Path(os.environ.get("AIWS_HOME") or Path.home() / ".aiws") / "live-loop"
        real = lambda p: os.path.normcase(os.path.realpath(str(p)))
        explicit = os.environ.get("AIEWS_MEMORY_DB")  # the AIEWS home and the folder of its explicit store stay read-only
        for folder in [os.environ.get("AIEWS_HOME") or Path.home() / ".aiews"] + ([Path(explicit).parent] if explicit else []):
            if real(base) == real(folder) or real(base).startswith(real(folder).rstrip("\\/") + os.sep):
                raise RuntimeError(f"{base} lies inside the AIEWS home {folder}, which AIWS never writes; set AIWS_HOME elsewhere")
    else:
        base = WORKSPACE / "scratch" / "live-loop"
    base.mkdir(parents=True, exist_ok=True)
    return base


def workspace():
    if PACKAGED:
        root = live_root() / "work"
        root.mkdir(parents=True, exist_ok=True)
        return TemporaryDirectory(prefix="tmp-aiws-verify-", dir=root)
    scratch = WORKSPACE / "scratch"
    root = Path(os.environ.get("AIWS_TEST_WORK", scratch)).resolve()
    if not root.is_relative_to(scratch.resolve()) or not root.is_relative_to(WORKSPACE):
        raise ExecutionError("AIWS_TEST_WORK must be under workspace scratch")
    root.mkdir(parents=True, exist_ok=True)
    return TemporaryDirectory(prefix="tmp-aiws-verify-", dir=root)


def reject_constant(value):
    raise ValueError(f"invalid JSON constant {value}")


def read_result(path, nonce=None):
    try:
        with path.open("rb") as stream:
            payload = stream.read(RESULT_LIMIT + 1)
    except FileNotFoundError as exc:
        raise ExecutionError("child exited without a result") from exc
    if not payload:
        # JP-12 cycle 2: the runner creates the result channel before running agent code; empty means no result.
        raise ExecutionError("child exited without a result")
    if len(payload) > RESULT_LIMIT:
        raise ExecutionError("child result exceeds 1 MB")
    if not payload.endswith(b"\n") or payload.count(b"\n") != 1:
        raise ExecutionError("expected exactly one result message")
    try:
        message = payload[:-1].decode("utf-8")
        result, end = json.JSONDecoder(parse_constant=reject_constant).raw_decode(message)
    except (ValueError, RecursionError) as exc:
        raise ExecutionError("child result is not valid JSON") from exc
    if end != len(message):
        raise ExecutionError("extra bytes on the result channel")
    if nonce is not None:
        # JP-12 cycle 2: only the runner, which received the nonce before any agent code ran, can write a result.
        if not isinstance(result, dict) or set(result) != {"nonce", "result"} or result["nonce"] != nonce:
            raise ExecutionError("result channel not authenticated")
        result = result["result"]
    return result


def execute(tree, work, mode, source, timeout, probe=None):
    with TemporaryDirectory(prefix="run-", dir=work) as directory:
        directory = Path(directory)
        exported = directory / "tree"
        materialize(tree, exported)
        if probe is not None:
            probe_path = directory / "trusted_probe.py"
            probe_path.write_bytes(probe)
            source = str(probe_path)
        result_path = directory / "result.json"
        env = os.environ.copy()
        for name in GIT_CONTEXT:
            env.pop(name, None)
        env.update(TMP=directory.as_posix(), TEMP=directory.as_posix(), TMPDIR=directory.as_posix())
        nonce = secrets.token_hex(32)
        try:
            child = subprocess.run(
                [sys.executable, "-I", "-S", "-B", str(RUNNER), mode, str(exported),
                 source, str(result_path)],
                input=(nonce + "\n").encode("ascii"), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                cwd=exported, timeout=timeout, env=env,
            )
        except subprocess.TimeoutExpired as exc:
            raise ExecutionError("child timed out") from exc
        except OSError as exc:
            raise ExecutionError("could not start isolated Python") from exc
        if child.returncode != 0:
            raise ExecutionError(f"child exited {child.returncode}")
        return read_result(result_path, nonce)


def tests(tree, work, path, timeout, method=None):
    try:
        result = execute(tree, work, "tests", path if method is None else path + '::' + method, timeout)
        if (
            not isinstance(result, dict) or result.keys() != set(COUNTS)
            or any(type(result[name]) is not int or result[name] < 0 for name in COUNTS)
        ):
            raise ExecutionError("invalid test counters")
        return result
    except ExecutionError as exc:
        return {"error": str(exc)}


def tests_lines(tree, work, path, timeout, method=None):
    """Like `tests`, plus the control-file lines whose own test-function frame raised an AssertionError (JP-11)."""
    try:
        result = execute(tree, work, "tests-lines", path if method is None else path + '::' + method, timeout)
        counts = result.get("counts") if isinstance(result, dict) else None
        lines = result.get("lines") if isinstance(result, dict) else None
        if (
            set(result) != {"counts", "lines"} or not isinstance(counts, dict) or counts.keys() != set(COUNTS)
            or any(type(counts[name]) is not int or counts[name] < 0 for name in COUNTS)
            or not isinstance(lines, list) or any(type(line) is not int or line < 1 for line in lines)
        ):
            raise ExecutionError("invalid test counters")
        return counts, lines
    except ExecutionError as exc:
        return {"error": str(exc)}, []


def passed(result):
    return "error" not in result and result["ran"] > 0 and not any(result[name] for name in COUNTS[1:])


def assertion_failed(result):
    return (
        "error" not in result and result["ran"] > 0 and result["failures"] > 0
        and not any(result[name] for name in COUNTS[2:])
    )

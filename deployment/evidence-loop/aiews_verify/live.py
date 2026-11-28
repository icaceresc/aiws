"""Live Evidence Loop (0.9.400): the registered controls act on work that is not committed yet.

The trusted base is the repository's HEAD. The candidate is a commit object built from the index (`staged`: what a
commit would record) or from the working tree (`worktree`: tracked and not-ignored files) through a temporary index.
Git writes only the new objects; no ref, index or file of the repository changes. Then `check(HEAD, candidate)` runs,
the same verification CI, `integrate` and the pre-receive gate use. A repository without a registry at HEAD
(`evidence/controls/`), or a candidate equal to HEAD, is SKIP. Results are cached by (HEAD, candidate tree, verifier
digest), so an unchanged tree is never checked twice.

Two places act on it:
  * `pre-commit` (Git hook, any agent): `install-precommit --repo R` writes R's `.git/hooks/pre-commit`; a FAIL refuses
    the commit. The AIEWS guard denies `--no-verify`, so an agent cannot skip it with a flag.
  * turn end (agent hook): `live-stop` reports a FAIL on the working tree once per tree, before the agent commits.
    A check that does not finish within its wait goes on in the background and fills the cache; the next turn end
    reports it.
"""

import hashlib
import json
import os
import shlex
import stat
import subprocess
import sys
import time
from pathlib import Path

from . import identity
from .execute import live_root
from .gitio import GIT_CONTEXT, GitError, Repository, git
from .registry import REGISTRY, RegistryError, registry
from .verify import EXIT, check

HOOK_MARK = "# AIEWS live evidence loop pre-commit (0.9.400)"
LIVE_ENV = "AIEWS_LIVE_LOOP"


def off():
    return os.environ.get(LIVE_ENV, "").strip().lower() in ("0", "off", "false", "disabled")


def user_git(root, *args, index=None):
    """Git with the user's own configuration (autocrlf, excludes), so the candidate holds the bytes a commit would."""
    env = {k: v for k, v in os.environ.items() if k not in GIT_CONTEXT}
    env.update(GIT_TERMINAL_PROMPT="0", GIT_OPTIONAL_LOCKS="0")
    if index:
        env["GIT_INDEX_FILE"] = str(index)
    done = subprocess.run(["git", "-C", str(root), "-c", "core.fsmonitor=false", *args], capture_output=True, env=env,
                          timeout=60)
    if done.returncode:
        raise GitError(f"git {args[0]} exited {done.returncode}: {done.stderr.decode('utf-8', 'replace')[:300]}")
    return done.stdout.decode("utf-8", "replace").strip()


def candidate(repo, mode):
    """(head, candidate commit or None when nothing changed, candidate tree)."""
    head = repo.resolve("HEAD")
    head_tree = user_git(repo.root, "rev-parse", f"{head}^{{tree}}")
    if mode == "staged":
        # In a pre-commit hook Git names the index being committed in GIT_INDEX_FILE: a temporary one for
        # `commit -a` and `commit <path>`, while the real index stays locked. Check exactly that one.
        hook_index = os.environ.get("GIT_INDEX_FILE")
        if hook_index and not os.path.isabs(hook_index):
            hook_index = str(repo.root / hook_index)
        tree = user_git(repo.root, "write-tree", index=hook_index)
    else:
        work = live_root() / "index"
        work.mkdir(parents=True, exist_ok=True)
        index = work / f"index-{os.getpid()}-{time.monotonic_ns()}"
        try:
            user_git(repo.root, "read-tree", head, index=index)
            user_git(repo.root, "add", "-A", "--", ".", index=index)
            tree = user_git(repo.root, "write-tree", index=index)
        finally:
            for leftover in (index, index.with_name(index.name + ".lock")):
                try:
                    leftover.unlink()
                except OSError:
                    pass
    if tree == head_tree:
        return head, None, tree
    env = {"GIT_AUTHOR_NAME": "AIEWS live loop", "GIT_AUTHOR_EMAIL": "live-loop@aiews.invalid",
           "GIT_AUTHOR_DATE": "2000-01-01T00:00:00Z", "GIT_COMMITTER_NAME": "AIEWS live loop",
           "GIT_COMMITTER_EMAIL": "live-loop@aiews.invalid", "GIT_COMMITTER_DATE": "2000-01-01T00:00:00Z"}
    commit = git(repo.root, "commit-tree", tree, "-p", head, "-m", "AIEWS live candidate (not a branch)",
                 env=dict(repo.env, **env)).stdout.decode("ascii").strip()
    return head, commit, tree


def summary(result):
    """The decision without the bulky stage details."""
    return {"verdict": result.get("verdict"), "findings": result.get("findings", [])[:20],
            "base_commit": result.get("base_commit"), "candidate_commit": result.get("candidate_commit"),
            "verifier_version": result.get("verifier_version"), "verifier_sha256": result.get("verifier_sha256")}


def cache_file(head, tree):
    key = hashlib.sha256(f"{head}\n{tree}\n{identity()['verifier_sha256']}".encode("ascii")).hexdigest()[:32]
    return live_root() / "cache" / f"{key}.json"


def live_check(root, mode="worktree", timeout=60):
    """(exit code, summary). SKIP is exit 0."""
    repo = Repository(root)
    try:
        if not registry(repo.tree(repo.resolve("HEAD"))):
            return 0, {"verdict": "SKIP", "reason": f"no registered controls at HEAD ({REGISTRY})"}
    except RegistryError as exc:
        return 0, {"verdict": "SKIP", "reason": f"registry at HEAD unreadable: {exc}"}
    head, commit, tree = candidate(repo, mode)
    if commit is None:
        return 0, {"verdict": "SKIP", "reason": "no change against HEAD", "base_commit": head}
    cached = cache_file(head, tree)
    running = cached.with_suffix(".running")
    if cached.is_file():
        try:
            result = json.loads(cached.read_text(encoding="utf-8"))
            return EXIT.get(result.get("verdict"), 2), dict(result, cached=True, tree=tree)
        except (OSError, ValueError):
            pass
    if mode == "worktree" and not claim(running):
        return 0, {"verdict": "SKIP", "reason": "a check of this tree is already running", "tree": tree}
    try:
        code, full = check(repo, head, commit, timeout)
    finally:
        if mode == "worktree":
            try:
                running.unlink()
            except OSError:
                pass
    result = dict(summary(full), tree=tree, mode=mode)
    if code in (0, 1, 3) and not infrastructural(result):  # verifier errors and timeouts are never cached
        cached.parent.mkdir(parents=True, exist_ok=True)
        temp = cached.with_name(cached.name + f".{os.getpid()}.tmp")
        temp.write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8")
        os.replace(temp, cached)
    return code, result


INFRASTRUCTURE = ("timed out", "timeout", "without a result", "ExecutionError", "TimeoutExpired", "verifier")


def infrastructural(result):
    """A FAIL that may come from the machine (a timeout, a child without a result), not from the code."""
    return any(f.get("level") == "FAIL" and (f.get("id") == "verifier" or any(
        word in str(f.get("detail", "")) for word in INFRASTRUCTURE)) for f in result.get("findings", []))


def claim(running, stale=600):
    """Take the per-tree 'check running' marker; a marker older than `stale` seconds is taken over."""
    running.parent.mkdir(parents=True, exist_ok=True)
    try:
        if running.exists() and time.time() - running.stat().st_mtime > stale:
            running.unlink()
        handle = os.open(running, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    except FileExistsError:
        return False
    except OSError:
        return True  # no marker possible: check anyway
    with os.fdopen(handle, "w") as out:
        out.write(str(os.getpid()))
    return True


def notice(result):
    """The message an agent reads when a registered control fails on its work."""
    lines = [f"- {f.get('id')}: {f.get('detail')}" for f in result.get("findings", []) if f.get("level") == "FAIL"]
    marker = "AIEWS-LIVE " + (result.get("tree") or "")[:12]
    return (f"AIEWS live evidence loop [{marker}]: your uncommitted work fails a registered control, an error this "
            "project already fixed once (evidence/controls/). Fix the production code; do not edit, skip or "
            "unregister the control. The pre-commit gate refuses this state.\n" + "\n".join(lines[:10]))


def transcript_has(payload, marker):
    path = payload.get("transcript_path") or payload.get("transcriptPath")
    if not isinstance(path, str) or not os.path.isabs(path):
        return False
    try:
        info = os.lstat(path)
        if not stat.S_ISREG(info.st_mode):
            return False
        with open(path, "rb") as handle:
            handle.seek(0, os.SEEK_END)
            handle.seek(max(0, handle.tell() - 1024 * 1024))
            return marker.encode("ascii") in handle.read()
    except OSError:
        return False


LOOP_VERDICTS = ("PASS", "REVIEW", "FAIL", "SKIP", "ERROR")


def record_verdict(verdict, where, channel="cli"):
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
        spec = importlib.util.spec_from_file_location("_aiews_events_v1", source)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        module.record("loop.verdict", channel, verdict=verdict if verdict in LOOP_VERDICTS else "ERROR", where=where)
    except Exception:
        pass


def live_stop(root, payload, wait=6.0, channel="unknown"):
    """Turn-end text for `root` (empty when nothing to say). The check runs in its own process: if it is not done
    within `wait` seconds it keeps going in the background and fills the cache for the next turn end."""
    if off() or not (Path(root) / REGISTRY).is_dir():
        return ""
    if payload.get("stop_hook_active") or payload.get("continuation_active") or payload.get("continuationActive"):
        return ""  # at most one forced continuation per turn; the pre-commit gate still refuses the commit
    args = [sys.executable, "-I", "-S", "-B", str(Path(__file__).with_name("__main__.py")), "live-check", "--repo",
            str(root), "--worktree"]
    flags = 0
    if os.name == "nt":
        flags = subprocess.CREATE_NEW_PROCESS_GROUP | getattr(subprocess, "CREATE_NO_WINDOW", 0)
    child = subprocess.Popen(args, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, stdin=subprocess.DEVNULL,
                             creationflags=flags, start_new_session=os.name != "nt")
    try:
        out, _ = child.communicate(timeout=wait)
    except subprocess.TimeoutExpired:
        return ""  # still running; it caches its result and the next turn end reports it
    try:
        result = json.loads(out.decode("utf-8")) if child.returncode in (0, 1, 3) else {"verdict": "ERROR"}
    except ValueError:
        result = {"verdict": "ERROR"}
    text = notice(result) if child.returncode == 1 and result.get("verdict") == "FAIL" else ""
    if text and transcript_has(payload, text.split("]")[0].split("[")[1]):
        text = ""
    # The verdict goes to the event record only now, after the check finished within its wait and the notice is
    # decided, so a slow record can never cost the check its time or the agent its notice.
    record_verdict(result.get("verdict"), "turn-end", channel)
    return text


PRECOMMIT = """#!/bin/sh
{mark}
# Runs the registered controls of this repository on what is about to be committed. Installed by
# `aiews_verify install-precommit`; remove this file to uninstall. FAIL refuses the commit; a verifier error or a
# missing interpreter or verifier prints a warning and lets the commit through (the CI and pre-receive gates remain).
if [ -x {python} ] && [ -f {cli} ]; then
    {python} -I -S -B {cli} live-check --repo . --staged --brief
    code=$?
    if [ "$code" -eq 1 ]; then
        echo "AIEWS live evidence loop: a registered control fails on the staged changes; commit refused." >&2
        exit 1
    fi
    if [ "$code" -eq 2 ]; then
        echo "AIEWS live evidence loop: verifier error; commit allowed, CI still checks it." >&2
    fi
    exit 0
fi
echo "AIEWS live evidence loop: verifier not found ({cli}); commit allowed." >&2
exit 0
"""


def install_precommit(root, python=None):
    repo = Repository(root)
    env = {k: v for k, v in os.environ.items() if k not in GIT_CONTEXT}
    custom = subprocess.run(["git", "-C", str(repo.root), "config", "--get", "core.hooksPath"], capture_output=True,
                            env=env, timeout=60)
    if custom.returncode == 0:
        raise GitError("this repository sets core.hooksPath; install the pre-commit hook there by hand")
    hooks = Path(user_git(repo.root, "rev-parse", "--path-format=absolute", "--git-path", "hooks"))
    target = hooks / "pre-commit"
    if target.exists() and HOOK_MARK not in target.read_text(encoding="utf-8", errors="replace"):
        raise GitError(f"{target} exists and was not written by AIEWS; merge it by hand")
    python = Path(python or sys.executable).resolve().as_posix()
    cli = Path(__file__).resolve().with_name("__main__.py").as_posix()
    hooks.mkdir(parents=True, exist_ok=True)
    target.write_text(PRECOMMIT.format(mark=HOOK_MARK, python=shlex.quote(python), cli=shlex.quote(cli)),
                      encoding="utf-8", newline="\n")
    target.chmod(target.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
    return target

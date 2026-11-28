"""Tests for the AIEWS local event record, schema v1 (0.9.500 step 5). Run: python -B deployment/continuity/test_aiews_events.py

Every kind is produced by its real emitter in a scripted fixture (guard deny, canary and exposure; report-check
verdict; live-loop verdict from the packaged layout; session start through both entries), then the record is checked
for data it must never hold, for complete lines under concurrent writers with rotation, and for controls whose result
does not change when the writer fails.
"""
from __future__ import annotations

import json
import os
import secrets
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
PLUGIN = HERE / "aiews-continuity"
HOOKS = PLUGIN / "hooks"
LOOP = HERE.parent / "evidence-loop" / "aiews_verify"
sys.path.insert(0, str(HOOKS))
import aiews_events as E  # noqa: E402

VERSION = json.loads((PLUGIN / ".claude-plugin" / "plugin.json").read_text(encoding="utf-8"))["version"]


def lines(home: Path) -> list[bytes]:
    folder = home / "events"
    out = []
    for name in (E.NAME + ".1", E.NAME):
        if (folder / name).is_file():
            out += (folder / name).read_bytes().splitlines()
    return out


def events(home: Path) -> list[dict]:
    return [json.loads(line) for line in lines(home)]


def git(repo: Path, *args: str) -> str:
    return subprocess.run(["git", "-c", "user.email=t@example.invalid", "-c", "user.name=t", "-c", "core.autocrlf=false",
                           *args], cwd=repo, capture_output=True, text=True, check=True).stdout.strip()


class Schema(unittest.TestCase):
    def test_closed_fields_enums_and_saturating_counters(self):
        ok = E.build("report.verdict", "cli", {"verdict": "REVIEW", "fail": 0, "review": 2}, at="2026-11-28T12:00:00Z",
                     version="0.9.500")
        self.assertEqual(ok, {"v": 1, "at": "2026-11-28T12:00:00Z", "kind": "report.verdict", "channel": "cli",
                              "aiews": "0.9.500", "verdict": "REVIEW", "fail": 0, "review": 2})
        self.assertEqual(E.build("guard.exposure", "codex", {"vars": 100000, "notified": True})["vars"], 4096)
        self.assertEqual(E.build("guard.canary", "somebody", {})["channel"], "unknown")
        for kind, fields in (("guard.deny", {"rule": "rm -rf /"}),                      # not an enum value
                             ("guard.deny", {"rule": "hook-bypass", "cmd": "x"}),       # an extra field
                             ("guard.deny", {}),                                        # a missing field
                             ("guard.exposure", {"vars": 0, "notified": True}),        # below the range
                             ("guard.exposure", {"vars": True, "notified": True}),     # bool is not an int
                             ("guard.exposure", {"vars": "3", "notified": True}),
                             ("guard.exposure", {"vars": 1, "notified": 1}),           # int is not a bool
                             ("loop.verdict", {"verdict": "pass", "where": "turn-end"}),
                             ("free.text", {})):
            self.assertIsNone(E.build(kind, "codex", fields), (kind, fields))
        for bad in ({**ok, "extra": 1}, {**ok, "v": True}, {**ok, "aiews": "0.9.500-dev"}, {**ok, "at": "today"},
                    dict(reversed(list(ok.items()))), {**ok, "review": 10000}):
            self.assertFalse(E.valid(bad), bad)
        self.assertTrue(E.valid(ok))
        self.assertTrue(all(isinstance(v, (int, bool, str)) for v in ok.values()))


class Emitters(unittest.TestCase):
    """One scripted fixture per event kind, each through its real emitter, plus the exclusion proof."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="aiews-events-"))
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.home = self.tmp / "home" / ".aiews"
        self.home.mkdir(parents=True)
        mark = secrets.token_hex(6)
        # Data no event may hold: written into payloads, paths, environment and transcripts below.
        self.secret = "EvProbe" + secrets.token_hex(12)
        self.forbidden = {"cmd": f"SENTINEL-CMD-{mark}", "sid": f"SENTINEL-SID-{mark}", "cwd": f"SENTINEL-CWD-{mark}",
                          "transcript": f"SENTINEL-TRANSCRIPT-{mark}", "var": "EVENTS_PROBE_TOKEN",
                          "value": self.secret, "tmp": str(self.tmp), "user": str(Path.home())}
        self.repo = self.tmp / self.forbidden["cwd"] / "repo"
        self.repo.mkdir(parents=True)
        git(self.repo, "init", "-q")
        (self.repo / "a.txt").write_text("a\n", encoding="utf-8")
        git(self.repo, "add", "a.txt")
        git(self.repo, "commit", "-qm", "base")
        self.base = git(self.repo, "rev-parse", "HEAD")
        (self.repo / "a.txt").write_text("b\n", encoding="utf-8")
        git(self.repo, "commit", "-qam", "change")

    def env(self, **extra) -> dict:
        env = {k: v for k, v in os.environ.items() if not k.startswith("AIEWS_")}
        env.update({"AIEWS_HOME": str(self.home), "AIEWS_MEMORY_DB": str(self.tmp / "memory" / "memory.db")})
        env.update(extra)
        return env

    def run_py(self, args, payload=None, env=None, isolated=False):
        flags = ["-I", "-S", "-B"] if isolated else ["-B"]
        return subprocess.run([sys.executable, *flags, *map(str, args)], input=json.dumps(payload) if payload else "",
                              capture_output=True, text=True, env=env or self.env(), cwd=self.repo, timeout=120)

    def payload(self, command: str) -> dict:
        return {"session_id": self.forbidden["sid"], "cwd": str(self.repo), "tool_name": "Bash",
                "tool_input": {"command": f"{command} # {self.forbidden['cmd']}"}}

    def packaged(self) -> Path:
        """The distribution layout: hooks/aiews_events.py beside hooks/aiews_verify/, with a manifest."""
        plugin = self.tmp / "plugin"
        shutil.copytree(LOOP, plugin / "hooks" / "aiews_verify", ignore=shutil.ignore_patterns("__pycache__"))
        shutil.copy2(HOOKS / "aiews_events.py", plugin / "hooks" / "aiews_events.py")
        shutil.copytree(PLUGIN / ".claude-plugin", plugin / ".claude-plugin")
        return plugin / "hooks" / "aiews_verify" / "__main__.py"

    def test_every_kind_from_its_emitter_and_nothing_it_must_not_hold(self):
        guard = HOOKS / "aiews_guard.py"
        deny = self.run_py([guard, "pre-tool", "--runtime", "codex"], self.payload("git commit --no-verify -m x"))
        self.assertIn("hook-bypass", deny.stdout)
        canary = self.run_py([guard, "pre-tool", "--runtime", "claude"], self.payload("aiews-guard-canary"))
        self.assertIn("liveness check", canary.stdout)
        transcript = self.tmp / "transcript.jsonl"
        transcript.write_text(json.dumps({"text": f"{self.forbidden['transcript']} {self.secret}"}) + "\n",
                              encoding="utf-8")
        exposure = self.run_py([guard, "stop", "--runtime", "antigravity"],
                               {"conversationId": self.forbidden["sid"], "transcriptPath": str(transcript),
                                "cwd": str(self.repo)}, env=self.env(EVENTS_PROBE_TOKEN=self.secret))
        self.assertIn("EVENTS_PROBE_TOKEN", exposure.stdout)  # the agent is told the name; the record is not
        report = self.run_py([HOOKS / "aiews_report.py", "check", "--repo", self.repo, "--base", self.base, "--head",
                              "HEAD", "--files", "a.txt"])
        self.assertTrue(report.stdout.startswith("PASS"), report.stdout)
        main = self.packaged()
        # Turn end (Antigravity's entry): the parent records the verdict after its child check returned. An empty
        # controls folder lets the turn end run the check, which finds no registry at HEAD: SKIP.
        (self.repo / "evidence" / "controls").mkdir(parents=True)
        self.assertEqual(self.run_py([main, "live-stop", "--runtime", "antigravity"], {"cwd": str(self.repo)},
                                     isolated=True).returncode, 0)
        (self.repo / "evidence" / "controls").rmdir()
        (self.repo / "evidence").rmdir()
        # The pre-commit gate's call (`--staged --brief`), and the plain check, which records nothing.
        for args in (["--staged", "--brief"], ["--worktree"]):
            self.assertEqual(self.run_py([main, "live-check", "--repo", self.repo, *args], isolated=True).returncode, 0)
        start = {"session_id": self.forbidden["sid"], "cwd": str(self.repo)}
        self.assertEqual(self.run_py([HOOKS / "aiews_hook.py", "session-start", "--runtime", "codex"], start).returncode, 0)
        self.assertEqual(self.run_py([HOOKS / "aiews_continuity.py", "session-start", "--runtime", "antigravity"],
                                     {"workspacePaths": [str(self.repo)]}).returncode, 0)

        got = [{k: v for k, v in e.items() if k != "at"} for e in events(self.home)]
        common = {"v": 1, "aiews": VERSION}
        self.assertEqual(got, [
            {**common, "kind": "guard.deny", "channel": "codex", "rule": "hook-bypass"},
            {**common, "kind": "guard.canary", "channel": "claude"},
            {**common, "kind": "guard.exposure", "channel": "antigravity", "vars": 1, "notified": True},
            {**common, "kind": "report.verdict", "channel": "cli", "verdict": "PASS", "fail": 0, "review": 0},
            {**common, "kind": "loop.verdict", "channel": "antigravity", "verdict": "SKIP", "where": "turn-end"},
            {**common, "kind": "loop.verdict", "channel": "cli", "verdict": "SKIP", "where": "pre-commit"},
            {**common, "kind": "session.start", "channel": "codex"},
            {**common, "kind": "session.start", "channel": "antigravity"},
        ])
        for event in events(self.home):
            self.assertTrue(E.valid(event), event)
        raw = b"\n".join(lines(self.home))
        for label, text in self.forbidden.items():
            for form in {text, text.replace("\\", "\\\\"), text.replace("\\", "/")}:
                self.assertNotIn(form.encode("utf-8"), raw, label)
        self.assertTrue(raw.isascii())
        self.assertNotIn(b"git", raw)  # no command word of the denied command either
        # The guard's own log keeps its fields (cwd, session, variable names), unchanged by the record.
        self.assertIn(self.forbidden["sid"], (self.home / "guard" / "events.log").read_text(encoding="utf-8"))

    def test_the_standalone_evidence_loop_records_nothing(self):
        done = self.run_py([LOOP / "__main__.py", "live-check", "--repo", self.repo, "--staged", "--brief"],
                           isolated=True)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertFalse((self.home / "events").exists())

    def test_the_writer_is_loaded_by_its_path_never_by_module_name(self):
        """Review round 1 of PR #49: a module named aiews_events elsewhere on sys.path must never run."""
        shadow = self.tmp / "shadow"
        shadow.mkdir()
        (shadow / "aiews_events.py").write_text("print('SHADOW')\ndef record(*a, **k):\n    print('SHADOW')\n",
                                                encoding="utf-8")
        payload = self.payload("git commit --no-verify -m x")
        guard = HOOKS / "aiews_guard.py"
        plain = self.run_py([guard, "pre-tool", "--runtime", "codex"], payload)
        shadowed = self.run_py([guard, "pre-tool", "--runtime", "codex"], payload, env=self.env(PYTHONPATH=str(shadow)))
        self.assertEqual(shadowed.stdout, plain.stdout)
        self.assertNotIn("SHADOW", shadowed.stdout + shadowed.stderr)
        self.assertEqual(len(events(self.home)), 2)  # both from the real writer beside the guard
        copy = self.tmp / "hooks-without-writer"  # a hooks folder without the writer: same answer, no event
        copy.mkdir()
        shutil.copy2(guard, copy / "aiews_guard.py")
        alone = self.run_py([copy / "aiews_guard.py", "pre-tool", "--runtime", "codex"], payload,
                            env=self.env(PYTHONPATH=str(shadow)))
        self.assertEqual(alone.stdout, plain.stdout)
        self.assertEqual(len(events(self.home)), 2)

    def test_a_review_verdict_at_turn_end_is_recorded_as_review(self):
        """Review round 2 of PR #49: the check's exit 3 (REVIEW) was recorded as ERROR."""
        main = self.packaged()
        (self.repo / "evidence" / "controls").mkdir(parents=True)
        script = self.tmp / "review_child.py"
        script.write_text(
            "import json, subprocess, sys\n"
            f"sys.path.insert(0, {str(main.parent.parent)!r})\n"
            "from aiews_verify import live\n"
            "class Child:\n"
            "    returncode = 3\n"
            "    def __init__(self, *a, **k): pass\n"
            "    def communicate(self, timeout=None):\n"
            "        return json.dumps({'verdict': 'REVIEW', 'findings': []}).encode(), b''\n"
            "live.subprocess.Popen = Child\n"
            f"print(repr(live.live_stop({str(self.repo)!r}, {{}}, wait=5, channel='codex')))\n", encoding="utf-8")
        done = self.run_py([script])
        self.assertEqual(done.stdout.strip(), "''", done.stderr)  # no notice for REVIEW
        got = [{k: v for k, v in e.items() if k != "at"} for e in events(self.home)]
        self.assertEqual(got, [{"v": 1, "kind": "loop.verdict", "channel": "codex", "aiews": VERSION,
                                "verdict": "REVIEW", "where": "turn-end"}])

    def test_session_start_outside_a_repository_is_recorded_on_every_channel(self):
        outside = self.tmp / "no-repo"
        outside.mkdir()
        self.run_py([HOOKS / "aiews_hook.py", "session-start", "--runtime", "codex"], {"cwd": str(outside)})
        self.run_py([HOOKS / "aiews_continuity.py", "session-start", "--runtime", "antigravity"],
                    {"workspacePaths": [str(outside)]})
        self.assertEqual([(e["kind"], e["channel"]) for e in events(self.home)],
                         [("session.start", "codex"), ("session.start", "antigravity")])

    def test_a_paused_continuity_records_no_session_start(self):
        start = {"session_id": "s", "cwd": str(self.repo)}
        for entry, runtime, payload in ((HOOKS / "aiews_hook.py", "claude", start),
                                        (HOOKS / "aiews_continuity.py", "antigravity", {"workspacePaths": [str(self.repo)]})):
            self.run_py([entry, "session-start", "--runtime", runtime], payload, env=self.env(AIEWS_CONTINUITY="off"))
        self.assertEqual(events(self.home), [])

    def test_a_failing_writer_never_changes_a_control_result(self):
        guard = HOOKS / "aiews_guard.py"
        payload = self.payload("git commit --no-verify -m x")
        healthy = self.run_py([guard, "pre-tool", "--runtime", "codex"], payload)
        self.assertEqual(len(events(self.home)), 1)
        shutil.rmtree(self.home / "events")
        (self.home / "events").write_text("not a folder", encoding="utf-8")  # the record cannot be written
        broken = self.run_py([guard, "pre-tool", "--runtime", "codex"], payload)
        absent = self.run_py([guard, "pre-tool", "--runtime", "codex"], payload,
                             env=self.env(AIEWS_HOME=str(self.tmp / "no-such-home")))
        for other in (broken, absent):
            self.assertEqual((other.returncode, other.stdout, other.stderr),
                             (healthy.returncode, healthy.stdout, healthy.stderr))
        report = [HOOKS / "aiews_report.py", "check", "--repo", self.repo, "--base", self.base, "--head", "HEAD",
                  "--files", "a.txt"]
        absent_home = self.env(AIEWS_HOME=str(self.tmp / "no-such-home"))  # never "": that means the real ~/.aiews
        self.assertEqual(self.run_py(report).stdout, self.run_py(report, env=absent_home).stdout)
        self.assertFalse((self.tmp / "no-such-home").exists())  # never creates the AIEWS home


class Writer(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="aiews-events-w-"))
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.home = self.tmp / ".aiews"
        self.home.mkdir()
        self.saved = os.environ.get("AIEWS_HOME")
        os.environ["AIEWS_HOME"] = str(self.home)
        self.addCleanup(self.restore)

    def restore(self):
        if self.saved is None:
            os.environ.pop("AIEWS_HOME", None)
        else:
            os.environ["AIEWS_HOME"] = self.saved

    def test_a_torn_last_line_stays_apart_and_is_skipped_by_a_reader(self):
        (self.home / "events").mkdir()
        (self.home / "events" / E.NAME).write_bytes(b'{"v":1,"at":"2026-11-')  # an earlier write cut by a disk error
        self.assertTrue(E.record("guard.canary", "codex"))
        parsed = []
        for line in (self.home / "events" / E.NAME).read_bytes().splitlines():
            try:
                parsed.append(json.loads(line))
            except ValueError:
                continue
        self.assertEqual([e["kind"] for e in parsed if E.valid(e)], ["guard.canary"])

    def test_a_linked_events_folder_is_never_written_through(self):
        target = self.tmp / "elsewhere"
        target.mkdir()
        try:
            if os.name == "nt":
                subprocess.run(["cmd", "/c", "mklink", "/J", str(self.home / "events"), str(target)], check=True,
                               capture_output=True)  # a junction needs no privilege
            else:
                os.symlink(target, self.home / "events", target_is_directory=True)
        except (OSError, subprocess.CalledProcessError):
            self.skipTest("no directory link available")
        self.assertFalse(E.record("guard.canary", "codex"))
        self.assertEqual(list(target.iterdir()), [])

    def test_a_held_lock_drops_only_that_event(self):
        (self.home / "events").mkdir()
        fd = os.open(self.home / "events" / "events-v1.lock", os.O_RDWR | os.O_CREAT | getattr(os, "O_BINARY", 0))
        try:
            self.assertTrue(E.lock(fd))
            holder = subprocess.run([sys.executable, "-B", "-c", (
                f"import sys; sys.path.insert(0, {str(HOOKS)!r}); import aiews_events as E; "
                "print(E.record('guard.canary', 'codex'))")], capture_output=True, text=True,
                env={**os.environ, "AIEWS_HOME": str(self.home)}, timeout=60)
            self.assertEqual(holder.stdout.strip(), "False")  # another writer holds the lock: skipped, not blocked
        finally:
            E.unlock(fd)
            os.close(fd)
        self.assertTrue(E.record("guard.canary", "codex"))

    def test_a_linked_ancestor_or_a_hard_linked_file_is_never_written_through(self):
        real = self.tmp / "real-parent"
        (real / ".aiews").mkdir(parents=True)
        link = self.tmp / "linked-parent"
        try:
            if os.name == "nt":
                subprocess.run(["cmd", "/c", "mklink", "/J", str(link), str(real)], check=True, capture_output=True)
            else:
                os.symlink(real, link, target_is_directory=True)
        except (OSError, subprocess.CalledProcessError):
            self.skipTest("no directory link available")
        os.environ["AIEWS_HOME"] = str(link / ".aiews")  # the home itself is a plain folder; its parent is a link
        self.assertFalse(E.record("guard.canary", "codex"))
        self.assertFalse((real / ".aiews" / "events").exists())
        os.environ["AIEWS_HOME"] = str(self.home)
        self.assertTrue(E.record("guard.canary", "codex"))
        outside = self.tmp / "outside.jsonl"
        os.link(self.home / "events" / E.NAME, outside)  # the record's file now has a second hard link
        before = outside.read_bytes()
        self.assertFalse(E.record("guard.canary", "codex"))
        self.assertEqual(outside.read_bytes(), before)

    def test_an_events_folder_created_by_another_writer_is_used(self):
        (self.home / "events").mkdir()  # as if another writer won the race to create it
        self.assertTrue(E.record("guard.canary", "codex"))
        self.assertIsNone(E.build("session.start", "codex", {}, version="0.9.500\n"))  # formats must match whole
        self.assertFalse(E.valid({"v": 1, "at": "2026-11-28T12:00:00Z\n", "kind": "guard.canary", "channel": "codex",
                                  "aiews": "0.9.500"}))

    def test_concurrent_writers_keep_whole_lines_and_rotation_keeps_the_limit(self):
        limit, procs, each = 4096, 8, 150
        script = (f"import sys; sys.path.insert(0, {str(HOOKS)!r}); import aiews_events as E; E.LIMIT = {limit}\n"
                  f"print(sum(E.record('guard.deny', 'codex', rule='hook-bypass') for _ in range({each})))")
        # First, without contention, enough events to rotate at least once, so both files exist whatever the race.
        sys.path.insert(0, str(HOOKS))
        saved, E.LIMIT = E.LIMIT, limit
        try:
            self.assertTrue(all(E.record("guard.deny", "codex", rule="hook-bypass") for _ in range(60)))
        finally:
            E.LIMIT = saved
        self.assertTrue((self.home / "events" / (E.NAME + ".1")).is_file())
        running = [subprocess.Popen([sys.executable, "-B", "-c", script], stdout=subprocess.PIPE, text=True,
                                    env={**os.environ, "AIEWS_HOME": str(self.home)}) for _ in range(procs)]
        written = [int(p.communicate(timeout=180)[0].strip()) for p in running]
        written.append(60)
        folder = self.home / "events"
        for name in (E.NAME, E.NAME + ".1"):
            data = (folder / name).read_bytes()
            self.assertLessEqual(len(data), limit, name)
            self.assertTrue(data.endswith(b"\n"), name)
            for line in data.splitlines():
                self.assertTrue(E.valid(json.loads(line)), line)  # every kept line is whole and valid
        kept = len(lines(self.home))
        self.assertLessEqual(kept, sum(written))  # rotation drops only whole older lines
        if os.environ.get("AIEWS_EVENTS_REPORT") == "1":
            print(json.dumps({"attempted": procs * each, "written": sum(written), "kept_after_rotation": kept}),
                  file=sys.stderr)


REAL_EVENTS = Path.home() / ".aiews" / "events"
_REAL_BEFORE: list = []


def setUpModule():
    _REAL_BEFORE.append(sorted((p.name, p.stat().st_size) for p in REAL_EVENTS.iterdir()) if REAL_EVENTS.is_dir()
                        else None)


def tearDownModule():
    after = sorted((p.name, p.stat().st_size) for p in REAL_EVENTS.iterdir()) if REAL_EVENTS.is_dir() else None
    assert after == _REAL_BEFORE[0], "a test wrote to the real ~/.aiews/events"


if __name__ == "__main__":
    unittest.main(verbosity=1)

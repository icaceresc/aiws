"""Tests for the AIWS local event record, schema v1 (0.9.500 step 5). Run: python -B deployment/continuity/test_aiws_events.py

Every kind is produced by its real emitter in a scripted fixture (guard deny, canary and exposure; report-check
verdict; live-loop verdict from the packaged layout; session start through both entries), then the record is checked
for data it must never hold, for complete lines under concurrent writers with rotation, and for controls whose result
does not change when the writer fails.
"""
from __future__ import annotations

import json
import os
import re
import secrets
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest import mock
from pathlib import Path

HERE = Path(__file__).resolve().parent

# Tests never see the AIEWS store or pauses of the machine they run on: AIEWS_HOME points at a folder that is never created.
for _name in ("AIEWS_MEMORY_DB", "AIEWS_MEMORY", "AIEWS_CONTINUITY"):
    os.environ.pop(_name, None)
os.environ["AIEWS_HOME"] = str(Path(__file__).resolve().parents[2] / "scratch" / "tmp-no-aiews-home")
PLUGIN = HERE / "aiws-continuity"
HOOKS = PLUGIN / "hooks"
LOOP = HERE.parent / "evidence-loop" / "aiws_verify"
sys.path.insert(0, str(HOOKS))
import aiws_events as E  # noqa: E402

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
                     version=VERSION)
        self.assertEqual(ok, {"v": 1, "at": "2026-11-28T12:00:00Z", "kind": "report.verdict", "channel": "cli",
                              "aiws": VERSION, "verdict": "REVIEW", "fail": 0, "review": 2})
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
        for bad in ({**ok, "extra": 1}, {**ok, "v": True}, {**ok, "aiws": f"{VERSION}-dev"}, {**ok, "at": "today"},
                    dict(reversed(list(ok.items()))), {**ok, "review": 10000}):
            self.assertFalse(E.valid(bad), bad)
        self.assertTrue(E.valid(ok))
        self.assertTrue(all(isinstance(v, (int, bool, str)) for v in ok.values()))


class Emitters(unittest.TestCase):
    """One scripted fixture per event kind, each through its real emitter, plus the exclusion proof."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="aiws-events-"))
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.home = self.tmp / "home" / ".aiws"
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
        env = {k: v for k, v in os.environ.items() if not k.startswith("AIWS_")}
        env.update({"AIWS_HOME": str(self.home), "AIWS_MEMORY_DB": str(self.tmp / "memory" / "memory.db")})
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
        """The distribution layout: hooks/aiws_events.py beside hooks/aiws_verify/, with a manifest."""
        plugin = self.tmp / "plugin"
        shutil.copytree(LOOP, plugin / "hooks" / "aiws_verify", ignore=shutil.ignore_patterns("__pycache__"))
        shutil.copy2(HOOKS / "aiws_events.py", plugin / "hooks" / "aiws_events.py")
        shutil.copytree(PLUGIN / ".claude-plugin", plugin / ".claude-plugin")
        return plugin / "hooks" / "aiws_verify" / "__main__.py"

    def test_every_kind_from_its_emitter_and_nothing_it_must_not_hold(self):
        guard = HOOKS / "aiws_guard.py"
        deny = self.run_py([guard, "pre-tool", "--runtime", "codex"], self.payload("git commit --no-verify -m x"))
        self.assertIn("hook-bypass", deny.stdout)
        canary = self.run_py([guard, "pre-tool", "--runtime", "claude"], self.payload("aiws-guard-canary"))
        self.assertIn("liveness check", canary.stdout)
        self.assertEqual(events(self.home), [])  # nothing on the command path: the guard's own log holds both
        transcript = self.tmp / "transcript.jsonl"
        transcript.write_text(json.dumps({"text": f"{self.forbidden['transcript']} {self.secret}"}) + "\n",
                              encoding="utf-8")
        exposure = self.run_py([guard, "stop", "--runtime", "antigravity"],
                               {"conversationId": self.forbidden["sid"], "transcriptPath": str(transcript),
                                "cwd": str(self.repo)}, env=self.env(EVENTS_PROBE_TOKEN=self.secret))
        self.assertIn("EVENTS_PROBE_TOKEN", exposure.stdout)  # the agent is told the name; the record is not
        # That turn end recorded the exposure, then imported the deny and canary lines of the guard's log.
        report = self.run_py([HOOKS / "aiws_report.py", "check", "--repo", self.repo, "--base", self.base, "--head",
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
        self.assertEqual(self.run_py([HOOKS / "aiws_hook.py", "session-start", "--runtime", "codex"], start).returncode, 0)
        self.assertEqual(self.run_py([HOOKS / "aiws_continuity.py", "session-start", "--runtime", "antigravity"],
                                     {"workspacePaths": [str(self.repo)]}).returncode, 0)

        got = [{k: v for k, v in e.items() if k != "at"} for e in events(self.home)]
        common = {"v": 1, "aiws": VERSION}
        self.assertEqual(got, [
            {**common, "kind": "guard.exposure", "channel": "antigravity", "vars": 1, "notified": True},
            {**common, "kind": "guard.deny", "channel": "codex", "rule": "hook-bypass"},
            {**common, "kind": "guard.canary", "channel": "claude"},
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
        """Review round 1 of PR #49: a module named aiws_events elsewhere on sys.path must never run."""
        shadow = self.tmp / "shadow"
        shadow.mkdir()
        (shadow / "aiws_events.py").write_text("print('SHADOW')\ndef record(*a, **k):\n    print('SHADOW')\n",
                                                encoding="utf-8")
        payload = self.payload("git commit --no-verify -m x")
        guard = HOOKS / "aiws_guard.py"
        shadow_env = self.env(PYTHONPATH=str(shadow))
        plain = self.run_py([guard, "pre-tool", "--runtime", "codex"], payload)
        shadowed = self.run_py([guard, "pre-tool", "--runtime", "codex"], payload, env=shadow_env)
        self.assertEqual(shadowed.stdout, plain.stdout)
        stop = self.run_py([guard, "stop", "--runtime", "antigravity"], {"cwd": str(self.repo)}, env=shadow_env)
        self.assertNotIn("SHADOW", shadowed.stdout + shadowed.stderr + stop.stdout + stop.stderr)
        self.assertEqual(len(events(self.home)), 2)  # both denials, imported at turn end by the real writer
        copy = self.tmp / "hooks-without-writer"  # a hooks folder without the writer: same answers, no event
        copy.mkdir()
        shutil.copy2(guard, copy / "aiws_guard.py")
        alone = self.run_py([copy / "aiws_guard.py", "pre-tool", "--runtime", "codex"], payload, env=shadow_env)
        self.assertEqual(alone.stdout, plain.stdout)
        self.run_py([copy / "aiws_guard.py", "stop", "--runtime", "antigravity"], {"cwd": str(self.repo)},
                    env=shadow_env)
        self.assertEqual(len(events(self.home)), 2)

    def test_a_review_verdict_at_turn_end_is_recorded_as_review(self):
        """Review round 2 of PR #49: the check's exit 3 (REVIEW) was recorded as ERROR."""
        main = self.packaged()
        (self.repo / "evidence" / "controls").mkdir(parents=True)
        script = self.tmp / "review_child.py"
        script.write_text(
            "import json, subprocess, sys\n"
            f"sys.path.insert(0, {str(main.parent.parent)!r})\n"
            "from aiws_verify import live\n"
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
        self.assertEqual(got, [{"v": 1, "kind": "loop.verdict", "channel": "codex", "aiws": VERSION,
                                "verdict": "REVIEW", "where": "turn-end"}])

    def test_session_start_outside_a_repository_is_recorded_on_every_channel(self):
        outside = self.tmp / "no-repo"
        outside.mkdir()
        self.run_py([HOOKS / "aiws_hook.py", "session-start", "--runtime", "codex"], {"cwd": str(outside)})
        self.run_py([HOOKS / "aiws_continuity.py", "session-start", "--runtime", "antigravity"],
                    {"workspacePaths": [str(outside)]})
        self.assertEqual([(e["kind"], e["channel"]) for e in events(self.home)],
                         [("session.start", "codex"), ("session.start", "antigravity")])

    def test_a_paused_continuity_records_no_session_start(self):
        start = {"session_id": "s", "cwd": str(self.repo)}
        for entry, runtime, payload in ((HOOKS / "aiws_hook.py", "claude", start),
                                        (HOOKS / "aiws_continuity.py", "antigravity", {"workspacePaths": [str(self.repo)]})):
            self.run_py([entry, "session-start", "--runtime", runtime], payload, env=self.env(AIWS_CONTINUITY="off"))
        self.assertEqual(events(self.home), [])

    def test_a_failing_writer_never_changes_a_control_result(self):
        guard = HOOKS / "aiws_guard.py"
        payload = self.payload("git commit --no-verify -m x")
        transcript = self.tmp / "t.jsonl"
        transcript.write_text(json.dumps({"text": self.secret}) + "\n", encoding="utf-8")

        def turn(env):  # a denial, then a turn end that reports an exposure, records it and imports the denial
            deny = self.run_py([guard, "pre-tool", "--runtime", "codex"], payload, env=env)
            stop = self.run_py([guard, "stop", "--runtime", "antigravity"],
                               {"conversationId": f"s{len(env)}{secrets.token_hex(3)}", "transcriptPath": str(transcript),
                                "cwd": str(self.repo)}, env=env)
            return deny, stop
        healthy = turn(self.env(EVENTS_PROBE_TOKEN=self.secret))
        self.assertEqual([e["kind"] for e in events(self.home)], ["guard.exposure", "guard.deny"])
        shutil.rmtree(self.home / "events")
        (self.home / "events").write_text("not a folder", encoding="utf-8")  # the record cannot be written
        broken = turn(self.env(EVENTS_PROBE_TOKEN=self.secret))
        absent = turn(self.env(EVENTS_PROBE_TOKEN=self.secret, AIWS_HOME=str(self.tmp / "no-such-home")))
        strip = lambda text: re.sub(r"AIWS-GUARD [0-9a-f]{12}", "AIWS-GUARD <id>", text)  # the marker has the session
        for other in (broken, absent):
            for mine, theirs in zip(other, healthy):
                self.assertEqual((mine.returncode, strip(mine.stdout), mine.stderr),
                                 (theirs.returncode, strip(theirs.stdout), theirs.stderr))
        report = [HOOKS / "aiws_report.py", "check", "--repo", self.repo, "--base", self.base, "--head", "HEAD",
                  "--files", "a.txt"]
        absent_home = self.env(AIWS_HOME=str(self.tmp / "no-such-home"))  # never "": that means the real ~/.aiws
        self.assertEqual(self.run_py(report).stdout, self.run_py(report, env=absent_home).stdout)
        self.assertFalse((self.tmp / "no-such-home").exists())  # never creates the AIWS home


class Writer(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="aiws-events-w-"))
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.home = self.tmp / ".aiws"
        self.home.mkdir()
        self.saved = os.environ.get("AIWS_HOME")
        os.environ["AIWS_HOME"] = str(self.home)
        self.addCleanup(self.restore)

    def restore(self):
        if self.saved is None:
            os.environ.pop("AIWS_HOME", None)
        else:
            os.environ["AIWS_HOME"] = self.saved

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

    def test_nothing_is_written_beside_an_explicit_aiews_store(self):
        os.environ["AIEWS_MEMORY_DB"] = str(self.home / "old.db")  # the AIWS home is the folder of the AIEWS store
        self.addCleanup(os.environ.pop, "AIEWS_MEMORY_DB", None)
        self.assertFalse(E.record("guard.canary", "codex"))
        self.assertFalse((self.home / "events").exists())
        os.environ["AIEWS_MEMORY_DB"] = str(self.tmp / "other" / "old.db")  # a folder of its own: events work
        self.assertTrue(E.record("guard.canary", "codex"))

    def test_the_other_hook_writers_also_leave_the_aiews_home_alone(self):
        import aiws_guard, aiws_project
        aiews = self.tmp / "aiews-home"
        (aiews / "inside").mkdir(parents=True)
        self.addCleanup(os.environ.__setitem__, "AIEWS_HOME", os.environ["AIEWS_HOME"])
        os.environ["AIEWS_HOME"] = str(aiews)
        os.environ["AIWS_HOME"] = str(aiews)  # an AIWS home that is the AIEWS home itself
        self.assertIsNone(aiws_guard.events_log())
        (aiews / "inside" / ".git").mkdir()
        (aiews / "inside" / "project").mkdir()
        (aiews / "inside" / "project" / "context.md").write_text("active_plan: none\n", encoding="utf-8")
        self.assertEqual(aiws_project.ensure(aiews / "inside"), [])
        self.assertFalse((aiews / "inside" / "project" / "plans").exists())
        store = self.tmp / "repo2"  # an explicit AIEWS store inside the project folder of a repository
        (store / ".git").mkdir(parents=True)
        (store / "project").mkdir()
        (store / "project" / "context.md").write_text("active_plan: none\n", encoding="utf-8")
        os.environ["AIEWS_MEMORY_DB"] = str(store / "project" / "old.db")
        self.addCleanup(os.environ.pop, "AIEWS_MEMORY_DB", None)
        self.assertEqual(aiws_project.ensure(store), [])
        self.assertFalse((store / "project" / "plans").exists())
        os.environ.pop("AIEWS_MEMORY_DB")
        sys.path.insert(0, str(LOOP.parent))
        from aiws_verify import execute
        with mock.patch.object(execute, "PACKAGED", True), self.assertRaises(RuntimeError):
            execute.live_root()
        self.assertFalse((aiews / "live-loop").exists())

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
                f"import sys; sys.path.insert(0, {str(HOOKS)!r}); import aiws_events as E; "
                "print(E.record('guard.canary', 'codex'))")], capture_output=True, text=True,
                env={**os.environ, "AIWS_HOME": str(self.home)}, timeout=60)
            self.assertEqual(holder.stdout.strip(), "False")  # another writer holds the lock: skipped, not blocked
        finally:
            E.unlock(fd)
            os.close(fd)
        self.assertTrue(E.record("guard.canary", "codex"))

    def test_a_linked_ancestor_or_a_hard_linked_file_is_never_written_through(self):
        real = self.tmp / "real-parent"
        (real / ".aiws").mkdir(parents=True)
        link = self.tmp / "linked-parent"
        try:
            if os.name == "nt":
                subprocess.run(["cmd", "/c", "mklink", "/J", str(link), str(real)], check=True, capture_output=True)
            else:
                os.symlink(real, link, target_is_directory=True)
        except (OSError, subprocess.CalledProcessError):
            self.skipTest("no directory link available")
        os.environ["AIWS_HOME"] = str(link / ".aiws")  # the home itself is a plain folder; its parent is a link
        self.assertFalse(E.record("guard.canary", "codex"))
        self.assertFalse((real / ".aiws" / "events").exists())
        os.environ["AIWS_HOME"] = str(self.home)
        self.assertTrue(E.record("guard.canary", "codex"))
        outside = self.tmp / "outside.jsonl"
        os.link(self.home / "events" / E.NAME, outside)  # the record's file now has a second hard link
        before = outside.read_bytes()
        self.assertFalse(E.record("guard.canary", "codex"))
        self.assertEqual(outside.read_bytes(), before)

    def test_an_events_folder_created_by_another_writer_is_used(self):
        (self.home / "events").mkdir()  # as if another writer won the race to create it
        self.assertTrue(E.record("guard.canary", "codex"))
        self.assertIsNone(E.build("session.start", "codex", {}, version=VERSION + "\n"))  # formats must match whole
        self.assertFalse(E.valid({"v": 1, "at": "2026-11-28T12:00:00Z\n", "kind": "guard.canary", "channel": "codex",
                                  "aiws": "0.9.500"}))

    def test_concurrent_writers_keep_whole_lines_and_rotation_keeps_the_limit(self):
        limit, procs, each = 4096, 8, 150
        script = (f"import sys; sys.path.insert(0, {str(HOOKS)!r}); import aiws_events as E; E.LIMIT = {limit}\n"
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
                                    env={**os.environ, "AIWS_HOME": str(self.home)}) for _ in range(procs)]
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
        if os.environ.get("AIWS_EVENTS_REPORT") == "1":
            print(json.dumps({"attempted": procs * each, "written": sum(written), "kept_after_rotation": kept}),
                  file=sys.stderr)


class GuardImport(unittest.TestCase):
    """Option C (A2): guard lines reach the record at turn end through a cursor, exactly once."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="aiws-events-g-"))
        self.addCleanup(shutil.rmtree, self.tmp, True)
        self.home = self.tmp / ".aiws"
        (self.home / "guard").mkdir(parents=True)
        self.saved = os.environ.get("AIWS_HOME")
        os.environ["AIWS_HOME"] = str(self.home)
        self.addCleanup(lambda: os.environ.__setitem__("AIWS_HOME", self.saved) if self.saved is not None
                        else os.environ.pop("AIWS_HOME", None))
        self.log = self.home / "guard" / "events.log"
        self.n = 0

    def guard_line(self, kind="deny", rule="hook-bypass", runtime="codex", complete=True, where=None):
        self.n += 1
        line = json.dumps({"at": f"2026-11-28T12:{self.n // 60:02d}:{self.n % 60:02d}Z", "kind": kind, "rule": rule,
                           "runtime": runtime, "session": f"s{self.n}", "cwd": str(self.tmp / "private")})
        with open(where or self.log, "a", encoding="utf-8", newline="") as handle:
            handle.write(line + ("\n" if complete else ""))
        return line

    def kinds(self):
        return [(e["kind"], e["at"]) for e in events(self.home)]

    def test_new_lines_are_imported_once_with_their_time_and_nothing_else(self):
        self.guard_line()
        self.guard_line(kind="canary", rule="aiws-guard-canary", runtime="claude")
        self.guard_line(kind="exposure", rule="X_TOKEN")  # recorded directly at turn end, never imported
        self.guard_line(kind="error", rule="ValueError", runtime="unknown")
        self.assertEqual(E.import_guard_log(), 4)
        self.assertEqual(self.kinds(), [("guard.deny", "2026-11-28T12:00:01Z"), ("guard.canary", "2026-11-28T12:00:02Z")])
        self.assertEqual(E.import_guard_log(), 0)  # nothing new: nothing repeated
        self.guard_line()
        self.assertEqual(E.import_guard_log(), 1)
        self.assertEqual(len(self.kinds()), 3)
        raw = b"".join(lines(self.home))
        self.assertNotIn(b"private", raw)
        self.assertNotIn(b"s1", raw.replace(b"s1-", b""))  # no session from the guard log

    def test_a_line_still_being_written_waits_for_its_end(self):
        self.guard_line()
        line = self.guard_line(complete=False)
        self.assertEqual(E.import_guard_log(), 1)
        with open(self.log, "a", encoding="utf-8", newline="") as handle:
            handle.write("\n")
        self.assertEqual(E.import_guard_log(), 1)
        self.assertEqual(len(self.kinds()), 2)
        self.assertIn(json.loads(line)["at"], [at for _, at in self.kinds()])

    def cut_batch_write(self, after: int):
        """Patch the writer so a batch's append (not a cursor) writes `after` bytes and the hook then dies."""
        real = E.write_all

        def cut(fd, data):
            if b'"pending"' in data or b'"file"' in data:  # a cursor: written normally
                return real(fd, data)
            if b'"kind":"guard.' in data:
                if after:
                    real(fd, data[:after])
                raise OSError("killed")
            return real(fd, data)
        E.write_all = cut
        self.addCleanup(setattr, E, "write_all", real)
        return lambda: setattr(E, "write_all", real)

    def test_a_cut_before_the_append_or_before_the_commit_is_finished_once(self):
        for _ in range(3):
            self.guard_line()
        restore = self.cut_batch_write(after=0)  # the hook dies after writing the pending batch, before the append
        self.assertEqual(E.import_guard_log(), 0)
        restore()
        self.assertEqual(self.kinds(), [])
        self.assertTrue(E.read_cursor(self.home / "events")["pending"])
        self.assertEqual(E.import_guard_log(), 0)  # the pending batch is written; no new line was left
        self.assertEqual(len(self.kinds()), 3)
        self.guard_line()
        real_cursor = E.write_cursor

        def die_on_commit(events, cursor):  # the hook dies after the append, before the cursor is committed
            if cursor["pending"] is None:
                raise OSError("killed")
            real_cursor(events, cursor)
        E.write_cursor = die_on_commit
        try:
            E.import_guard_log()
        finally:
            E.write_cursor = real_cursor
        self.assertEqual(len(self.kinds()), 4)  # appended once
        E.import_guard_log()
        self.assertEqual(len(self.kinds()), 4)  # and not again
        self.assertIsNone(E.read_cursor(self.home / "events")["pending"])

    def test_other_events_after_a_cut_never_cause_a_duplicate(self):
        """Review round 4 of PR #49: a session start written between the cut and the next import duplicated the batch."""
        for _ in range(2):
            self.guard_line()
        real_cursor = E.write_cursor

        def die_on_commit(events, cursor):
            if cursor["pending"] is None:
                raise OSError("killed")
            real_cursor(events, cursor)
        E.write_cursor = die_on_commit
        try:
            E.import_guard_log()
        finally:
            E.write_cursor = real_cursor
        self.assertTrue(E.record("session.start", "codex"))  # another writer, after the batch and before its commit
        E.import_guard_log()
        self.assertEqual([k for k, _ in self.kinds()], ["guard.deny", "guard.deny", "session.start"])

    def test_identical_lines_in_the_same_second_are_never_lost(self):
        """Review round 4: a pending batch equal to the record's last line was taken as already written."""
        first = self.guard_line()
        self.assertEqual(E.import_guard_log(), 1)
        with open(self.log, "a", encoding="utf-8", newline="") as handle:
            handle.write(first + "\n")  # the same denial again, in the same second
        restore = self.cut_batch_write(after=0)
        E.import_guard_log()
        restore()
        E.import_guard_log()
        self.assertEqual(len(self.kinds()), 2)

    def test_a_batch_cut_in_the_middle_of_its_write_is_completed_not_repeated(self):
        for _ in range(2):
            self.guard_line()
        restore = self.cut_batch_write(after=30)  # a disk error after the first 30 bytes of the batch
        E.import_guard_log()
        restore()
        E.import_guard_log()
        got = lines(self.home)
        self.assertEqual(len(got), 2)
        self.assertTrue(all(E.valid(json.loads(line)) for line in got))

    def test_a_cut_prefix_followed_by_other_lines_is_left_torn_and_the_batch_written_whole(self):
        for _ in range(2):
            self.guard_line()
        restore = self.cut_batch_write(after=30)
        E.import_guard_log()
        restore()
        self.assertTrue(E.record("session.start", "codex"))  # written after the torn prefix (a newline keeps it apart)
        E.import_guard_log()
        valid = []
        for line in lines(self.home):
            try:
                event = json.loads(line)
            except ValueError:
                continue  # the torn prefix: skipped by readers
            valid.append(event["kind"])
        self.assertEqual(sorted(valid), ["guard.deny", "guard.deny", "session.start"])

    def test_the_cursor_never_truncates_a_file_linked_to_its_temporary_name(self):
        """Review round 4: a hard link at the old fixed temporary name was truncated through O_TRUNC."""
        (self.home / "events").mkdir()
        outside = self.tmp / "outside.txt"
        outside.write_bytes(b"IMPORTANT\n")
        os.link(outside, self.home / "events" / "guard-cursor-v1.json.tmp")
        self.guard_line()
        self.assertEqual(E.import_guard_log(), 1)
        self.assertEqual(outside.read_bytes(), b"IMPORTANT\n")
        self.assertEqual([p.name for p in (self.home / "events").iterdir() if ".tmp" in p.name and p.name.count(".") > 3],
                         [])  # no temporary file of the cursor is left behind

    def test_an_oversized_line_is_skipped_and_never_blocks_the_import(self):
        with open(self.log, "a", encoding="utf-8", newline="") as handle:
            handle.write("x" * 5000 + "\n")
        self.guard_line()
        self.assertEqual(E.import_guard_log(), 2)
        self.assertEqual(len(self.kinds()), 1)

    def test_a_linked_guard_folder_is_never_read_and_a_pending_batch_still_finishes(self):
        for _ in range(2):
            self.guard_line()
        restore = self.cut_batch_write(after=0)
        E.import_guard_log()
        restore()
        shutil.rmtree(self.home / "guard")  # the logs are gone; the pending batch must still be finished
        E.import_guard_log()
        self.assertEqual(len(self.kinds()), 2)
        elsewhere = self.tmp / "elsewhere"
        elsewhere.mkdir()
        (elsewhere / "events.log").write_text(json.dumps({"at": "2026-11-28T13:00:00Z", "kind": "deny",
                                                          "rule": "hook-bypass", "runtime": "codex"}) + "\n",
                                              encoding="utf-8")
        try:
            if os.name == "nt":
                subprocess.run(["cmd", "/c", "mklink", "/J", str(self.home / "guard"), str(elsewhere)], check=True,
                               capture_output=True)
            else:
                os.symlink(elsewhere, self.home / "guard", target_is_directory=True)
        except (OSError, subprocess.CalledProcessError):
            self.skipTest("no directory link available")
        self.assertEqual(E.import_guard_log(), 0)
        self.assertEqual(len(self.kinds()), 2)

    def test_a_log_truncated_in_place_is_read_again_from_its_start(self):
        for _ in range(3):
            self.guard_line()
        self.assertEqual(E.import_guard_log(), 3)
        with open(self.log, "r+", encoding="utf-8") as handle:
            handle.truncate(0)
        self.guard_line()
        self.assertEqual(E.import_guard_log(), 1)
        self.assertEqual(len(self.kinds()), 4)

    def test_a_rotated_guard_log_is_read_on_from_where_it_stopped(self):
        self.guard_line()
        self.assertEqual(E.import_guard_log(), 1)
        self.guard_line()
        os.replace(self.log, self.log.with_name("events.log.1"))  # the guard rotates its log
        self.guard_line()
        self.assertEqual(E.import_guard_log(), 2)
        self.assertEqual(len(self.kinds()), 3)
        self.assertEqual(len({at for _, at in self.kinds()}), 3)

    def test_two_importers_at_once_import_each_line_once(self):
        for _ in range(180):
            self.guard_line()
        script = (f"import sys; sys.path.insert(0, {str(HOOKS)!r}); import aiws_events as E\n"
                  "total = 0\nfor _ in range(20):\n    total += E.import_guard_log()\nprint(total)")
        running = [subprocess.Popen([sys.executable, "-B", "-c", script], stdout=subprocess.PIPE, text=True,
                                    env={**os.environ, "AIWS_HOME": str(self.home)}) for _ in range(4)]
        consumed = sum(int(p.communicate(timeout=180)[0].strip()) for p in running)
        consumed += sum(iter(E.import_guard_log, 0))  # whatever a held lock left for later
        self.assertEqual(consumed, 180)
        ats = [at for _, at in self.kinds()]
        self.assertEqual(len(ats), 180)
        self.assertEqual(len(set(ats)), 180)  # each guard line exactly once


REAL_EVENTS = Path.home() / ".aiws" / "events"
_REAL_BEFORE: list = []


def setUpModule():
    _REAL_BEFORE.append(sorted((p.name, p.stat().st_size) for p in REAL_EVENTS.iterdir()) if REAL_EVENTS.is_dir()
                        else None)


def tearDownModule():
    after = sorted((p.name, p.stat().st_size) for p in REAL_EVENTS.iterdir()) if REAL_EVENTS.is_dir() else None
    assert after == _REAL_BEFORE[0], "a test wrote to the real ~/.aiws/events"


if __name__ == "__main__":
    unittest.main(verbosity=1)

"""Live Evidence Loop (0.9.400): registered controls on uncommitted work, the pre-commit gate and the turn-end notice."""

import json
import os
import shutil
import subprocess
import time
import sys
import unittest
from pathlib import Path

PACKAGE_PARENT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PACKAGE_PARENT))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from aiews_verify import live  # noqa: E402
from test_verify import CONTROL, CONTROL_PATH, DEFECT, GOOD_SOURCE, Fixture  # noqa: E402

CLI = PACKAGE_PARENT / "aiews_verify" / "__main__.py"
REFACTOR = GOOD_SOURCE + "\n\ndef unused_helper():\n    return 1\n"


class Live(Fixture):
    def state(self):
        """Everything a live check must leave untouched: refs, index, working tree status."""
        refs = self.run_git("for-each-ref", "--format=%(refname) %(objectname)").stdout
        index = (self.repo / ".git" / "index").read_bytes()
        return refs, index, self.run_git("status", "--porcelain=v1", "--untracked-files=all").stdout

    def test_no_registry_and_no_change_are_skip(self):
        code, result = live.live_check(self.repo)
        self.assertEqual((code, result["verdict"]), (0, "SKIP"))
        self.assertIn("no change", result["reason"])
        plain = self.root / "plain"
        plain.mkdir()
        self.run_git("init", "-q", repo=plain)
        self.run_git("-c", "user.name=x", "-c", "user.email=x@example.invalid", "commit", "-q", "--allow-empty",
                     "-m", "x", repo=plain)
        code, result = live.live_check(plain)
        self.assertEqual((code, result["verdict"]), (0, "SKIP"))
        self.assertIn("no registered controls", result["reason"])

    def test_regression_in_the_working_tree_fails_and_changes_nothing(self):
        self.write("src/refund.py", DEFECT)
        before = self.state()
        code, result = live.live_check(self.repo, "worktree")
        self.assertEqual((code, result["verdict"]), (1, "FAIL"), result)
        self.assertEqual(self.state(), before)
        self.assertEqual(result["base_commit"], self.base)

    def test_good_change_passes_and_is_cached(self):
        self.write("src/refund.py", REFACTOR)
        code, result = live.live_check(self.repo, "worktree")
        self.assertEqual((code, result["verdict"]), (0, "PASS"), result)
        self.assertNotIn("cached", result)
        code, again = live.live_check(self.repo, "worktree")
        self.assertEqual((code, again["verdict"], again["cached"]), (0, "PASS", True))

    def test_weakened_control_fails(self):
        self.write(CONTROL_PATH, CONTROL.replace('self.assertEqual(send(request), 200)', 'self.assertTrue(request)'))
        self.write("src/refund.py", DEFECT)
        code, result = live.live_check(self.repo, "worktree")
        self.assertEqual(code, 1, result)

    def test_staged_mode_sees_only_the_index(self):
        self.write("src/refund.py", DEFECT)
        self.assertEqual(live.live_check(self.repo, "staged")[1]["verdict"], "SKIP")  # nothing staged
        self.run_git("add", "src/refund.py")
        self.assertEqual(live.live_check(self.repo, "staged")[0], 1)

    def test_precommit_gate_refuses_a_regression_and_admits_a_fix(self):
        hook = live.install_precommit(self.repo)
        self.assertIn(live.HOOK_MARK, hook.read_text(encoding="utf-8"))
        self.write("src/refund.py", DEFECT)
        self.run_git("add", "src/refund.py")
        refused = self.run_git("commit", "-qm", "regress", check_status=False)
        self.assertNotEqual(refused.returncode, 0)
        self.assertIn(b"commit refused", refused.stderr)
        self.assertEqual(self.run_git("rev-parse", "HEAD").stdout.decode().strip(), self.base)
        self.write("src/refund.py", REFACTOR)
        self.run_git("add", "src/refund.py")
        self.assertEqual(self.run_git("commit", "-qm", "refactor", check_status=False).returncode, 0)
        self.assertEqual(live.install_precommit(self.repo), hook)  # idempotent

    def test_precommit_gate_checks_commit_all_and_commit_path(self):
        live.install_precommit(self.repo)
        self.write("src/refund.py", DEFECT)
        for args in (("commit", "-aqm", "regress"), ("commit", "-qm", "regress", "--", "src/refund.py")):
            with self.subTest(args=args):
                refused = self.run_git(*args, check_status=False)
                self.assertNotEqual(refused.returncode, 0, refused.stderr)
                self.assertIn(b"commit refused", refused.stderr)
                self.assertEqual(self.run_git("rev-parse", "HEAD").stdout.decode().strip(), self.base)

    def test_infrastructure_failures_are_not_cached_and_one_check_runs_per_tree(self):
        self.assertTrue(live.infrastructural({"findings": [{"level": "FAIL", "id": "refund",
                                                            "detail": "child timed out"}]}))
        self.assertFalse(live.infrastructural({"findings": [{"level": "FAIL", "id": "refund",
                                                             "detail": "control did not pass"}]}))
        marker = self.root / "x.running"
        self.assertTrue(live.claim(marker))
        self.assertFalse(live.claim(marker))
        os.utime(marker, (1, 1))  # stale
        self.assertTrue(live.claim(marker))

    def test_precommit_never_replaces_a_foreign_hook(self):
        hooks = self.repo / ".git" / "hooks"
        hooks.mkdir(exist_ok=True)
        (hooks / "pre-commit").write_text("#!/bin/sh\nexit 0\n", encoding="utf-8")
        with self.assertRaises(Exception):
            live.install_precommit(self.repo)
        self.assertEqual((hooks / "pre-commit").read_text(encoding="utf-8"), "#!/bin/sh\nexit 0\n")

    def test_turn_end_notice_once_per_tree(self):
        self.write("src/refund.py", DEFECT)
        text = live.live_stop(self.repo, {}, wait=120)
        self.assertIn("AIEWS-LIVE ", text)
        self.assertIn("registered control", text)
        transcript = self.root / "transcript.jsonl"
        transcript.write_text(json.dumps({"content": text}), encoding="utf-8")
        self.assertEqual(live.live_stop(self.repo, {"transcript_path": str(transcript)}, wait=120), "")
        self.write("src/refund.py", DEFECT + "\n# another failing tree\n")
        self.assertEqual(live.live_stop(self.repo, {"stop_hook_active": True}, wait=120), "")  # one continuation
        self.write("src/refund.py", REFACTOR)
        self.assertEqual(live.live_stop(self.repo, {}, wait=120), "")

    def test_turn_end_is_silent_outside_a_registry_and_when_off(self):
        plain = self.root / "plain2"
        plain.mkdir()
        self.assertEqual(live.live_stop(plain, {}), "")
        self.write("src/refund.py", DEFECT)
        os.environ[live.LIVE_ENV] = "off"
        try:
            self.assertEqual(live.live_stop(self.repo, {}, wait=120), "")
        finally:
            os.environ.pop(live.LIVE_ENV)

    def test_claude_and_codex_turn_end_dispatcher(self):
        hook = PACKAGE_PARENT.parent / "continuity" / "aiews-continuity" / "hooks" / "aiews_hook.py"
        self.write("src/refund.py", DEFECT)
        # An absent AIEWS home: the hook also feeds the local event record (0.9.500), never the real ~/.aiews.
        env = dict(os.environ, AIEWS_MEMORY="off", AIEWS_CONTINUITY="off",
                   AIEWS_HOME=str(Path(self.repo).parent / "absent-aiews-home"))
        for _ in range(20):  # a check longer than the turn-end wait finishes in the background and is cached
            done = subprocess.run([sys.executable, "-B", str(hook), "stop", "--runtime", "claude"],
                                  input=json.dumps({"session_id": "t", "cwd": str(self.repo)}).encode(),
                                  capture_output=True, env=env, timeout=60)
            if done.stdout.strip():
                break
            time.sleep(3)
        answer = json.loads(done.stdout)
        self.assertEqual(answer["decision"], "block")
        self.assertIn("AIEWS-LIVE", answer["reason"])
        env["AIEWS_LIVE_LOOP"] = "off"
        quiet = subprocess.run([sys.executable, "-B", str(hook), "stop", "--runtime", "codex"],
                               input=json.dumps({"session_id": "t", "cwd": str(self.repo)}).encode(),
                               capture_output=True, env=env, timeout=60)
        self.assertEqual(quiet.stdout.strip(), b"")

    def test_cli_live_check_and_live_stop(self):
        self.write("src/refund.py", DEFECT)
        done = subprocess.run([sys.executable, "-I", "-S", "-B", str(CLI), "live-check", "--repo", str(self.repo),
                               "--worktree"], capture_output=True, timeout=180)
        self.assertEqual(done.returncode, 1, done.stderr)
        self.assertEqual(json.loads(done.stdout)["verdict"], "FAIL")
        stop = subprocess.run([sys.executable, "-I", "-S", "-B", str(CLI), "live-stop", "--runtime", "antigravity"],
                              input=json.dumps({"workspacePaths": [str(self.repo)]}).encode(), capture_output=True,
                              timeout=180)
        answer = json.loads(stop.stdout)
        self.assertEqual(answer["decision"], "continue")
        self.assertIn("AIEWS-LIVE", answer["reason"])


if __name__ == "__main__":
    unittest.main()

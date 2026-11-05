"""Agent-free checks for the A.I.W.S. setup engine (real CLIs are exercised in clean-room runs)."""
import hashlib
import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import aiws_setup as setup

CORE = setup.CANONICAL_CORE.read_bytes()
TOOLS = {"codex": "codex", "claude": "claude", "antigravity": "agy", "opencode": None}


class CoreStateTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.env = setup.Env(Path(self.temp.name))

    def tearDown(self):
        self.temp.cleanup()

    def state(self, agent, content=None):
        path = self.env.core_path(agent)
        if content is not None:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(content)
        return setup.detect_core(agent, self.env, TOOLS, {})["state"]

    def test_states(self):
        self.assertEqual(self.state("codex"), setup.MISSING)
        self.assertEqual(self.state("codex", b"\xef\xbb\xbf" + CORE.replace(b"\n", b"\r\n")), setup.PASS)
        self.assertEqual(self.state("claude", CORE + b"\n## Mine\n"), setup.CONFLICT)
        self.assertEqual(self.state("opencode"), setup.UNAVAILABLE)
        previous = subprocess.run(["git", "-C", str(setup.REPO), "show", "d7eeae2:worker/worker_core.md"],
                                  capture_output=True)
        if previous.returncode == 0:
            self.assertEqual(self.state("antigravity", previous.stdout), setup.UPDATE)

    def test_fingerprints_match_history(self):
        for entry in json.loads(setup.FINGERPRINTS.read_text(encoding="utf-8"))["previous"]:
            shown = subprocess.run(["git", "-C", str(setup.REPO), "show", entry["source"]], capture_output=True)
            if shown.returncode != 0:
                self.skipTest("Git history unavailable (shallow checkout)")
            self.assertEqual(hashlib.sha256(setup.normalize(shown.stdout)).hexdigest(), entry["sha256"])
            self.assertNotEqual(entry["sha256"], hashlib.sha256(setup.normalize(CORE)).hexdigest())


class ApplyRollbackTest(unittest.TestCase):
    def test_core_apply_is_idempotent_preserves_conflicts_and_rolls_back(self):
        with tempfile.TemporaryDirectory() as temp:
            env = setup.Env(Path(temp))
            custom = env.core_path("claude")
            custom.write_bytes(b"my own rules\n")
            pkgs = setup.Packages()
            try:
                facts = {"source_head": "test"}
                report = lambda: {"facts": facts, "_pkgs": pkgs, "components": [
                    setup.detect_core(a, env, TOOLS, setup.load_state(env)) for a in ("codex", "claude")]}
                first = report()
                self.assertEqual([c["state"] for c in first["components"]], [setup.MISSING, setup.CONFLICT])
                done = setup.apply(env, first, allow_repoint=False)
                self.assertEqual(done["applied"], ["core:codex"])
                self.assertEqual(env.core_path("codex").read_bytes(), CORE)
                self.assertEqual(custom.read_bytes(), b"my own rules\n")
                self.assertIsNone(setup.apply(env, report(), allow_repoint=False)["backup"])

                results = {Path(r["path"]).name: r["result"] for r in setup.rollback(env, done["backup"])}
                self.assertEqual(results["AGENTS.md"], "RESTORED")
                self.assertFalse(env.core_path("codex").exists())
                self.assertEqual(custom.read_bytes(), b"my own rules\n")
                # Reinstall after a full rollback: only backups/ remain under the AIWS home.
                self.assertEqual(setup.apply(env, report(), allow_repoint=False)["applied"], ["core:codex"])
            finally:
                pkgs.close()

    def test_rollback_skips_files_changed_after_apply(self):
        with tempfile.TemporaryDirectory() as temp:
            env = setup.Env(Path(temp))
            pkgs = setup.Packages()
            try:
                report = {"facts": {"source_head": "test"}, "_pkgs": pkgs,
                          "components": [setup.detect_core("codex", env, TOOLS, {})]}
                done = setup.apply(env, report, allow_repoint=False)
                env.core_path("codex").write_bytes(CORE + b"\nedited later\n")
                results = {Path(r["path"]).name: r["result"] for r in setup.rollback(env, done["backup"])}
                self.assertEqual(results["AGENTS.md"], "SKIPPED")
                self.assertTrue(env.core_path("codex").read_bytes().endswith(b"edited later\n"))
            finally:
                pkgs.close()


class TempEnvCase(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.env = setup.Env(Path(self.temp.name))
        self.pkgs = setup.Packages()

    def tearDown(self):
        self.pkgs.close()
        self.temp.cleanup()

    def report(self, *agents):
        return {"facts": {"source_head": "test"}, "_pkgs": self.pkgs,
                "components": [setup.detect_core(a, self.env, TOOLS, setup.load_state(self.env)) for a in agents]}



class ReviewRegressionTest(TempEnvCase):
    """Findings from JP-081-REVIEW."""

    def test_replace_dir_keeps_unrelated_siblings(self):
        target = self.env.aiws / "channels" / "x"
        for sibling in ("x.staging", "x.retired"):
            (target.parent / sibling).mkdir(parents=True)
            (target.parent / sibling / "keep.txt").write_text("user", encoding="utf-8")
        setup.replace_dir(self.pkgs.claude, target)
        setup.replace_dir(self.pkgs.openai, target)
        self.assertEqual(setup.tree(target), setup.tree(self.pkgs.openai))
        names = sorted(p.name for p in target.parent.iterdir())
        self.assertEqual(names, ["x", "x.retired", "x.staging"])

    def test_foreign_aiws_home_and_channels_are_refused(self):
        self.env.aiws.mkdir(parents=True)
        (self.env.aiws / "notes.txt").write_text("mine", encoding="utf-8")
        with self.assertRaisesRegex(setup.SetupError, "not managed by AIWS"):
            setup.apply(self.env, self.report("codex"), allow_repoint=False)
        self.assertFalse(self.env.core_path("codex").exists())
        with self.assertRaisesRegex(setup.SetupError, "not unchanged AIWS output"):
            channel = self.env.aiws / "channels" / "claude"
            channel.mkdir(parents=True)
            setup.require_owned(channel, {})

    def test_failed_apply_blocks_retry_until_rollback(self):
        done = setup.apply(self.env, self.report("codex"), allow_repoint=False)
        state = setup.load_state(self.env)
        self.assertIsNone(state["pending_backup"])
        state["pending_backup"] = done["backup"]  # simulate an interrupted run
        (self.env.aiws / "state.json").write_text(json.dumps(state), encoding="utf-8")
        with self.assertRaisesRegex(setup.SetupError, "did not finish"):
            setup.apply(self.env, self.report("claude"), allow_repoint=False)

    def test_empty_synced_chatgpt_cache_is_not_pass(self):
        (self.env.codex / "plugins" / "cache" / "created-by-me-remote" / "ai-work-system" / setup.canonical_version()).mkdir(parents=True)
        self.assertEqual(setup.detect_chatgpt(self.env, self.pkgs)["state"], setup.MANUAL)

    def test_file_at_opencode_skill_path_is_conflict(self):
        root = self.env.opencode / "skills"
        root.mkdir(parents=True)
        (root / "data-analysis").write_text("user file", encoding="utf-8")
        tools = dict(TOOLS, opencode="opencode")
        result = setup.detect_opencode_skills(self.env, tools, self.pkgs, {})
        self.assertEqual(result["state"], setup.CONFLICT)


class ReReviewRegressionTest(TempEnvCase):
    """Findings from the JP-081 re-review."""

    def test_partial_write_is_rolled_back_and_clears_pending(self):
        real_copy = setup.shutil.copyfile

        def partial(source, target):
            Path(target).write_bytes(b"partial")
            raise OSError("disk full")
        with mock.patch.object(setup.shutil, "copyfile", partial):
            with self.assertRaises(OSError):
                setup.apply(self.env, self.report("codex"), allow_repoint=False)
        self.assertTrue(setup.load_state(self.env)["pending_backup"])
        results = {Path(r["path"]).name: r["result"] for r in setup.rollback(self.env, None)}
        self.assertEqual(results["AGENTS.md"], "RESTORED")
        self.assertFalse(self.env.core_path("codex").exists())
        self.assertFalse(setup.load_state(self.env).get("pending_backup"))
        self.assertIs(setup.shutil.copyfile, real_copy)

    def test_skipped_rollback_keeps_new_applies_blocked(self):
        done = setup.apply(self.env, self.report("codex"), allow_repoint=False)
        self.env.core_path("codex").write_bytes(b"edited by the user afterwards\n")
        results = {Path(r["path"]).name: r["result"] for r in setup.rollback(self.env, done["backup"])}
        self.assertEqual(results["AGENTS.md"], "SKIPPED")
        self.assertEqual(setup.load_state(self.env)["pending_backup"], done["backup"])
        with self.assertRaisesRegex(setup.SetupError, "did not finish"):
            setup.apply(self.env, self.report("claude"), allow_repoint=False)

    def test_failed_swap_puts_the_original_back(self):
        target = self.env.aiws / "channels" / "claude"
        setup.replace_dir(self.pkgs.claude, target)
        original = setup.tree(target)
        real_rename, calls = Path.rename, []

        def flaky(path, destination):
            calls.append(path)
            if len(calls) == 2:
                raise OSError("locked")
            return real_rename(path, destination)
        with mock.patch.object(Path, "rename", flaky):
            with self.assertRaises(OSError):
                setup.replace_dir(self.pkgs.openai, target)
        self.assertEqual(setup.tree(target), original)

    def test_builder_timeout_is_a_setup_error_without_leaks(self):
        before = set(Path(tempfile.gettempdir()).glob("aiws-setup-*"))
        with mock.patch.object(setup.subprocess, "run", side_effect=setup.subprocess.TimeoutExpired("build", 1)):
            with self.assertRaisesRegex(setup.SetupError, "timed out"):
                setup.Packages()
        self.assertEqual(set(Path(tempfile.gettempdir()).glob("aiws-setup-*")), before)


class SecondReReviewRegressionTest(TempEnvCase):
    """Findings from the JP-081 second re-review; agent CLIs are simulated."""

    def codex_component(self, state, version=None, current=None):
        actions = {setup.MISSING: ["codex_add", "codex_install"], setup.UPDATE: ["codex_install"],
                   setup.REPOINT: ["codex_remove", "codex_add", "codex_install"]}[state]
        return {"id": "plugin:codex", "state": state, "actions": ["stage_channels"] + actions, "version": version,
                "current": current, "evidence": "", "consent": None}

    def apply_with(self, comp, run_result=(0, "{}", "")):
        report = {"facts": {"source_head": "test"}, "_pkgs": self.pkgs, "components": [comp]}
        with mock.patch.object(setup, "find_tool", return_value="codex"), \
                mock.patch.object(setup, "run", return_value=run_result), \
                mock.patch.object(setup, "cli_snapshot", return_value={"plugin": "x"}):
            return setup.apply(self.env, report, allow_repoint=True)

    def rollback_with(self, snapshot, run=None):
        with mock.patch.object(setup, "find_tool", return_value="codex"), \
                mock.patch.object(setup, "cli_snapshot", return_value=snapshot), \
                mock.patch.object(setup, "run", side_effect=run or (lambda cmd, env, **kw: (0, "", ""))):
            return setup.rollback(self.env, None)

    def manifest(self, backup_id):
        return json.loads((self.env.aiws / "backups" / backup_id / "manifest.json").read_text(encoding="utf-8"))

    def test_mark_without_paths_marks_nothing(self):
        backup = setup.Backup(self.env)
        one, two = Path(self.temp.name) / "one", Path(self.temp.name) / "two"
        backup.save(one)
        backup.save(two)
        one.write_text("1", encoding="utf-8")
        backup.mark(one)
        two.write_text("user", encoding="utf-8")
        backup.mark()
        self.assertIn("after", backup.entries[0])
        self.assertNotIn("after", backup.entries[1])

    def test_undo_is_registered_only_for_completed_actions(self):
        with self.assertRaises(setup.SetupError):
            self.apply_with(self.codex_component(setup.REPOINT, "0.8.0", "C:/old"), run_result=(1, "", "boom"))
        backup_id = setup.load_state(self.env)["pending_backup"]
        self.assertEqual(self.manifest(backup_id)["undo"], [])

    def test_update_of_absent_plugin_undoes_by_removing_it(self):
        done = self.apply_with(self.codex_component(setup.UPDATE, version=None))
        undo = self.manifest(done["backup"])["undo"]
        self.assertEqual([(u["phase"], u["cmd"][1:]) for u in undo],
                         [("before_files", ["plugin", "remove", setup.PLUGIN_ID])])

    def test_failed_undo_stops_keeps_blocked_and_resumes(self):
        done = self.apply_with(self.codex_component(setup.MISSING))
        channel = self.env.aiws / "channels" / "openai"
        calls = []
        results = self.rollback_with({"plugin": "x"}, run=lambda cmd, env, **kw: calls.append(cmd) or (1, "", "locked"))
        self.assertEqual(len(calls), 1)  # stops at the first failure
        self.assertEqual([r["result"] for r in results if r["result"] != "REFERENCE"], ["FAILED"])
        self.assertTrue(channel.exists())  # AIWS files untouched after a failed undo
        self.assertEqual(setup.load_state(self.env)["pending_backup"], done["backup"])
        results = self.rollback_with({"plugin": "changed by the user"})
        self.assertEqual(results[0]["result"], "SKIPPED")  # never undo over later agent changes
        results = self.rollback_with({"plugin": "x"})
        self.assertEqual([r["result"] for r in results].count("UNDONE"), 2)
        self.assertFalse(channel.exists())
        self.assertFalse(setup.load_state(self.env).get("pending_backup"))
        with self.assertRaisesRegex(setup.SetupError, "already rolled back"):
            setup.rollback(self.env, done["backup"])

    def test_changed_state_file_is_not_marked_rolled_back(self):
        done = setup.apply(self.env, self.report("codex"), allow_repoint=False)
        state = setup.load_state(self.env)
        state["note"] = "edited"
        (self.env.aiws / "state.json").write_text(json.dumps(state), encoding="utf-8")
        results = {Path(r["path"]).name: r["result"] for r in setup.rollback(self.env, done["backup"])}
        self.assertEqual(results["state.json"], "SKIPPED")
        self.assertNotIn("rolled_back", self.manifest(done["backup"]))
        self.assertEqual(setup.load_state(self.env)["pending_backup"], done["backup"])

    def test_interrupted_entry_is_never_restored_blindly(self):
        done = setup.apply(self.env, self.report("codex"), allow_repoint=False)
        manifest = self.manifest(done["backup"])
        for entry in manifest["entries"]:
            entry.pop("after", None)
        (self.env.aiws / "backups" / done["backup"] / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
        results = setup.rollback(self.env, done["backup"])
        self.assertEqual(results[0]["result"], "SKIPPED")
        self.assertTrue(self.env.core_path("codex").exists())


class PackagesTest(unittest.TestCase):
    def test_packages_are_built_outside_the_checkout(self):
        pkgs = setup.Packages()
        try:
            self.assertFalse(pkgs.temp.resolve().is_relative_to(setup.REPO.resolve()))
            self.assertEqual(set(pkgs.zips), {"claude", "openai"})
            for name in setup.SKILLS:
                self.assertEqual(pkgs.skill_tree(name), setup.tree(setup.REPO / "skills" / name))
            catalog = json.loads((pkgs.openai / ".agents" / "plugins" / "marketplace.json").read_text(encoding="utf-8"))
            self.assertEqual(catalog["plugins"][0]["source"]["path"], "./ai-work-system")
        finally:
            pkgs.close()


if __name__ == "__main__":
    unittest.main()

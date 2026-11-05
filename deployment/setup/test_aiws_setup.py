"""Agent-free checks for the A.I.W.S. setup engine (real CLIs are exercised in clean-room runs)."""
import hashlib
import json
import os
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
        self.assertFalse(setup.pending_path(self.env).exists())
        setup.pending_path(self.env).write_text(done["backup"], encoding="utf-8")  # simulate an interrupted run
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


class FakeCodex:
    """Stateful stand-in for the Codex CLI: commands mutate state, and may fail after mutating."""

    def __init__(self, market=None, plugin=None):
        self.market, self.plugin = market, plugin
        self.versions = {market: plugin} if market and plugin else {}  # what each marketplace folder would install
        self.fail = {}  # verb -> "before" | "after": fail without or after applying the change
        self.calls = []

    def run(self, cmd, env, **kwargs):
        if cmd[1:3] == ["plugin", "marketplace"]:
            verb = "marketplace " + cmd[3]
        elif cmd[1] == "plugin":
            verb = "plugin " + cmd[2]
        else:
            return (0, "", "")
        self.calls.append(verb)
        mode = self.fail.pop(verb, None)
        if mode == "before":
            return (1, "", f"{verb} refused")
        if verb == "marketplace add":
            self.market = setup.norm_path(cmd[4])
        elif verb == "marketplace remove":
            self.market, self.plugin = None, None
        elif verb == "plugin add":
            if not self.market:
                return (1, "", "no marketplace")
            self.plugin = self.versions.get(self.market, setup.canonical_version())
        elif verb == "plugin remove":
            self.plugin = None
        return (1, "", f"{verb} failed after mutation") if mode == "after" else (0, "{}", "")

    def snapshot(self, cid, env, tools):
        return {"market": self.market, "plugin": self.plugin, "enabled": True if self.plugin else None}

    def patches(self):
        return (mock.patch.object(setup, "find_tool", return_value="codex"),
                mock.patch.object(setup, "run", side_effect=self.run),
                mock.patch.object(setup, "cli_snapshot", side_effect=self.snapshot))


class ConvergenceTest(TempEnvCase):
    """Re-review findings: partial failures, later user changes, resume and preflight."""

    def codex(self, state, version=None, current=None):
        actions = {setup.MISSING: ["codex_add", "codex_install"], setup.UPDATE: ["codex_install"],
                   setup.REPOINT: ["codex_remove", "codex_add", "codex_install"]}[state]
        return {"id": "plugin:codex", "state": state, "actions": ["stage_channels"] + actions, "version": version,
                "current": current, "evidence": "", "consent": None}

    def go(self, fake, func, *args, **kwargs):
        a, b, c = fake.patches()
        with a, b, c:
            return func(*args, **kwargs)

    def apply(self, fake, comp):
        report = {"facts": {"source_head": "test"}, "_pkgs": self.pkgs, "components": [comp]}
        return self.go(fake, setup.apply, self.env, report, allow_repoint=True)

    def rollback(self, fake, backup_id=None):
        return self.go(fake, setup.rollback, self.env, backup_id)

    def pending(self):
        path = setup.pending_path(self.env)
        return path.read_text(encoding="utf-8") if path.is_file() else None

    def results(self, results):
        return [r["result"] for r in results if r["result"] != "REFERENCE"]

    def test_cli_that_mutates_then_fails_is_converged_back(self):
        fake = FakeCodex()
        fake.fail["marketplace add"] = "after"
        with self.assertRaises(setup.SetupError):
            self.apply(fake, self.codex(setup.MISSING))
        self.assertTrue(fake.market and self.pending())
        self.rollback(fake)
        self.assertEqual((fake.market, fake.plugin), (None, None))
        self.assertFalse((self.env.aiws / "channels" / "openai").exists())
        self.assertIsNone(self.pending())

    def test_repoint_returns_to_the_previous_marketplace(self):
        old = setup.norm_path(Path(self.temp.name) / "old-checkout")
        fake = FakeCodex(market=old, plugin="0.7.1")
        done = self.apply(fake, self.codex(setup.REPOINT, "0.7.1", old))
        self.assertEqual(fake.market, setup.norm_path(self.env.aiws / "channels" / "openai"))
        self.rollback(fake)
        self.assertEqual((fake.market, fake.plugin), (old, "0.7.1"))
        with self.assertRaisesRegex(setup.SetupError, "already rolled back"):
            self.rollback(fake, done["backup"])

    def test_later_user_change_is_refused_without_changes(self):
        fake = FakeCodex()
        self.apply(fake, self.codex(setup.MISSING))
        fake.market = setup.norm_path(Path(self.temp.name) / "user-choice")
        fake.calls.clear()
        results = self.rollback(fake)
        self.assertEqual(self.results(results), ["SKIPPED"])
        self.assertEqual(fake.calls, [])
        self.assertTrue((self.env.aiws / "channels" / "openai").exists())
        self.assertIsNone(self.pending())

    def test_failed_undo_blocks_applies_then_resumes(self):
        fake = FakeCodex()
        self.apply(fake, self.codex(setup.MISSING))
        fake.fail["plugin remove"] = "before"
        self.assertEqual(self.results(self.rollback(fake))[-1], "FAILED")
        self.assertTrue(self.pending())
        with self.assertRaisesRegex(setup.SetupError, "did not finish"):
            self.apply(fake, self.codex(setup.MISSING))
        self.rollback(fake)  # resumes from the real current state
        self.assertEqual((fake.market, fake.plugin), (None, None))
        self.assertIsNone(self.pending())

    def test_partial_undo_then_user_change_is_refused(self):
        fake = FakeCodex()
        self.apply(fake, self.codex(setup.MISSING))
        fake.fail["marketplace remove"] = "before"
        self.rollback(fake)  # plugin removed, marketplace removal failed
        fake.market = setup.norm_path(Path(self.temp.name) / "user-choice")
        fake.calls.clear()
        self.assertEqual(self.results(self.rollback(fake)), ["SKIPPED"])
        self.assertEqual(fake.calls, [])

    def test_inventory_error_is_never_proof(self):
        fake = FakeCodex()
        self.apply(fake, self.codex(setup.MISSING))
        with mock.patch.object(setup, "find_tool", return_value="codex"), \
                mock.patch.object(setup, "run", side_effect=fake.run), \
                mock.patch.object(setup, "cli_snapshot", return_value={"error": "inventory unavailable"}):
            results = setup.rollback(self.env, None)
        self.assertEqual(self.results(results), ["SKIPPED"])
        self.assertEqual((fake.market is not None, fake.plugin is not None), (True, True))

    def test_update_of_absent_plugin_rolls_back_to_absent(self):
        channel = setup.norm_path(self.env.aiws / "channels" / "openai")
        fake = FakeCodex(market=channel)
        self.apply(fake, self.codex(setup.UPDATE))
        self.assertTrue(fake.plugin)
        self.rollback(fake)
        self.assertIsNone(fake.plugin)

    def test_changed_files_are_found_before_any_agent_change(self):
        fake = FakeCodex()
        self.apply(fake, self.codex(setup.MISSING))
        state = self.env.aiws / "state.json"
        state.write_bytes(state.read_bytes() + b" ")
        edited = state.read_bytes()
        fake.calls.clear()
        self.assertEqual(self.results(self.rollback(fake)), ["SKIPPED"])
        self.assertEqual(fake.calls, [])
        self.assertEqual(state.read_bytes(), edited)  # a user-changed file is never rewritten

    def test_partial_write_is_rolled_back(self):
        def partial(source, target):
            Path(target).write_bytes(b"partial")
            raise OSError("disk full")
        with mock.patch.object(setup.shutil, "copyfile", partial):
            with self.assertRaises(OSError):
                setup.apply(self.env, self.report("codex"), allow_repoint=False)
        self.assertTrue(self.pending())
        results = {Path(r["path"]).name: r["result"] for r in setup.rollback(self.env, None)}
        self.assertEqual(results["AGENTS.md"], "RESTORED")
        self.assertFalse(self.env.core_path("codex").exists())
        self.assertIsNone(self.pending())

    def test_interrupted_entry_is_never_restored_blindly(self):
        done = setup.apply(self.env, self.report("codex"), allow_repoint=False)
        path = self.env.aiws / "backups" / done["backup"] / "manifest.json"
        manifest = json.loads(path.read_text(encoding="utf-8"))
        for entry in manifest["entries"]:
            entry.pop("after", None)
        path.write_text(json.dumps(manifest), encoding="utf-8")
        self.assertEqual(self.results(setup.rollback(self.env, done["backup"])), ["SKIPPED"])
        self.assertTrue(self.env.core_path("codex").exists())

    def test_agent_never_reached_does_not_block_recovery(self):
        fake = FakeCodex()
        fake.fail["marketplace add"] = "before"
        untouched = {"market": None, "plugin": None, "enabled": None}
        claude = {"id": "plugin:claude", "state": setup.MISSING, "actions": ["stage_channels", "claude_add", "claude_install"],
                  "version": None, "current": None, "evidence": "", "consent": None}
        report = {"facts": {"source_head": "test"}, "_pkgs": self.pkgs, "components": [self.codex(setup.MISSING), claude]}
        snapshot = lambda cid, env, tools: untouched if cid == "plugin:claude" else fake.snapshot(cid, env, tools)
        with mock.patch.object(setup, "find_tool", return_value="codex"), \
                mock.patch.object(setup, "run", side_effect=fake.run), \
                mock.patch.object(setup, "cli_snapshot", side_effect=snapshot):
            with self.assertRaises(setup.SetupError):
                setup.apply(self.env, report, allow_repoint=True)
            results = setup.rollback(self.env, None)
        self.assertNotIn("SKIPPED", self.results(results))
        self.assertIsNone(self.pending())
        self.assertFalse((self.env.aiws / "channels").exists() and any((self.env.aiws / "channels").iterdir()))

    def test_filesystem_error_during_rollback_keeps_applies_blocked(self):
        done = setup.apply(self.env, self.report("codex"), allow_repoint=False)
        with mock.patch.object(Path, "unlink", side_effect=OSError("in use")):
            results = setup.rollback(self.env, done["backup"])
        self.assertIn("FAILED", self.results(results))
        self.assertEqual(self.pending(), done["backup"])
        results = setup.rollback(self.env, None)  # resumes once the file is free
        self.assertNotIn("FAILED", self.results(results))
        self.assertFalse(self.env.core_path("codex").exists())
        self.assertIsNone(self.pending())

    def test_added_empty_directory_is_a_change(self):
        fake = FakeCodex()
        self.apply(fake, self.codex(setup.MISSING))
        added = self.env.aiws / "channels" / "openai" / "user-empty"
        added.mkdir()
        self.assertEqual(self.results(self.rollback(fake)), ["SKIPPED"])
        self.assertTrue(added.is_dir())

    def test_explicit_rollback_cannot_bypass_an_unfinished_one(self):
        first = setup.apply(self.env, self.report("codex"), allow_repoint=False)
        setup.pending_path(self.env).write_text("20990101T000000000000Z", encoding="utf-8")
        with self.assertRaisesRegex(setup.SetupError, "unfinished"):
            setup.rollback(self.env, first["backup"])
        self.assertTrue(self.env.core_path("codex").exists())

    def test_unreported_plugin_location_is_an_inventory_error(self):
        listing = {("plugin", "marketplace", "list", "--json"): [{"name": setup.MARKETPLACE, "path": "C:/x"}],
                   ("plugin", "list", "--json"): [{"id": setup.PLUGIN_ID, "scope": "user", "version": "1", "enabled": True}]}
        with mock.patch.object(setup, "run_json", side_effect=lambda cmd, env: listing[tuple(cmd[1:])]):
            snapshot = setup.cli_snapshot("plugin:claude", self.env, {"claude": "claude"})
        self.assertIn("error", snapshot)

    def test_empty_or_relative_plugin_paths_are_inventory_errors(self):
        for path in ("", "relative/dir"):
            listing = [{"name": setup.PLUGIN, "version": "1", "enabled": True, "path": path}]
            with mock.patch.object(setup, "run_json", return_value=listing):
                self.assertIn("error", setup.cli_snapshot("plugin:antigravity", self.env, {"antigravity": "agy"}))

    def test_links_are_fingerprinted_by_target_and_never_backed_up(self):
        target_a, target_b = self.env.home / "a", self.env.home / "b"
        (target_a / "child").mkdir(parents=True)
        target_b.mkdir()
        link = self.env.home / "link"

        def make(target):
            try:
                link.symlink_to(target, target_is_directory=True)
            except OSError:
                # Windows without the symlink privilege: a junction is the same risk and needs none.
                if os.name != "nt" or subprocess.run(["cmd", "/c", "mklink", "/J", str(link), str(target)],
                                                     capture_output=True).returncode != 0:
                    self.skipTest("cannot create directory links here")

        def remove():
            os.rmdir(link) if os.name == "nt" and not link.is_symlink() else link.unlink()
        make(target_a)
        first = setup.fingerprint(link)
        remove()
        make(target_b)
        self.assertNotEqual(first, setup.fingerprint(link))
        self.assertIsNone(setup.real_dir(link))
        with self.assertRaisesRegex(setup.SetupError, "link"):
            setup.Backup(self.env).save(link)
        remove()
        make(target_a)
        self.assertTrue(setup.is_link(link))
        with self.assertRaisesRegex(setup.SetupError, "link"):  # writes never pass through a linked ancestor
            setup.Backup(self.env).save(link / "child")

    def test_linked_aiws_home_or_metadata_is_refused_before_any_write(self):
        def junction(link, target):
            target.mkdir(parents=True, exist_ok=True)
            try:
                link.symlink_to(target, target_is_directory=True)
            except OSError:
                if os.name != "nt" or subprocess.run(["cmd", "/c", "mklink", "/J", str(link), str(target)],
                                                     capture_output=True).returncode != 0:
                    self.skipTest("cannot create directory links here")
        elsewhere = Path(self.temp.name) / "elsewhere"
        junction(self.env.aiws, elsewhere)
        with self.assertRaisesRegex(setup.SetupError, "link"):
            setup.apply(self.env, self.report("codex"), allow_repoint=False)
        self.assertEqual(list(elsewhere.iterdir()), [])
        self.assertFalse(self.env.core_path("codex").exists())
        os.rmdir(self.env.aiws) if not self.env.aiws.is_symlink() else self.env.aiws.unlink()
        self.env.aiws.mkdir()
        junction(self.env.aiws / "backups", elsewhere)
        with self.assertRaisesRegex(setup.SetupError, "link"):
            setup.apply(self.env, self.report("codex"), allow_repoint=False)
        with self.assertRaisesRegex(setup.SetupError, "link"):
            setup.rollback(self.env, None)
        self.assertEqual(list(elsewhere.iterdir()), [])
        # A link deeper inside the AIWS home (one backup directory) is refused as well.
        os.rmdir(self.env.aiws / "backups") if not (self.env.aiws / "backups").is_symlink() else (self.env.aiws / "backups").unlink()
        done = setup.apply(self.env, self.report("codex"), allow_repoint=False)
        moved = Path(self.temp.name) / "moved-backup"
        (self.env.aiws / "backups" / done["backup"]).rename(moved)
        junction(self.env.aiws / "backups" / done["backup"], moved)
        manifest = (moved / "manifest.json").read_bytes()
        with self.assertRaisesRegex(setup.SetupError, "link"):
            setup.rollback(self.env, done["backup"])
        self.assertEqual((moved / "manifest.json").read_bytes(), manifest)
        self.assertTrue(self.env.core_path("codex").exists())

    def test_unreadable_directories_fail_closed(self):
        (self.env.aiws / "reports").mkdir(parents=True)
        def denied(top, topdown=True, onerror=None, followlinks=False):
            onerror(PermissionError(13, "Access is denied", str(top)))
            return iter(())
        with mock.patch.object(setup.os, "walk", side_effect=denied):
            with self.assertRaisesRegex(setup.SetupError, "cannot inspect"):
                setup.require_unlinked_aiws(self.env)
            with self.assertRaisesRegex(setup.SetupError, "cannot inspect"):
                setup.tree(self.env.aiws)

    def test_mark_without_paths_marks_nothing(self):
        backup = setup.Backup(self.env)
        one, two = self.env.home / "one", self.env.home / "two"
        backup.save(one)
        backup.save(two)
        one.write_text("1", encoding="utf-8")
        backup.mark(one)
        two.write_text("user", encoding="utf-8")
        backup.mark()
        self.assertIn("after", backup.entries[0])
        self.assertNotIn("after", backup.entries[1])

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

"""Agent-free checks for the AIWS setup engine (real CLIs are exercised in clean-room runs)."""
import contextlib
import hashlib
import importlib.util
import io
import json
import os
import shutil
import subprocess
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest import mock

import aiws_setup as setup

# Tests never see the AIEWS store or pauses of the machine they run on: AIEWS_HOME points at a folder that is never created.
for _name in ("AIEWS_MEMORY_DB", "AIEWS_MEMORY", "AIEWS_CONTINUITY", "AIWS_MEMORY_DB"):
    os.environ.pop(_name, None)
os.environ["AIEWS_HOME"] = str(Path(__file__).resolve().parents[2] / "scratch" / "tmp-no-aiews-home")

CORE = setup.CANONICAL_CORE.read_bytes()
TOOLS = {"codex": "codex", "claude": "claude", "antigravity": "agy"}
PREVIOUS_RELEASE = "v0.9.500"
OLD_COMPANION_BEGIN = ("<!-- BEGIN AIEWS Strategic Companion 0.9.500 "
                       "(managed by AIEWS setup; edit outside these markers) -->")
OLD_COMPANION_END = "<!-- END AIEWS Strategic Companion -->"


def release_bytes(relative):
    return subprocess.check_output(["git", "-C", str(setup.REPO), "show", f"{PREVIOUS_RELEASE}:{relative}"])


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
        self.assertEqual(setup.detect_core("antigravity", self.env, dict(TOOLS, antigravity=None), {})["state"],
                         setup.UNAVAILABLE)
        previous = subprocess.run(["git", "-C", str(setup.REPO), "show", "d7eeae2:worker/worker_core.md"],
                                  capture_output=True)
        if previous.returncode == 0:
            self.assertEqual(self.state("antigravity", previous.stdout), setup.UPDATE)

    def test_normalization_preserves_extra_newline_and_lone_cr(self):
        self.assertEqual(self.state("codex", CORE + b"\n"), setup.CONFLICT)
        self.assertEqual(self.state("codex", CORE.replace(b"\n", b"\r")), setup.CONFLICT)

    def test_0_9_500_core_is_update_with_or_without_the_approved_adapter(self):
        previous = release_bytes("worker/aiews-worker.md")
        self.assertEqual(self.state("antigravity", previous), setup.UPDATE)
        (self.env.claude / "environment_adapter.md").write_bytes(b"synthetic adapter\n")
        self.assertEqual(self.state("claude", previous + b"\n@environment_adapter.md\n"), setup.UPDATE)

    def test_owned_hash_does_not_authorize_unknown_instruction_content(self):
        path = self.env.core_path("codex")
        unknown = CORE + b"\nunknown instruction\n"
        path.write_bytes(unknown)
        state = {"files": {str(path): setup.sha(unknown)}}
        self.assertEqual(setup.detect_core("codex", self.env, TOOLS, state)["state"], setup.CONFLICT)

    def test_composition_rejects_missing_adapter(self):
        previous = subprocess.check_output(["git", "-C", str(setup.REPO), "show", "v0.8.3:worker/worker_core.md"])
        self.assertEqual(self.state("claude", previous + b"\n@environment_adapter.md\n"), setup.CONFLICT)

    def test_composition_rejects_linked_adapter(self):
        previous = subprocess.check_output(["git", "-C", str(setup.REPO), "show", "v0.8.3:worker/worker_core.md"])
        adapter = self.env.claude / "environment_adapter.md"
        adapter.write_bytes(b"synthetic adapter\n")
        original = setup.is_link
        with mock.patch.object(setup, "is_link", side_effect=lambda p: p == adapter or original(p)):
            self.assertEqual(self.state("claude", previous + b"\n@environment_adapter.md\n"), setup.CONFLICT)

    def test_composition_rejects_actual_adapter_symlink(self):
        previous = subprocess.check_output(["git", "-C", str(setup.REPO), "show", "v0.8.3:worker/worker_core.md"])
        target = self.env.claude / "synthetic-adapter.md"
        target.write_bytes(b"synthetic adapter\n")
        try:
            (self.env.claude / "environment_adapter.md").symlink_to(target)
        except OSError as error:
            self.skipTest(f"symlink creation unavailable: {error.winerror if hasattr(error, 'winerror') else error.errno}")
        self.assertEqual(self.state("claude", previous + b"\n@environment_adapter.md\n"), setup.CONFLICT)

    def test_composition_rejects_unapproved_adapter_instruction(self):
        previous = subprocess.check_output(["git", "-C", str(setup.REPO), "show", "v0.8.3:worker/worker_core.md"])
        (self.env.claude / "environment_adapter.md").write_bytes(b"synthetic adapter\n")
        self.assertEqual(self.state("claude", previous + b"\n@other_adapter.md\n"), setup.CONFLICT)

    def test_root_redirects_setup_paths_but_inherits_other_cli_environment(self):
        inherited = {"APPDATA": "appdata-sentinel", "LOCALAPPDATA": "localappdata-sentinel",
                     "XDG_CONFIG_HOME": "xdg-config-sentinel", "XDG_DATA_HOME": "xdg-data-sentinel"}
        with mock.patch.dict(os.environ, inherited):
            env = setup.Env(Path(self.temp.name))
        for name, value in inherited.items():
            self.assertEqual(env.vars[name], value)
        self.assertTrue(env.home.is_relative_to(Path(self.temp.name).resolve()))
        self.assertTrue(all(path.is_relative_to(env.home) for path in
                            (env.aiws, env.codex, env.claude, env.gemini)))
        for name in ("HOME", "USERPROFILE", "AIWS_HOME", "CODEX_HOME", "CLAUDE_CONFIG_DIR"):
            self.assertTrue(Path(env.vars[name]).is_relative_to(env.home))

    def test_root_report_does_not_claim_cli_isolation(self):
        report = {"facts": {"aiws_version": "test", "os": "test", "python": "test", "source": "test",
                            "source_head": "test", "aiws_home": "test-home", "isolated_root": "test-root"},
                  "components": []}
        text = setup.markdown(report, {})
        self.assertIn("redirected root `test-root`; native CLI state may remain outside it", text)
        self.assertNotIn("isolated root", text)
        self.assertIn("does not verify tool events or instruction provenance", text)

    def test_fingerprints_match_history(self):
        for entry in json.loads(setup.FINGERPRINTS.read_text(encoding="utf-8"))["previous"]:
            shown = subprocess.run(["git", "-C", str(setup.REPO), "show", entry["source"]], capture_output=True)
            if shown.returncode != 0:
                self.skipTest("Git history unavailable (shallow checkout)")
            self.assertEqual(hashlib.sha256(setup.normalize(shown.stdout)).hexdigest(), entry["sha256"])
            self.assertNotEqual(entry["sha256"], hashlib.sha256(setup.normalize(CORE)).hexdigest())



class LiveProbeTest(unittest.TestCase):
    def probe(self, stdout, stderr="", code=0, agent="codex"):
        with mock.patch.object(setup, "find_tool", return_value="fake-cli"), \
                mock.patch.object(setup, "run", return_value=(code, stdout, stderr)):
            return setup.live_probe(agent, mock.sentinel.env)

    def test_two_line_response_and_namespaced_ids(self):
        ids = ", ".join(setup.SKILLS)
        response = self.probe("Orchestrator approves first\n" + ids + "\n")
        self.assertEqual(response["result"], setup.PASS)
        namespaced = ", ".join("aiws:" + name for name in setup.SKILLS)
        response = self.probe('Line 1: `Orchestrator approves first`\nLine 2: ' + namespaced)
        self.assertEqual(response["result"], setup.PASS)
        self.assertEqual(response["skills_seen"], list(setup.SKILLS))

    def test_stderr_is_never_answer_evidence(self):
        gate = "Orchestrator approves first"
        ids = ", ".join(setup.SKILLS)
        self.assertNotEqual(self.probe("", gate + "\n" + ids)["result"], setup.PASS)
        self.assertNotEqual(self.probe(gate + "\nNONE", ids)["result"], setup.PASS)
        self.assertNotEqual(self.probe("NONE\n" + ids, gate)["result"], setup.PASS)

    def test_substrings_and_wrapped_or_echoed_text_do_not_pass(self):
        ids = ", ".join(setup.SKILLS)
        bad_id = ", ".join(name + "-extra" for name in setup.SKILLS)
        self.assertNotEqual(self.probe("Orchestrator approves first\n" + bad_id)["result"], setup.PASS)
        bad_prefix = ", ".join("extra-" + name for name in setup.SKILLS)
        self.assertNotEqual(self.probe("Orchestrator approves first\n" + bad_prefix)["result"], setup.PASS)
        self.assertNotEqual(self.probe("Not Orchestrator approves first\n" + ids)["result"], setup.PASS)
        wrapped = self.probe("diagnostic output\nOrchestrator approves first\n" + ids)
        self.assertEqual(wrapped["result"], setup.UNKNOWN)
        self.assertEqual(wrapped["error"], "unrecognized stdout response format")
        self.assertEqual(self.probe(setup.LIVE_PROMPT + "\nOrchestrator approves first\n" + ids)["result"], setup.UNKNOWN)

    def test_unknown_first_line_and_explicit_none_are_distinct(self):
        ids = ", ".join(setup.SKILLS)
        for first in ("CLI diagnostic header", "Not Orchestrator approves first", "Line 1: unexpected wrapper"):
            with self.subTest(first=first):
                response = self.probe(first + "\n" + ids)
                self.assertEqual(response["result"], setup.UNKNOWN)
                self.assertEqual(response["error"], "unrecognized stdout response format")
        for second in (ids, "NONE"):
            with self.subTest(second=second):
                response = self.probe("NONE\n" + second)
                self.assertEqual(response["result"], "FAIL")
                self.assertIsNone(response["error"])

    def test_missing_and_error_responses_do_not_pass(self):
        ids = ", ".join(setup.SKILLS)
        self.assertEqual(self.probe("Orchestrator approves first\nNONE")["result"], "FAIL")
        self.assertEqual(self.probe("Orchestrator approves first\nNONE", agent="antigravity")["result"], "PARTIAL")
        self.assertEqual(self.probe("Orchestrator approves first\n" + ids, code=1)["result"], setup.UNKNOWN)


class ApplyRollbackTest(unittest.TestCase):
    def test_approved_adapter_compositions_upgrade_idempotently_and_restore_exact_bytes(self):
        previous = subprocess.check_output(["git", "-C", str(setup.REPO), "show", "v0.8.3:worker/worker_core.md"])
        all_tools = TOOLS
        bom = b"\xef\xbb\xbf"
        cases = [(agent, b"") for agent in ("codex", "claude", "antigravity")] + [("claude", bom), ("codex", bom)]
        for agent, prefix in cases:
            with self.subTest(agent=agent, bom=bool(prefix)), tempfile.TemporaryDirectory() as temp:
                env = setup.Env(Path(temp))
                path = env.core_path(agent)
                path.parent.mkdir(parents=True, exist_ok=True)
                adapter = env.claude / "environment_adapter.md"
                adapter.parent.mkdir(parents=True, exist_ok=True)
                adapter.write_bytes(b"private adapter sentinel\r\n")
                adapter_path = adapter.as_posix()
                if agent == "claude":
                    suffix = b"\n@environment_adapter.md\n"
                else:
                    suffix = ("\nEnvironment Adapter: at the start of every session, read `" + adapter_path +
                              "` and apply it as the Environment Adapter described in section 6." +
                              (" This agent does not expand `@file` imports, so this explicit instruction replaces "
                               "the previous `@environment_adapter.md` line." if agent in ("codex", "antigravity") else "") + "\n").encode()
                newline = b"\r\n" if agent == "codex" else b"\n"
                original = prefix + (previous + suffix).replace(b"\n", newline)
                path.write_bytes(original)
                pkgs = setup.Packages()
                try:
                    def report():
                        return {"facts": {"source_head": "test"}, "_pkgs": pkgs,
                                "components": [setup.detect_core(agent, env, all_tools, setup.load_state(env))]}
                    planned = report()
                    self.assertEqual(planned["components"][0]["state"], setup.UPDATE)
                    changed = original + b"unknown concurrent edit\n"
                    path.write_bytes(changed)
                    self.assertEqual(report()["components"][0]["state"], setup.CONFLICT)
                    with self.assertRaisesRegex(setup.SetupError, "changed since diagnosis"):
                        setup.apply(env, planned, allow_repoint=False)
                    setup.rollback(env, None)
                    self.assertEqual(path.read_bytes(), changed)
                    path.write_bytes(original)
                    done = setup.apply(env, report(), allow_repoint=False)
                    self.assertEqual(path.read_bytes(), prefix + (CORE + suffix).replace(b"\n", newline))
                    self.assertEqual(adapter.read_bytes(), b"private adapter sentinel\r\n")
                    self.assertEqual(report()["components"][0]["state"], setup.PASS)
                    self.assertIsNone(setup.apply(env, report(), allow_repoint=False)["backup"])
                    installed = path.read_bytes()
                    path.write_bytes(installed + b"unknown later edit\n")
                    self.assertEqual(report()["components"][0]["state"], setup.CONFLICT)
                    self.assertTrue(any(r["result"] == "SKIPPED" for r in setup.rollback(env, done["backup"])))
                    self.assertEqual(path.read_bytes(), installed + b"unknown later edit\n")
                    path.write_bytes(installed)
                    results = setup.rollback(env, done["backup"])
                    self.assertTrue(any(r["path"] == str(path) and r["result"] == "RESTORED" for r in results))
                    self.assertEqual(path.read_bytes(), original)
                    self.assertEqual(adapter.read_bytes(), b"private adapter sentinel\r\n")
                finally:
                    pkgs.close()

    def test_composition_rejects_unknown_and_detects_intervening_edit(self):
        previous = subprocess.check_output(["git", "-C", str(setup.REPO), "show", "v0.8.3:worker/worker_core.md"])
        with tempfile.TemporaryDirectory() as temp:
            env = setup.Env(Path(temp))
            path = env.core_path("claude")
            (env.claude / "environment_adapter.md").write_bytes(b"adapter sentinel\n")
            path.write_bytes(previous + b"\n@environment_adapter.md\n")
            pkgs = setup.Packages()
            try:
                report = {"facts": {"source_head": "test"}, "_pkgs": pkgs,
                          "components": [setup.detect_core("claude", env, TOOLS, {})]}
                self.assertEqual(report["components"][0]["state"], setup.UPDATE)
                changed = path.read_bytes() + b"unknown addition\n"
                path.write_bytes(changed)
                self.assertEqual(setup.detect_core("claude", env, TOOLS, {})["state"], setup.CONFLICT)
                with self.assertRaisesRegex(setup.SetupError, "changed since diagnosis"):
                    setup.apply(env, report, allow_repoint=False)
                setup.rollback(env, None)
                self.assertEqual(path.read_bytes(), changed)
            finally:
                pkgs.close()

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

    def test_checkout_marketplace_requires_repoint_consent(self):
        checkout = str(setup.REPO / "dist" / "codex")
        listing = {
            ("plugin", "marketplace", "list", "--json"): {"marketplaces": [{"name": setup.MARKETPLACE, "root": checkout}]},
            ("plugin", "list", "--json"): {"installed": []},
        }
        with mock.patch.object(setup, "run_json", side_effect=lambda cmd, env: listing[tuple(cmd[1:])]):
            comp = setup.detect_codex(self.env, {"codex": "codex"}, self.pkgs)
        self.assertEqual(comp["state"], setup.REPOINT)
        self.assertTrue(comp["consent"])
        report = {"facts": {"source_head": "test"}, "_pkgs": self.pkgs, "components": [comp]}
        result = setup.apply(self.env, report, allow_repoint=False)
        self.assertEqual(result["blocked"], ["plugin:codex"])
        self.assertIsNone(result["backup"])

    def test_previous_candidate_version_requires_codex_update(self):
        channel = str(self.env.aiws / "channels" / "codex")
        listing = {
            ("plugin", "marketplace", "list", "--json"): {"marketplaces": [{"name": setup.MARKETPLACE, "root": channel}]},
            ("plugin", "list", "--json"): {"installed": [{"pluginId": setup.PLUGIN_ID, "installed": True,
                                                             "enabled": True, "version": "0.9.0-alpha.1"}]},
        }
        with mock.patch.object(setup, "run_json", side_effect=lambda cmd, env: listing[tuple(cmd[1:])]):
            result = setup.detect_codex(self.env, {"codex": "codex"}, self.pkgs)
        self.assertEqual(result["state"], setup.UPDATE)
        self.assertEqual(result["version"], "0.9.0-alpha.1")
        self.assertIn("codex_install", result["actions"])

    def test_replace_dir_keeps_unrelated_siblings(self):
        target = self.env.aiws / "channels" / "x"
        for sibling in ("x.staging", "x.retired"):
            (target.parent / sibling).mkdir(parents=True)
            (target.parent / sibling / "keep.txt").write_text("user", encoding="utf-8")
        setup.replace_dir(self.pkgs.claude, target)
        setup.replace_dir(self.pkgs.codex, target)
        self.assertEqual(setup.tree(target), setup.tree(self.pkgs.codex))
        names = sorted(p.name for p in target.parent.iterdir())
        self.assertEqual(names, ["x", "x.retired", "x.staging"])

    def test_replace_dir_retries_transient_windows_lock(self):
        """Isolated install 2026-11-15: WinError 5 renaming a freshly copied Skill directory."""
        target = self.env.aiws / "channels" / "x"
        setup.replace_dir(self.pkgs.claude, target)
        real, calls = Path.rename, []

        def flaky(path, dest):
            calls.append(path)
            if len(calls) <= 2:
                raise PermissionError(5, "Access is denied")
            return real(path, dest)

        with mock.patch.object(Path, "rename", flaky), mock.patch.object(setup.time, "sleep"):
            setup.replace_dir(self.pkgs.codex, target)
        self.assertEqual(setup.tree(target), setup.tree(self.pkgs.codex))
        self.assertEqual([p.name for p in target.parent.iterdir()], ["x"])

    def test_replace_dir_persistent_lock_restores_original(self):
        target = self.env.aiws / "channels" / "x"
        setup.replace_dir(self.pkgs.claude, target)
        before = setup.tree(target)
        real = Path.rename

        def locked(path, dest):
            if path.parent.name.startswith(".x.new-"):
                raise PermissionError(5, "Access is denied")
            return real(path, dest)

        with mock.patch.object(Path, "rename", locked), mock.patch.object(setup.time, "sleep"):
            with self.assertRaises(PermissionError):
                setup.replace_dir(self.pkgs.codex, target)
        self.assertEqual(setup.tree(target), before)

    def test_replace_dir_dual_lock_reports_retained_original(self):
        """Independent review: when replacement and restoration both stay locked, the original is kept and named."""
        target = self.env.aiws / "channels" / "x"
        setup.replace_dir(self.pkgs.claude, target)
        before = setup.tree(target)
        real = Path.rename

        def locked(path, dest):
            if Path(dest) == target:
                raise PermissionError(5, "Access is denied")
            return real(path, dest)

        with mock.patch.object(Path, "rename", locked), mock.patch.object(setup.time, "sleep"):
            with self.assertRaises(setup.SetupError) as raised:
                setup.replace_dir(self.pkgs.codex, target)
        kept = [p / "x" for p in target.parent.iterdir() if p.name.startswith(".x.old-")]
        self.assertEqual(len(kept), 1)
        self.assertIn(str(kept[0]), str(raised.exception))
        self.assertEqual(setup.tree(kept[0]), before)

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

    def test_core_change_after_diagnosis_is_preserved_and_rollback_safe(self):
        path = self.env.core_path("codex")
        for previous in (None, subprocess.run(["git", "-C", str(setup.REPO), "show",
                                             "v0.8.3:worker/worker_core.md"],
                                            capture_output=True, check=True).stdout):
            with self.subTest(previous=previous is not None):
                if previous is not None:
                    path.write_bytes(previous)
                report = self.report("codex")
                self.assertIn(report["components"][0]["state"], (setup.MISSING, setup.UPDATE))
                edited = b"user edited after diagnosis\n"
                path.write_bytes(edited)
                with self.assertRaisesRegex(setup.SetupError, "changed since diagnosis"):
                    setup.apply(self.env, report, allow_repoint=False)
                setup.rollback(self.env, None)
                self.assertEqual(path.read_bytes(), edited)
                path.unlink()

    def test_failed_apply_reports_recovery_with_same_root(self):
        def fail_after_pending(env, report, allow_repoint):
            env.aiws.mkdir(parents=True, exist_ok=True)
            setup.pending_path(env).write_text("test-backup", encoding="utf-8")
            raise setup.SetupError("changed since diagnosis")
        stderr = io.StringIO()
        report = {"_pkgs": mock.Mock()}
        with mock.patch.object(setup, "detect", return_value=report), \
                mock.patch.object(setup, "apply", side_effect=fail_after_pending), \
                contextlib.redirect_stderr(stderr):
            result = setup.main(["apply", "--yes", "--root", self.temp.name, "--agents", "codex"])
        self.assertEqual(result, 1)
        self.assertIn("changed since diagnosis", stderr.getvalue())
        self.assertIn("rollback", stderr.getvalue())
        self.assertIn("same --root", stderr.getvalue())

    def test_rollback_reports_backup_refusal_reason(self):
        stdout = io.StringIO()
        result = [{"path": "instructions", "result": "SKIPPED", "reason": "backup copy differs"}]
        with mock.patch.object(setup, "rollback", return_value=result), contextlib.redirect_stdout(stdout):
            code = setup.main(["rollback", "--root", self.temp.name])
        self.assertEqual(code, 2)
        self.assertIn("backup copy differs", stdout.getvalue())

    def test_backup_rejects_mutation_during_copy(self):
        path = self.env.home / "instructions.md"
        path.write_bytes(b"original")
        backup = setup.Backup(self.env)
        real_copy = setup.shutil.copy2
        def mutate(source, target):
            result = real_copy(source, target)
            path.write_bytes(b"user changed during backup")
            return result
        with mock.patch.object(setup.shutil, "copy2", side_effect=mutate):
            with self.assertRaisesRegex(setup.SetupError, "changed during backup"):
                backup.save(path)
        self.assertEqual(path.read_bytes(), b"user changed during backup")
        self.assertEqual(backup.entries, [])
        self.assertEqual((backup.root / "files" / "0").read_bytes(), b"original")

    def test_rollback_rejects_corrupt_backup_before_touching_destination(self):
        path = self.env.core_path("codex")
        previous = subprocess.run(["git", "-C", str(setup.REPO), "show", "v0.8.3:worker/worker_core.md"],
                                  capture_output=True, check=True).stdout
        path.write_bytes(previous)
        done = setup.apply(self.env, self.report("codex"), allow_repoint=False)
        manifest_path = self.env.aiws / "backups" / done["backup"] / "manifest.json"
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        entry = next(e for e in manifest["entries"] if e["path"] == str(path))
        copy = Path(entry["copy"])
        copy.write_bytes(b"corrupted backup")
        results = setup.rollback(self.env, done["backup"])
        self.assertEqual(results[-1]["result"], "SKIPPED")
        self.assertIn("differs", results[-1]["reason"])
        self.assertEqual(path.read_bytes(), CORE)
        self.assertEqual(copy.read_bytes(), b"corrupted backup")
        entry["before"] = None
        manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
        results = setup.rollback(self.env, done["backup"])
        self.assertEqual(results[-1]["result"], "SKIPPED")
        self.assertIn("backup copy is missing", results[-1]["reason"])
        self.assertEqual(path.read_bytes(), CORE)

    def test_failed_restore_copy_preserves_current_file_and_can_resume(self):
        path = self.env.core_path("codex")
        previous = subprocess.run(["git", "-C", str(setup.REPO), "show", "v0.8.3:worker/worker_core.md"],
                                  capture_output=True, check=True).stdout
        path.write_bytes(previous)
        done = setup.apply(self.env, self.report("codex"), allow_repoint=False)
        manifest_path = self.env.aiws / "backups" / done["backup"] / "manifest.json"
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        entry = next(e for e in manifest["entries"] if e["path"] == str(path))
        copy = Path(entry["copy"])
        def partial_file(source, target):
            Path(target).write_bytes(b"partial")
            raise OSError("simulated copy failure")
        with mock.patch.object(setup.shutil, "copy2", side_effect=partial_file):
            results = setup.rollback(self.env, done["backup"])
        self.assertIn("FAILED", [r["result"] for r in results])
        self.assertEqual(path.read_bytes(), CORE)
        self.assertEqual(copy.read_bytes(), previous)
        self.assertEqual(setup.pending_path(self.env).read_text(encoding="utf-8"), done["backup"])
        def corrupt_file(source, target):
            Path(target).write_bytes(b"wrong bytes")
        with mock.patch.object(setup.shutil, "copy2", side_effect=corrupt_file):
            results = setup.rollback(self.env, None)
        self.assertIn("FAILED", [r["result"] for r in results])
        self.assertEqual(path.read_bytes(), CORE)
        self.assertEqual(copy.read_bytes(), previous)
        results = setup.rollback(self.env, None)
        self.assertNotIn("FAILED", [r["result"] for r in results])
        self.assertNotIn("SKIPPED", [r["result"] for r in results])
        self.assertEqual(path.read_bytes(), previous)
        self.assertEqual(copy.read_bytes(), previous)
        self.assertFalse(setup.pending_path(self.env).exists())

    def test_failed_restore_copy_preserves_current_directory_and_can_resume(self):
        target = self.env.aiws / "channels" / "fixture"
        target.mkdir(parents=True)
        (target / "value").write_bytes(b"before")
        backup = setup.Backup(self.env)
        backup.save(target)
        (target / "value").write_bytes(b"current")
        backup.mark(target)
        def partial_tree(source, destination):
            Path(destination).mkdir()
            (Path(destination) / "partial").write_bytes(b"partial")
            raise OSError("simulated copy failure")
        with mock.patch.object(setup.shutil, "copytree", side_effect=partial_tree):
            results = setup.rollback(self.env, backup.id)
        self.assertIn("FAILED", [r["result"] for r in results])
        self.assertEqual((target / "value").read_bytes(), b"current")
        self.assertEqual((Path(backup.entries[0]["copy"]) / "value").read_bytes(), b"before")
        real_rename = Path.rename
        def fail_staged_swap(path, destination):
            if path.name == "new" and Path(destination) == target:
                raise OSError("simulated swap failure")
            return real_rename(path, destination)
        with mock.patch.object(Path, "rename", fail_staged_swap):
            results = setup.rollback(self.env, None)
        self.assertIn("FAILED", [r["result"] for r in results])
        self.assertEqual((target / "value").read_bytes(), b"current")
        results = setup.rollback(self.env, None)
        self.assertNotIn("FAILED", [r["result"] for r in results])
        self.assertEqual((target / "value").read_bytes(), b"before")

    def test_directory_cleanup_failure_reports_and_retains_residue_on_retry(self):
        target = self.env.aiws / "channels" / "fixture"
        target.mkdir(parents=True)
        (target / "value").write_bytes(b"before")
        backup = setup.Backup(self.env)
        backup.save(target)
        (target / "value").write_bytes(b"current")
        backup.mark(target)
        real_rmtree = setup.shutil.rmtree
        def fail_previous(path, *args, **kwargs):
            if Path(path).name == "previous":
                raise OSError("simulated cleanup failure")
            return real_rmtree(path, *args, **kwargs)
        with mock.patch.object(setup.shutil, "rmtree", side_effect=fail_previous):
            results = setup.rollback(self.env, backup.id)
        failure = next(r for r in results if r["result"] == "FAILED")
        residue = next(r for r in results if r["result"] == "REFERENCE")
        self.assertIn(residue["path"], failure["reason"])
        self.assertEqual((Path(residue["path"]) / "value").read_bytes(), b"current")
        self.assertEqual((target / "value").read_bytes(), b"before")
        self.assertEqual((Path(backup.entries[0]["copy"]) / "value").read_bytes(), b"before")
        results = setup.rollback(self.env, None)
        self.assertTrue(any(r["result"] == "REFERENCE" and r["path"] == residue["path"] for r in results))
        self.assertEqual((Path(residue["path"]) / "value").read_bytes(), b"current")

    def test_staging_cleanup_failure_reports_residue_on_retry(self):
        target = self.env.aiws / "fixture"
        target.parent.mkdir(parents=True)
        target.write_bytes(b"before")
        backup = setup.Backup(self.env)
        backup.save(target)
        target.write_bytes(b"current")
        backup.mark(target)
        real_rmtree = setup.shutil.rmtree
        def fail_staging(path, *args, **kwargs):
            if Path(path).name.startswith(".fixture.restore-"):
                raise OSError("simulated staging cleanup failure")
            return real_rmtree(path, *args, **kwargs)
        with mock.patch.object(setup.shutil, "rmtree", side_effect=fail_staging):
            results = setup.rollback(self.env, backup.id)
        failure = next(r for r in results if r["result"] == "FAILED")
        residue = next(r for r in results if r["result"] == "REFERENCE")
        self.assertIn(residue["path"], failure["reason"])
        self.assertTrue(Path(residue["path"]).is_dir())
        self.assertEqual(target.read_bytes(), b"before")
        results = setup.rollback(self.env, None)
        self.assertTrue(any(r["result"] == "REFERENCE" and r["path"] == residue["path"] for r in results))
        self.assertTrue(Path(residue["path"]).is_dir())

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
        self.assertFalse((self.env.aiws / "channels" / "codex").exists())
        self.assertIsNone(self.pending())

    def own(self, *paths):
        """Record paths as unchanged AIWS output, as a previous apply would have."""
        self.env.aiws.mkdir(parents=True, exist_ok=True)
        state = {"files": {str(p): setup.fingerprint(p) for p in paths}}
        (self.env.aiws / "state.json").write_text(json.dumps(state), encoding="utf-8")

    def test_other_agent_apply_never_rewrites_the_claude_channel(self):
        # Claude Code reads its plugin in place from this AIWS-owned channel; it may be the session running setup.
        claude_channel = self.env.aiws / "channels" / "claude"
        (claude_channel / "aiws").mkdir(parents=True)
        (claude_channel / "aiws" / "marker.txt").write_bytes(b"live 0.8.3\r\n")
        self.own(claude_channel)
        before = setup.fingerprint(claude_channel)
        fake = FakeCodex()
        done = self.apply(fake, self.codex(setup.MISSING))
        self.assertEqual(setup.fingerprint(claude_channel), before)
        self.assertEqual(setup.tree(self.env.aiws / "channels" / "codex" / "aiws"), self.pkgs.plugin_tree)
        self.assertEqual(self.results(self.rollback(fake, done["backup"])).count("FAILED"), 0)
        self.assertEqual(setup.fingerprint(claude_channel), before)

    def test_repoint_returns_to_the_previous_marketplace(self):
        old = setup.norm_path(Path(self.temp.name) / "old-checkout")
        fake = FakeCodex(market=old, plugin="0.7.1")
        done = self.apply(fake, self.codex(setup.REPOINT, "0.7.1", old))
        self.assertEqual(fake.market, setup.norm_path(self.env.aiws / "channels" / "codex"))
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
        self.assertTrue((self.env.aiws / "channels" / "codex").exists())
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
        channel = setup.norm_path(self.env.aiws / "channels" / "codex")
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
            target.write(b"partial")
            raise OSError("disk full")
        with mock.patch.object(setup.shutil, "copyfileobj", partial):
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
        added = self.env.aiws / "channels" / "codex" / "user-empty"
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
                setup.replace_dir(self.pkgs.codex, target)
        self.assertEqual(setup.tree(target), original)

    def test_builder_timeout_is_a_setup_error_without_leaks(self):
        before = set(Path(tempfile.gettempdir()).glob("aiws-setup-*"))
        with mock.patch.object(setup.subprocess, "run", side_effect=setup.subprocess.TimeoutExpired("build", 1)):
            with self.assertRaisesRegex(setup.SetupError, "timed out"):
                setup.Packages()
        self.assertEqual(set(Path(tempfile.gettempdir()).glob("aiws-setup-*")), before)


class ProjectPersistenceTest(TempEnvCase):
    """0.9.201: the aiws-continuity hook plugin and repository initialization."""

    def listing(self, agent, market=True, plugin=None):
        channel = str(self.env.aiws / "channels" / ("claude" if agent == "claude" else "codex"))
        if agent == "claude":
            return {("plugin", "marketplace", "list", "--json"): [{"name": setup.MARKETPLACE, "path": channel}] if market else [],
                    ("plugin", "list", "--json"): [dict(id=setup.CONTINUITY_ID, scope="user", **plugin)] if plugin else []}
        if agent == "codex":
            return {("plugin", "marketplace", "list", "--json"): {"marketplaces": [{"name": setup.MARKETPLACE, "root": channel}]
                                                                  if market else []},
                    ("plugin", "list", "--json"): {"installed": [dict(pluginId=setup.CONTINUITY_ID, installed=True, **plugin)]
                                                   if plugin else []}}
        return {("plugin", "list", "--json"): [dict(name=setup.CONTINUITY, **plugin)] if plugin else []}

    def detect(self, agent, **kwargs):
        listing = self.listing(agent, **kwargs)
        with mock.patch.object(setup, "run_json", side_effect=lambda cmd, env: listing[tuple(cmd[1:])]):
            return setup.detect_continuity(agent, self.env, {agent: agent}, self.pkgs)

    def test_packages_carry_one_identical_continuity_plugin(self):
        self.assertTrue(self.pkgs.continuity_tree)
        self.assertIn("hooks/aiws_continuity.py", self.pkgs.continuity_tree)
        self.assertEqual(self.pkgs.continuity_tree, setup.tree(self.pkgs.claude / setup.CONTINUITY))
        self.assertNotIn("hooks/aiws_continuity.py", self.pkgs.plugin_tree)
        catalog = setup.CODEX_CATALOG["plugins"]
        self.assertEqual([c["name"] for c in catalog], [setup.PLUGIN, setup.CONTINUITY])

    def test_detection_states(self):
        for agent in ("claude", "codex", "antigravity"):
            missing = self.detect(agent)
            self.assertEqual(missing["state"], setup.MISSING, agent)
            self.assertNotIn("requires", missing, agent)
            disabled = self.detect(agent, plugin={"version": setup.canonical_version(), "enabled": False})
            self.assertEqual(disabled["state"], setup.CONFLICT, agent)  # a user's disable is respected
            self.assertIn("disabled by the user", disabled["evidence"])
        for agent in ("claude", "codex"):
            dependent = self.detect(agent, market=False)
            self.assertEqual(dependent["requires"], f"plugin:{agent}")
        self.assertEqual(setup.detect_continuity("claude", self.env, {}, self.pkgs)["state"], setup.UNAVAILABLE)

    def test_installed_continuity_is_pass(self):
        channel = self.env.aiws / "channels" / "claude" / setup.CONTINUITY
        setup.replace_dir(self.pkgs.claude / setup.CONTINUITY, channel)
        comp = self.detect("claude", plugin={"version": setup.canonical_version(), "enabled": True})
        self.assertEqual(comp["state"], setup.PASS)

    def test_dependent_component_is_blocked_with_its_marketplace(self):
        main = {"id": "plugin:codex", "state": setup.REPOINT, "actions": ["stage_channels", "codex_remove", "codex_add",
                                                                         "codex_install"], "consent": "x", "evidence": ""}
        cont = {"id": "continuity:codex", "state": setup.MISSING, "actions": ["codex_install"], "requires": "plugin:codex",
                "consent": None, "evidence": ""}
        report = {"facts": {"source_head": "test"}, "_pkgs": self.pkgs, "components": [main, cont]}
        result = setup.apply(self.env, report, allow_repoint=False)
        self.assertEqual(result["blocked"], ["plugin:codex", "continuity:codex"])
        self.assertIsNone(result["backup"])

    def test_requirement_that_will_not_run_blocks_the_dependent(self):
        cont = {"id": "continuity:claude", "state": setup.MISSING, "actions": ["claude_install"],
                "requires": "plugin:claude", "consent": None, "evidence": ""}
        main = {"id": "plugin:claude", "state": setup.CONFLICT, "actions": [], "consent": None, "evidence": ""}
        report = {"facts": {"source_head": "test"}, "_pkgs": self.pkgs, "components": [main, cont]}
        result = setup.apply(self.env, report, allow_repoint=False)
        self.assertEqual(result["blocked"], ["continuity:claude"])
        self.assertIsNone(result["backup"])

    def test_rollback_records_every_plugin_sharing_a_marketplace(self):
        snapshots = []
        state = {"market": "new", "plugin": "1", "enabled": True, "files": "f"}

        def snap(cid, env, tools):
            snapshots.append(cid)
            return dict(state)
        backups = self.env.aiws / "backups" / "b1"
        backups.mkdir(parents=True)
        manifest = {"id": "b1", "entries": [], "references": [], "agents": {
            "plugin:claude": {"pre": {"market": "old", "plugin": "1", "enabled": True, "files": "f"}, "post": dict(state)},
            "continuity:claude": {"pre": {"market": "old", "plugin": "1", "enabled": True, "files": "f"}, "post": dict(state)}}}
        (backups / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")

        def fail(cmd, env, **kwargs):
            state["market"] = None  # the marketplace removal succeeded, the re-add fails
            return (1, "", "refused")
        with mock.patch.object(setup, "cli_snapshot", side_effect=snap), mock.patch.object(setup, "run", side_effect=fail), \
                mock.patch.object(setup, "find_tool", return_value="claude"):
            setup.rollback(self.env, "b1")
        seen = json.loads((backups / "manifest.json").read_text(encoding="utf-8"))["rollback_seen"]
        self.assertEqual(set(seen), {"plugin:claude", "continuity:claude"})
        self.assertIsNone(seen["continuity:claude"]["market"])

    def test_rollback_removes_continuity_before_the_marketplace(self):
        seen = []
        manifest_agents = {"plugin:claude": {"pre": {"market": None}}, "continuity:claude": {"pre": {"market": None}}}
        ordered = sorted(manifest_agents.items(), key=lambda item: not item[0].startswith("continuity:"))
        seen = [cid for cid, _ in ordered]
        self.assertEqual(seen, ["continuity:claude", "plugin:claude"])
        fake = {"market": "m", "plugin": "1", "enabled": True, "files": "f"}
        with mock.patch.object(setup, "cli_snapshot", return_value=fake):
            cmds = setup.converge("continuity:claude", {"market": None, "plugin": None}, self.env,
                                  {"claude": "claude"}, None, "registration")
        self.assertEqual(cmds, [["claude", "plugin", "uninstall", setup.CONTINUITY_ID, "--scope", "user"]])


def manifest_of(folder: Path) -> dict:
    for rel in (".claude-plugin/plugin.json", "plugin.json", ".codex-plugin/plugin.json", ".antigravity-plugin/plugin.json"):
        if (folder / rel).is_file():
            return json.loads((folder / rel).read_text(encoding="utf-8"))
    raise AssertionError(f"no plugin manifest in {folder}")


class FakeAgents:
    """Stateful Claude, Codex (one state per CODEX_HOME) and Antigravity CLIs. Like the real ones they copy plugins
    into their own caches and keep their configuration files current, so the split-brain scan sees what they leave.
    As verified with the real Codex CLI: `plugin remove` deletes the plugin's cache, `plugin list` hides a registered
    plugin whose cache is gone, and `plugin remove` still succeeds then."""

    def __init__(self, env):
        self.env, self.calls = env, []
        self.claude = {"markets": {}, "plugins": {}}
        self.codex = {}
        self.agy = {}
        self.orca_tool = None  # "orca" to have an Orca CLI (status and guide only)

    def home(self, env):
        home = env.vars["CODEX_HOME"]
        return home, self.codex.setdefault(home, {"markets": {}, "plugins": {}, "extra": ""})

    def features(self, home):
        return {"hooks": True, "plugins": True, **self.codex.get(home, {}).get("features", {})}

    def run(self, cmd, env, **kwargs):
        tool, args = cmd[0], [a for a in cmd[1:] if a != "--json"]
        if args == ["--version"] or tool == "git":
            return (0, "fake 1.0.0\n", "")
        self.calls.append((tool, env.vars.get("CODEX_HOME"), " ".join(args)))
        handler = {"claude": self.run_claude, "codex": self.run_codex, "agy": self.run_agy, "orca": self.run_orca}.get(tool)
        return handler(args, env) if handler else (1, "", "unsupported")

    def run_orca(self, args, env):
        if args in (["status"], ["skills", "get", "orchestration"]):
            return (0, "runtimeReachable: true\n", "")
        return (1, "", "unsupported")  # `bot list` describes the real machine: never called under --root

    def copy(self, source: Path, target: Path):
        if target.exists():
            shutil.rmtree(target)
        shutil.copytree(source, target)

    @staticmethod
    def remove(target: Path, root: Path):
        """Delete an installed copy and the folders it leaves empty, as the real CLIs tidy their caches."""
        if not target.exists():
            return
        shutil.rmtree(target)
        for parent in target.parents:
            if parent == root or any(parent.iterdir()):
                break
            parent.rmdir()

    def run_claude(self, args, env):
        st, cache = self.claude, env.claude / "plugins" / "cache"
        if args[:3] == ["plugin", "marketplace", "list"]:
            return (0, json.dumps([{"name": n, "path": p} for n, p in st["markets"].items()]), "")
        if args[:2] == ["plugin", "list"]:
            return (0, json.dumps([{"id": i, "scope": "user", **v} for i, v in st["plugins"].items()]), "")
        if args[:3] == ["plugin", "marketplace", "add"]:
            name = json.loads((Path(args[3]) / ".claude-plugin" / "marketplace.json").read_text(encoding="utf-8"))["name"]
            st["markets"][name] = args[3]
        elif args[:3] == ["plugin", "marketplace", "remove"]:
            st["markets"].pop(args[3])
        elif args[:3] == ["plugin", "marketplace", "update"]:
            pass
        elif args[:2] in (["plugin", "install"], ["plugin", "update"]):
            name, market = args[2].split("@")
            if market not in st["markets"]:
                return (1, "", "unknown marketplace")
            source = Path(st["markets"][market]) / name
            version = manifest_of(source)["version"]
            target = cache / market / name / version
            self.copy(source, target)
            st["plugins"][args[2]] = {"version": version, "enabled": True, "installPath": str(target)}
        elif args[:2] == ["plugin", "uninstall"]:
            self.remove(Path(st["plugins"].pop(args[2])["installPath"]), cache)
        else:
            return (1, "", "unsupported")
        env.claude.mkdir(parents=True, exist_ok=True)
        (env.claude / "settings.json").write_text(json.dumps({
            "theme": "dark", "enabledPlugins": {i: True for i in st["plugins"]},
            "extraKnownMarketplaces": {n: {"source": {"source": "directory", "path": p}} for n, p in st["markets"].items()}}),
            encoding="utf-8")
        cache.mkdir(parents=True, exist_ok=True)
        (cache.parent / "installed_plugins.json").write_text(json.dumps({"version": 2, "plugins": {
            i: [{"scope": "user", **v}] for i, v in st["plugins"].items()}}), encoding="utf-8")
        return (0, "{}", "")

    def run_codex(self, args, env):
        home, st = self.home(env)
        if not Path(home).is_dir():  # as the real CLI: a CODEX_HOME that does not exist is refused, never created
            return (1, "", f"Error: CODEX_HOME points to {home}, which does not exist")
        if args[:3] == ["plugin", "marketplace", "list"]:
            return (0, json.dumps({"marketplaces": [{"name": n, "root": "\\\\?\\" + p}
                                                    for n, p in st["markets"].items()]}), "")
        cache = Path(home) / "plugins" / "cache"
        if args[:2] == ["features", "list"]:  # the format of Codex 0.170.0: name, stage, effective state
            return (0, "".join(f"{name:40} stable             {str(on).lower()}\n"
                               for name, on in sorted(self.features(home).items())), "")
        if args[:2] == ["plugin", "list"]:
            return (0, json.dumps({"installed": [{"pluginId": i, "installed": True, "enabled": True, "version": v}
                                                 for i, v in st["plugins"].items()
                                                 if (cache / i.split("@")[1] / i.split("@")[0] / v).is_dir()]}), "")
        if args[:3] == ["plugin", "marketplace", "add"]:
            where = args[3].replace("\\\\?\\", "")  # Codex on Windows also takes the extended-length spelling it reports
            catalog = Path(where) / ".agents" / "plugins" / "marketplace.json"
            st["markets"][json.loads(catalog.read_text(encoding="utf-8"))["name"]] = where
        elif args[:3] == ["plugin", "marketplace", "remove"]:
            st["markets"].pop(args[3])
        elif args[:2] == ["plugin", "add"]:
            name, market = args[2].split("@")
            if market not in st["markets"]:
                return (1, "", "unknown marketplace")
            source = Path(st["markets"][market]) / name
            version = manifest_of(source)["version"]
            self.copy(source, cache / market / name / version)
            st["plugins"][args[2]] = version
        elif args[:2] == ["plugin", "remove"]:
            name, market = args[2].split("@")
            self.remove(cache / market / name / st["plugins"].pop(args[2]), cache)
        else:
            return (1, "", "unsupported")
        self.write_codex_config(home)
        return (0, "{}", "")

    def write_codex_config(self, home):
        st = self.codex[home]
        text = st["extra"]
        text += "".join(f'\n[hooks.state."{k}"]\ntrusted_hash = "{v}"\n' for k, v in st.get("trust", {}).items())
        text += "".join(f'\n[plugins."{i}"]\nenabled = true\n' for i in st["plugins"])
        text += "".join(f"\n[marketplaces.{n}]\nsource_type = \"local\"\nsource = '\\\\?\\{p}'\n"
                        for n, p in st["markets"].items())
        Path(home).mkdir(parents=True, exist_ok=True)
        (Path(home) / "config.toml").write_text(text, encoding="utf-8")

    def run_agy(self, args, env):
        plugins = env.gemini / "plugins"
        if args[:2] == ["plugin", "list"]:
            return (0, json.dumps([{"name": n, "enabled": True, **v} for n, v in self.agy.items()]), "")
        if args[:2] == ["plugin", "install"]:
            meta = manifest_of(Path(args[2]))
            self.copy(Path(args[2]), plugins / meta["name"])
            self.agy[meta["name"]] = {"version": meta["version"], "path": str(plugins / meta["name"])}
        elif args[:2] == ["plugin", "uninstall"]:
            shutil.rmtree(self.agy.pop(args[2])["path"])
        else:
            return (1, "", "unsupported")
        (env.gemini / "import_manifest.json").write_text(json.dumps({"plugins": [{"name": n} for n in self.agy]}),
                                                          encoding="utf-8")
        return (0, "{}", "")

    def patches(self, extra=()):
        tools = {"claude": "claude", "codex": "codex", "agy": "agy", "orca": self.orca_tool}
        return [mock.patch.object(setup, "find_tool", side_effect=lambda name: tools.get(name)),
                mock.patch.object(setup, "run", side_effect=self.run), *extra]


def write_files(root: Path, files: dict):
    for rel, content in files.items():
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        if isinstance(content, bytes):
            path.write_bytes(content)
        else:
            path.write_text(content if isinstance(content, str) else json.dumps(content), encoding="utf-8")


def directory_alias(target: Path, alias: Path):
    if os.name == "nt":
        import _winapi

        _winapi.CreateJunction(str(target), str(alias))
    else:
        alias.symlink_to(target, target_is_directory=True)


class LegacyMigrationTest(TempEnvCase):
    """0.9.300: retire an AIWS 0.9.203 install, migrate its Agent Memory once, and roll everything back."""

    LEGACY_VERSION = "0.9.203"

    def go(self, fake, func, *args, extra=()):
        with contextlib.ExitStack() as stack:
            for patch in fake.patches(extra):
                stack.enter_context(patch)
            return func(*args)

    def test_each_memory_store_is_resolved_from_its_own_variables(self):
        """Review R2: AIEWS_MEMORY_DB is the origin, AIWS_MEMORY_DB the destination; neither hides the other."""
        base = Path(self.temp.name)
        for extra, legacy_db, memory_db in (
                ({}, base / "o" / "memory" / "memory.db", base / "n" / "memory" / "memory.db"),
                ({"AIEWS_MEMORY_DB": str(base / "x" / "old.db")}, base / "x" / "old.db", base / "n" / "memory" / "memory.db"),
                ({"AIWS_MEMORY_DB": str(base / "y" / "new.db")}, base / "o" / "memory" / "memory.db", base / "y" / "new.db"),
                ({"AIWS_MEMORY_DB": str(base / "z.db"), "AIEWS_MEMORY_DB": str(base / "z.db")}, None, base / "z.db")):
            with self.subTest(extra=extra), mock.patch.dict(os.environ, {"AIWS_HOME": str(base / "n"),
                                                                        "AIEWS_HOME": str(base / "o"), **extra}):
                for name in ("AIWS_MEMORY_DB", "AIEWS_MEMORY_DB"):
                    if name not in extra:
                        os.environ.pop(name, None)
                found = setup.Env(None, prepare=False)
                self.assertEqual((found.legacy_db, found.memory_db), (legacy_db, memory_db))
                # the origin is as read-only as the AIEWS home, even when AIWS_MEMORY_DB names that very file
                with self.assertRaises(setup.SetupError):
                    setup.guard_write(found, found.legacy_store)

    def test_the_folder_of_an_explicit_aiews_store_is_read_only_for_setup_but_a_sibling_is_not(self):
        base = Path(self.temp.name)
        for aiws_home, ok in ((base / "storage" / "memory" / "new-home", False), (base / "storage" / "new", True)):
            with self.subTest(home=str(aiws_home.relative_to(base))), mock.patch.dict(os.environ, {
                    "AIWS_HOME": str(aiws_home), "AIEWS_HOME": str(base / "o"),
                    "AIEWS_MEMORY_DB": str(base / "storage" / "memory" / "old.db")}):
                os.environ.pop("AIWS_MEMORY_DB", None)
                found = setup.Env(None, prepare=False)
                if ok:
                    setup.require_outside_legacy(found)
                    setup.guard_write(found, aiws_home / "reports" / "r.md")
                else:
                    with self.assertRaises(setup.SetupError):
                        setup.require_outside_legacy(found)
                    with self.assertRaises(setup.SetupError):
                        setup.guard_write(found, aiws_home / "reports" / "r.md")

    def test_an_explicit_aiews_store_may_not_share_a_folder_with_anything_setup_writes(self):
        base = Path(self.temp.name)
        env_vars = {"AIWS_HOME": str(base / "n"), "AIEWS_HOME": str(base / "o"), "HOME": str(base / "h"),
                    "USERPROFILE": str(base / "h"), "CODEX_HOME": str(base / "h" / ".codex"),
                    "CLAUDE_CONFIG_DIR": str(base / "h" / ".claude")}
        for origin, ok in ((base / "h" / ".codex" / "old.db", False), (base / "n" / "channels" / "old.db", False),
                           (base / "n" / "old.db", False), (base / "h" / "old.db", False),
                           (base / "h" / "stores" / "old.db", True), (base / "elsewhere" / "old.db", True)):
            with self.subTest(origin=str(origin.relative_to(base))), mock.patch.dict(
                    os.environ, {**env_vars, "AIEWS_MEMORY_DB": str(origin)}):
                os.environ.pop("AIWS_MEMORY_DB", None)
                found = setup.Env(None, prepare=False)
                if ok:
                    setup.require_outside_legacy(found)
                else:
                    with self.assertRaises(setup.SetupError):
                        setup.require_outside_legacy(found)

    def test_an_agent_home_inside_the_aiews_home_is_refused_before_any_write(self):
        base = Path(self.temp.name)
        with mock.patch.dict(os.environ, {"AIWS_HOME": str(base / "n"), "AIEWS_HOME": str(base / "o"),
                                          "HOME": str(base / "h"), "USERPROFILE": str(base / "h"),
                                          "CODEX_HOME": str(base / "o" / "codex")}):
            os.environ.pop("AIEWS_MEMORY_DB", None), os.environ.pop("AIWS_MEMORY_DB", None)
            with self.assertRaises(setup.SetupError):
                setup.require_outside_legacy(setup.Env(None, prepare=False))

    def test_a_redirected_agent_home_inside_the_aiews_home_is_never_created(self):
        base = Path(self.temp.name) / "r"
        codex = base / "home" / ".aiews" / "codex"
        with mock.patch.dict(os.environ, {"CODEX_HOME": str(codex)}):
            setup.Env(base)
        self.assertFalse(codex.exists())

    def test_the_memory_module_sees_the_paths_of_the_run_not_those_of_the_host(self):
        base = Path(self.temp.name)
        with mock.patch.dict(os.environ, {"AIEWS_MEMORY_DB": str(base / "host" / "old.db"), "AIWS_HOME": str(base / "h")}):
            env = setup.Env(base / "root", prepare=False)
            with setup.memory_environ(env):
                self.assertNotIn("AIEWS_MEMORY_DB", os.environ)
                self.assertEqual(os.environ["AIWS_HOME"], env.vars["AIWS_HOME"])
            self.assertEqual(os.environ["AIEWS_MEMORY_DB"], str(base / "host" / "old.db"))
            self.assertEqual(os.environ["AIWS_HOME"], str(base / "h"))

    def legacy_home(self):
        """An AIEWS-shaped ~/.aiews: channels, memory store with a snapshot, and its state.json."""
        legacy, v = self.env.legacy, self.LEGACY_VERSION
        hooks = {"hooks": {"SessionStart": [{"hooks": [{"command": "python -B hooks/aiews_memory.py hook session-start"}]}]}}
        write_files(legacy / "channels" / "claude", {
            ".claude-plugin/marketplace.json": {"name": setup.LEGACY_MARKETPLACE},
            "aiews/.claude-plugin/plugin.json": {"name": setup.LEGACY_PLUGIN, "version": v},
            "aiews/skills/aiews-orchestration/SKILL.md": "---\nname: aiews-orchestration\n---\n0.9.203\n",
            "aiews-continuity/.claude-plugin/plugin.json": {"name": setup.LEGACY_CONTINUITY, "version": v},
            "aiews-continuity/hooks/hooks.json": hooks})
        write_files(legacy / "channels" / "openai", {
            ".agents/plugins/marketplace.json": {"name": setup.LEGACY_MARKETPLACE},
            "aiews/plugin.json": {"name": setup.LEGACY_PLUGIN, "version": v},
            "aiews/skills/aiews-orchestration/SKILL.md": "---\nname: aiews-orchestration\n---\n0.9.203\n",
            "aiews-continuity/.codex-plugin/plugin.json": {"name": setup.LEGACY_CONTINUITY, "version": v},
            "aiews-continuity/.antigravity-plugin/plugin.json": {"name": setup.LEGACY_CONTINUITY, "version": v},
            "aiews-continuity/hooks/codex-hooks.json": hooks})
        memory = setup.load_memory_module()
        conn = memory.connect(legacy / "memory" / "memory.db")
        try:
            for i in range(3):
                memory.save(conn, f"Legacy {i}", f"Learning {i} saved under 0.9.203.", "", "git:github.com/a/b", "codex", "")
        finally:
            conn.close()
        write_files(legacy / "memory" / "backups", {"auto-20261120T000000000000Z.db": "snapshot bytes"})
        (legacy / "state.json").write_text(json.dumps({"version": v, "files": {}}), encoding="utf-8")

    def install_legacy(self, fake, orca_home):
        claude, codex = str(self.env.legacy / "channels" / "claude"), str(self.env.legacy / "channels" / "openai")
        fake.run(["claude", "plugin", "marketplace", "add", claude, "--scope", "user"], self.env)
        for name in setup.LEGACY_IDS:
            fake.run(["claude", "plugin", "install", name, "--scope", "user"], self.env)
        for env in (self.env, self.orca_env(orca_home)):
            fake.run(["codex", "plugin", "marketplace", "add", codex], env)
            for name in setup.LEGACY_IDS:
                fake.run(["codex", "plugin", "add", name], env)
        for name in (setup.LEGACY_PLUGIN, setup.LEGACY_CONTINUITY):
            fake.run(["agy", "plugin", "install", str(Path(codex) / name)], self.env)
        fake.calls.clear()

    def orca_env(self, home):
        env = setup.Env(Path(self.temp.name))
        env.codex, env.vars["CODEX_HOME"] = home, str(home)
        return env

    def states(self, report):
        return {c["id"]: c["state"] for c in report["components"]}

    def snapshot_agents(self, fake, orca_home):
        cache = lambda base: setup.tree(base) if base.is_dir() else None
        # Codex trust entries the Human added stay after a rollback (inert); everything else must return.
        codex = {home: {k: v for k, v in st.items() if k not in ("extra", "trust")} for home, st in fake.codex.items()}
        return {"claude": json.loads(json.dumps(fake.claude)), "codex": json.loads(json.dumps(codex)),
                "agy": json.loads(json.dumps(fake.agy)), "claude-cache": cache(self.env.claude / "plugins" / "cache"),
                "codex-cache": cache(self.env.codex / "plugins" / "cache"), "orca-cache": cache(orca_home / "plugins" / "cache"),
                "gemini": cache(self.env.gemini / "plugins")}

    def link_dir(self, link: Path, target: Path):
        target.mkdir(parents=True, exist_ok=True)
        try:
            link.symlink_to(target, target_is_directory=True)
        except OSError:
            if os.name != "nt" or subprocess.run(["cmd", "/c", "mklink", "/J", str(link), str(target)],
                                                 capture_output=True).returncode != 0:
                self.skipTest("cannot create directory links here")

    def test_retire_migrate_verify_idempotent_and_roll_back_everything(self):
        self.story(shared_cache=False)

    def test_same_story_when_orca_shares_the_codex_plugin_cache(self):
        """This workstation: Orca's managed Codex home junctions plugins/ to ~/.codex, so retiring AIEWS in one home
        deletes the cache the other home still registers; both homes must still converge and roll back."""
        self.story(shared_cache=True)

    def story(self, shared_cache):
        self.legacy_home()
        orca_home = self.env.orca_accounts / "acct-1" / "home"
        orca_home.mkdir(parents=True)
        (orca_home / "config.toml").write_text("", encoding="utf-8")  # a managed account home has its own config
        if shared_cache:
            self.link_dir(orca_home / "plugins", self.env.codex / "plugins")
            self.assertTrue(setup.codex_cache_shared(self.env) and setup.codex_cache_shared(self.orca_env(orca_home)))
        fake = FakeAgents(self.env)
        fake.codex[str(orca_home)] = {"markets": {}, "plugins": {}, "extra": (
            '[hooks.state."aiews-continuity@aiews-local:hooks/codex-hooks.json:session_start:0:0"]\n'
            'trusted_hash = "sha256:' + "0" * 64 + '"\n')}
        self.install_legacy(fake, orca_home)
        legacy_before = setup.tree(self.env.legacy)
        legacy_db = (self.env.legacy / "memory" / "memory.db").read_bytes()
        agents_before = self.snapshot_agents(fake, orca_home)
        everyone = ["codex", "claude", "antigravity"]
        real_migrate = setup.migrate_memory
        order = mock.patch.object(setup, "migrate_memory",
                                  side_effect=lambda env: fake.calls.append(("memory",)) or real_migrate(env))

        planned = self.go(fake, setup.detect, self.env, everyone)
        planned["_pkgs"].close()
        states = self.states(planned)
        self.assertEqual(states["memory"], setup.MISSING)
        self.assertEqual({states[f"legacy:{a}"] for a in everyone}, {setup.UPDATE})
        self.assertEqual((states["split-brain"], states["trust:codex"]), (setup.FAIL, setup.MANUAL))

        orca = self.orca_env(orca_home)

        def apply(env, agents, extra=()):
            report = self.go(fake, setup.detect, env, agents)
            try:
                return self.go(fake, setup.apply, env, report, False, extra=extra)
            finally:
                report["_pkgs"].close()

        def detect(env=self.env, agents=everyone):
            report = self.go(fake, setup.detect, env, agents)
            report["_pkgs"].close()
            return report

        def trust(home, hashes):  # the Human approves the hooks with /hooks: Codex records what it trusted
            fake.codex[str(home)].setdefault("trust", {}).update(hashes)
            fake.write_codex_config(str(home))
            text = (home / "config.toml").read_text(encoding="utf-8")
            headers = [line for line in text.splitlines() if line.startswith("[")]
            self.assertEqual(len(headers), len(set(headers)))  # a config Codex would load

        # 1. Apply in both Codex homes. Codex would not run the renamed hooks before /hooks, so AIEWS stays in Codex.
        done = apply(self.env, everyone, extra=[order])
        self.assertEqual(done["blocked"], ["legacy:codex"])
        self.assertEqual(done["memory"]["result"], "migrated")
        self.assertEqual(done["memory"]["before"]["sha256"], done["memory"]["after"]["copy_sha256"])
        self.assertEqual((done["memory"]["before"]["memories"], done["memory"]["after"]["memories"]), (3, 3))
        # Memory first; every AIWS plugin is installed before any AIEWS plugin leaves.
        calls = [" ".join(str(x) for x in c) for c in fake.calls if " list" not in " ".join(str(x) for x in c)]
        first_new = min(i for i, c in enumerate(calls) if "@aiws-local" in c or str(self.env.aiws) in c)
        first_retire = min(i for i, c in enumerate(calls) if any(w in c for w in ("uninstall", "remove")))
        self.assertEqual(calls[0], "memory")
        self.assertLess(first_new, first_retire)
        self.assertEqual([c for c in done["applied"] if c.startswith("legacy:")],
                         ["legacy:claude", "legacy:antigravity"])
        after = detect()
        states = self.states(after)
        self.assertEqual({k: v for k, v in states.items() if v != setup.PASS},
                         {"legacy:codex": setup.UPDATE, "trust:codex": setup.MANUAL, "split-brain": setup.FAIL,
                          "orca": setup.UNAVAILABLE, "orca-head-of-engineering": setup.UNAVAILABLE})
        waiting = next(c for c in after["components"] if c["id"] == "legacy:codex")["evidence"]
        self.assertIn("trusted in every Codex home", waiting)
        self.assertIsNone(apply(self.env, everyone)["backup"])  # idempotent
        # Orca's managed Codex home: the same mechanism as AIEWS, CODEX_HOME=<home> apply --agents codex.
        report = detect(orca, ["codex"])
        self.assertEqual(self.states(report)["memory"], setup.PASS)  # one store per workstation, already copied
        done_orca = apply(orca, ["codex"])
        self.assertEqual(done_orca["applied"], ["core:codex", "plugin:codex", "continuity:codex"])
        self.assertEqual(done_orca["blocked"], ["legacy:codex"])

        # 2. The Human trusts the hooks in each home. A /hooks approval of other content does not count.
        for home in (self.env.codex, orca_home):
            trust(home, setup.codex_trust_hashes(windows=os.name != "nt"))  # real format, other command
        self.assertEqual(self.states(detect())["trust:codex"], setup.MANUAL)
        self.assertIsNone(apply(self.env, ["codex"])["backup"])  # still not retired
        for home in (self.env.codex, orca_home):
            trust(home, setup.codex_trust_hashes())
        fake.codex[str(orca_home)]["features"] = {"hooks": False}  # trusted, but hooks switched off in one home
        self.assertEqual(self.states(detect())["trust:codex"], setup.MANUAL)
        if shared_cache:  # ~/.codex shares its cache with that home, so 0.9.203 stays there too
            self.assertIsNone(apply(self.env, ["codex"])["backup"])
        del fake.codex[str(orca_home)]["features"]
        self.assertEqual(self.states(detect())["trust:codex"], setup.PASS)

        # 3. `apply --agents codex` per home retires AIEWS in Codex.
        done_codex = apply(self.env, ["codex"])
        self.assertEqual(done_codex["applied"], ["legacy:codex"])
        done_orca_codex = apply(orca, ["codex"])
        self.assertEqual(done_orca_codex["applied"], ["legacy:codex"])
        final = detect()
        states = self.states(final)
        self.assertEqual({k: v for k, v in states.items() if v != setup.PASS},
                         {"orca": setup.UNAVAILABLE, "orca-head-of-engineering": setup.UNAVAILABLE})
        self.assertIn("inert", next(c for c in final["components"] if c["id"] == "split-brain")["evidence"])
        self.assertEqual(setup.tree(self.env.legacy), legacy_before)
        new_store = self.env.memory_db.read_bytes()

        # 4. Rollback: all or nothing, newest first, each with its own CODEX_HOME; the AIEWS home never changes.
        applies = [(self.env, done), (orca, done_orca), (self.env, done_codex), (orca, done_orca_codex)]
        with self.assertRaisesRegex(setup.SetupError, "newest apply first"):
            self.go(fake, setup.rollback, self.env, done["backup"])  # out of order: refused, nothing changed
        with self.assertRaisesRegex(setup.SetupError, "CODEX_HOME"):
            self.go(fake, setup.rollback, self.env, done_orca_codex["backup"])  # wrong Codex home: refused
        steps = []
        for env, applied in reversed(applies):
            results = self.go(fake, setup.rollback, env, applied["backup"])
            self.assertEqual([r for r in results if r["result"] in ("FAILED", "SKIPPED")], [])
            steps.append((results, self.states(detect())))
        (r4, s4), (r3, s3), (r2, s2), (r1, s1) = steps
        self.assertEqual(s4["legacy:codex"], setup.PASS)  # only Orca's home has AIEWS back; ~/.codex not yet
        self.assertTrue(any(r["result"] == "NEXT" and r["path"] == done_codex["backup"] for r in r4))
        self.assertEqual(s3["legacy:codex"], setup.UPDATE)  # ~/.codex has AIEWS back too
        self.assertTrue(any(r["result"] == "NEXT" and r["path"] == done_orca["backup"] for r in r3))
        next_step = next(r for r in r2 if r["result"] == "NEXT")
        self.assertEqual(next_step["path"], done["backup"])
        if shared_cache:  # Orca's rollback removed the shared AIWS cache that ~/.codex still registers
            self.assertIn("without its files", next_step["reason"])
            self.assertNotEqual(s2["plugin:codex"], setup.PASS)
        else:
            self.assertEqual(s2["plugin:codex"], setup.PASS)
        self.assertFalse(any(r["result"] == "NEXT" for r in r1))
        self.assertTrue(any(r["result"] == "REFERENCE" and r["path"] == str(self.env.memory_db) for r in r1))
        self.assertEqual(s1["split-brain"], setup.FAIL)  # AIEWS is back in charge
        self.assertEqual(s1["memory"], setup.PASS)
        self.assertEqual(self.snapshot_agents(fake, orca_home), agents_before)
        self.assertEqual(setup.tree(self.env.legacy), legacy_before)
        self.assertEqual((self.env.legacy / "memory" / "memory.db").read_bytes(), legacy_db)
        self.assertEqual(self.env.memory_db.read_bytes(), new_store)  # data is kept, never rolled back

    def test_retirement_waits_for_its_replacement_and_for_memory(self):
        legacy = {"id": "legacy:claude", "state": setup.UPDATE, "actions": ["retire_legacy"], "evidence": "",
                  "consent": None, "records": ["legacy-continuity:claude", "legacy-plugin:claude"],
                  "after": ["plugin:claude", "continuity:claude", "memory"]}
        base = lambda cid, state: {"id": cid, "state": state, "actions": [], "evidence": "", "consent": None}
        for blocker in ("continuity:claude", "memory"):
            with self.subTest(blocker=blocker):
                comps = [base(c, setup.PASS) for c in legacy["after"]]
                comps[legacy["after"].index(blocker)]["state"] = setup.CONFLICT if blocker != "memory" else setup.UNKNOWN
                report = {"facts": {"source_head": "test"}, "_pkgs": self.pkgs, "components": comps + [dict(legacy)]}
                result = setup.apply(self.env, report, allow_repoint=False)
                self.assertEqual((result["backup"], result["blocked"]), (None, ["legacy:claude"]))
        # A requirement that is itself blocked (consent) blocks the retirement too.
        main = {"id": "plugin:claude", "state": setup.REPOINT, "actions": ["claude_remove"], "evidence": "", "consent": "x"}
        report = {"facts": {"source_head": "test"}, "_pkgs": self.pkgs,
                  "components": [main, base("continuity:claude", setup.PASS), base("memory", setup.PASS), dict(legacy)]}
        self.assertEqual(setup.apply(self.env, report, allow_repoint=False)["blocked"], ["plugin:claude", "legacy:claude"])

    def test_corrupt_legacy_memory_is_unknown_and_never_copied(self):
        db = self.env.legacy / "memory" / "memory.db"
        db.parent.mkdir(parents=True)
        db.write_bytes(b"garbage" * 50)
        comp = setup.detect_memory(self.env)
        self.assertEqual(comp["state"], setup.UNKNOWN)
        self.assertIn("AIEWS hooks are kept", comp["evidence"])
        with self.assertRaises(setup.SetupError):
            setup.migrate_memory(self.env)
        self.assertFalse(self.env.memory_db.exists())
        self.assertEqual(db.read_bytes(), b"garbage" * 50)

    def test_split_brain_scan_and_inert_trust(self):
        orca = self.env.orca_accounts / "acct" / "home"
        write_files(orca, {"config.toml": '[plugins."aiews-continuity@aiews-local"]\nenabled = false\n'
                                          '[hooks.state."aiews-continuity@aiews-local:hooks/codex-hooks.json:stop:0:0"]\n'
                                          'trusted_hash = "sha256:1"\n'})
        write_files(self.env.claude, {"settings.json": {"enabledPlugins": {"aiews@aiews-local": False}}})
        clean = setup.detect_split_brain(self.env, ["claude", "codex", "antigravity"])
        self.assertEqual(clean["state"], setup.PASS)  # disabled entries and trust records run nothing
        self.assertIn("1 inert", clean["evidence"])
        self.assertIn("2 Codex homes", clean["evidence"])
        write_files(self.env.codex, {"hooks.json": {"Stop": [{"command": "python C:\\Users\\x\\.aiews\\memory\\x.py"}]}})
        write_files(self.env.claude, {"settings.json": {"hooks": {"Stop": [{"command": "aiews-continuity"}]}}})
        dirty = setup.detect_split_brain(self.env, ["claude", "codex", "antigravity"])
        self.assertEqual(dirty["state"], setup.FAIL)
        for where in ("hooks.json", "settings.json"):
            self.assertIn(where, dirty["evidence"])

    def test_codex_trust_hash_matches_what_codex_recorded(self):
        """Known answer: the AIWS 0.9.203 hooks (commit eb427a5) and the trusted_hash Codex wrote for them after
        /hooks on the reference workstation (Windows, so the commandWindows variant)."""
        shown = subprocess.run(["git", "-C", str(setup.REPO), "show",
                                "eb427a5:deployment/continuity/aiws-continuity/hooks/codex-hooks.json"], capture_output=True)
        if shown.returncode != 0:
            self.skipTest("Git history unavailable (shallow checkout)")
        source = Path(self.temp.name) / "aiws-continuity"
        write_files(source, {".codex-plugin/plugin.json": {"hooks": "./hooks/codex-hooks.json"}})
        (source / "hooks").mkdir()
        (source / "hooks" / "codex-hooks.json").write_bytes(shown.stdout)
        hashes = setup.codex_trust_hashes(source, "aiws-continuity@aiws-local", windows=True)
        prefix = "aiws-continuity@aiws-local:hooks/codex-hooks.json:"
        self.assertEqual(hashes[prefix + "session_start:0:0"],
                         "sha256:35734cec14210731265bb9039c1edd81ed0b9493e95e1a78fde366ffec820129")
        self.assertEqual(hashes[prefix + "stop:0:1"],
                         "sha256:8f3b5652879f154ece0c6c72de44d7dcc04d08303db2213069b3d51219bea740")
        self.assertNotEqual(setup.codex_trust_hashes(source, "aiws-continuity@aiws-local", windows=False)
                            [prefix + "session_start:0:0"], hashes[prefix + "session_start:0:0"])

    def test_codex_plugin_content_hash_known_answer(self):
        source = Path(self.temp.name) / "bundle"
        write_files(source, {"discard.pyc/ignored": "excluded", ".venv/ignored": "excluded",
                             "a/__pycache__/ignored": "excluded", "pkg.egg-info/ignored": "excluded",
                             "a/z": "A\0"})
        (source / "a-").write_bytes(b"B")
        # Explicit serialization of the root, a, a/z and a- gives one digest per separator.
        expected = ("2ad193dc617a176967899ba00d8f24465526aa419436f572eefdf5cdf8c89110" if os.name == "nt"
                    else "a7b7532e0edeb35d11124501c6b1859b9f7a3358300f447a62fff08197e216c6")
        self.assertEqual(setup.codex_plugin_content_hash(source), f"sha256:{expected}")

    def test_codex_plugin_content_hash_orders_bytes_and_excludes_generated_entries(self):
        source = Path(self.temp.name) / "ordered-bundle"
        files = {"B": b"x", "a/Z": b"", "a/y": b"yy", "a/\u00e9": b"e", "a-": b"B", "ab.PYC": b"p",
                 "crlf.txt": b"l1\r\nl2\n", "\uff21": b"w", "\U0001f600": b"s", ".venv": b"skip",
                 "__pycache__/q": b"skip", "k.egg-info": b"skip", "x.pyc/inner": b"skip"}
        for rel, data in files.items():
            path = source / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
        # Independently serialized order: root, B, a, a/Z, a/y, a/é, a-, ab.PYC, crlf.txt, Ａ, 😀.
        expected = ("27f145ec6892d5049122438c3b5f3e497a2655d65e14bb6a390c3ea5bb90901d" if os.name == "nt"
                    else "1b9fd470dc6a26505af8c3f6bd4a2316347b420fdca98e424a21a0a00d468d0f")
        self.assertEqual(setup.codex_plugin_content_hash(source), f"sha256:{expected}")

    def test_codex_trust_is_manual_until_the_recorded_hashes_match(self):
        keys = setup.codex_trust_keys()
        self.assertEqual(len(keys), 3)  # one hook per event: SessionStart, Stop (0.9.302) and PreToolUse (guard, 0.9.400)
        self.assertTrue(any(":pre_tool_use:0:0" in k for k in keys))
        self.assertTrue(all(k.startswith(setup.CONTINUITY_ID + ":hooks/codex-hooks.json:") for k in keys))
        tools = {"codex": "codex"}
        registered = f'[plugins."{setup.CONTINUITY_ID}"]\nenabled = true\n'
        entries = lambda hashes, extra="": "".join(f'[hooks.state."{k}"]\ntrusted_hash = "{v}"\n{extra}'
                                                    for k, v in hashes.items())
        cache = self.env.codex / "plugins" / "cache" / setup.MARKETPLACE / setup.CONTINUITY / setup.canonical_version()
        for rel in setup.CONTINUITY_FILES:
            (cache / rel).parent.mkdir(parents=True, exist_ok=True)
            (cache / rel).write_bytes((setup.CONTINUITY_SOURCE / rel).read_bytes())
        on = (0, "hooks    stable    true\nplugins    stable    true\n", "")
        trusted = registered + entries(setup.codex_trust_hashes())
        cases = [("not trusted", registered, on, setup.MANUAL),
                 ("other content", registered + entries({k: "sha256:" + "a" * 64 for k in keys}), on, setup.MANUAL),
                 ("other platform", registered + entries(setup.codex_trust_hashes(windows=os.name != "nt")), on,
                  setup.MANUAL),
                 ("disabled", registered + entries(setup.codex_trust_hashes(), "enabled = false\n"), on, setup.MANUAL),
                 ("not registered", entries(setup.codex_trust_hashes()), on, setup.MANUAL),
                 ("hooks feature off", trusted, (0, "hooks    stable    false\nplugins    stable    true\n", ""),
                  setup.MANUAL),
                 ("plugins feature off", trusted, (0, "hooks    stable    true\nplugins    stable    false\n", ""),
                  setup.MANUAL),
                 ("features unreadable", trusted, (1, "", "unknown command"), setup.MANUAL),
                 ("trusted", trusted, on, setup.PASS)]
        for name, text, features, state in cases:
            with self.subTest(case=name), mock.patch.object(setup, "run", return_value=features):
                write_files(self.env.codex, {"config.toml": text})
                self.assertEqual(setup.detect_trust_codex(self.env, tools)["state"], state)
        (cache / "hooks" / "aiws_memory.py").write_bytes(b"# another version\n")
        with mock.patch.object(setup, "run", return_value=on):
            comp = setup.detect_trust_codex(self.env, tools)
        self.assertEqual(comp["state"], setup.MANUAL)  # trusted, but the cache this home reads lacks the AIWS files
        self.assertIn("missing or differ", comp["evidence"])
        report = {"facts": {"aiws_version": "t", "os": "t", "python": "t", "source": "t", "source_head": "t",
                            "aiws_home": "t", "isolated_root": None},
                  "components": [setup.component("trust:codex", setup.MANUAL, "run /hooks")], "_pkgs": mock.Mock()}
        with mock.patch.object(setup, "detect", return_value=report), contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(setup.main(["verify", "--root", self.temp.name]), 0)  # MANUAL is not a failure

    def test_codex_trust_checks_bundle_approval_and_legacy_baseline(self):
        home = self.env.codex
        config = home / "config.toml"
        cache = home / "plugins" / "cache" / setup.MARKETPLACE / setup.CONTINUITY / setup.canonical_version()
        write_files(cache, {"bundle-extra": "version 1"})
        for rel in setup.CONTINUITY_FILES:
            (cache / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(setup.CONTINUITY_SOURCE / rel, cache / rel)
        old_hash = setup.codex_plugin_content_hash(cache)
        (cache / "bundle-extra").write_bytes(b"version 2")
        current_hash = setup.codex_plugin_content_hash(cache)
        identity = b"".join(len(part).to_bytes(8, "little") + part
                            for part in (os.fsencode(config), setup.CONTINUITY_ID.encode("utf-8")))
        baseline = home / ".hook-trust" / hashlib.sha256(identity).hexdigest()
        tools = {"codex": "codex"}
        features = {"hooks": True, "plugins": True}

        def verify(saved_hash, *, stale_declaration=False, disabled=False):
            content_line = f'trusted_content_hash = "{saved_hash}"\n' if saved_hash else ""
            body = f'[plugins."{setup.CONTINUITY_ID}"]\nenabled = true\n'
            for index, (key, value) in enumerate(setup.codex_trust_hashes().items()):
                if index == 0 and stale_declaration:
                    value = "sha256:" + "0" * 64
                body += f'[hooks.state."{key}"]\ntrusted_hash = "{value}"\n{content_line}'
                if index == 0 and disabled:
                    body += "enabled = false\n"
            config.write_bytes(body.encode("utf-8"))
            with mock.patch.object(setup, "codex_features", return_value=features):
                result = setup.detect_trust_codex(self.env, tools)
            self.assertEqual(config.read_bytes(), body.encode("utf-8"))
            return result["state"], result["evidence"]

        def assert_contents_changed(result):
            state, evidence = result
            self.assertEqual(state, setup.MANUAL)
            self.assertIn(f"3 of 3 {setup.CONTINUITY} hooks not trusted", evidence)
            self.assertIn("plugin contents changed since they were trusted", evidence)
            self.assertIn("/hooks", evidence)

        assert_contents_changed(verify(old_hash))
        assert_contents_changed(verify(old_hash, stale_declaration=True))
        self.assertEqual(verify(current_hash)[0], setup.PASS)
        state, evidence = verify(current_hash, disabled=True)
        self.assertEqual(state, setup.MANUAL)
        self.assertIn(f"1 of 3 {setup.CONTINUITY} hooks not trusted", evidence)
        self.assertEqual(verify(None)[0], setup.PASS)
        self.assertFalse(baseline.parent.exists())
        shared_trust = Path(self.temp.name) / "shared-hook-trust"
        shared_trust.mkdir()
        directory_alias(shared_trust, baseline.parent)
        for saved_hash in (current_hash, None):
            with self.subTest(linked_trust="modern" if saved_hash else "legacy"):
                state, evidence = verify(saved_hash)
                self.assertEqual(state, setup.PASS, evidence)
        self.assertEqual(list(shared_trust.iterdir()), [])
        if os.name == "nt":
            baseline.parent.rmdir()
        else:
            baseline.parent.unlink()
        baseline.parent.write_bytes(b"blocks baseline creation")
        for saved_hash in (None, current_hash):
            state, evidence = verify(saved_hash)
            self.assertEqual(state, setup.MANUAL)
            self.assertIn("trust baseline could not be read", evidence)
            self.assertIn(str(baseline.parent), evidence)
        self.assertEqual(baseline.parent.read_bytes(), b"blocks baseline creation")
        baseline.parent.unlink()
        write_files(baseline.parent, {baseline.name: old_hash})
        assert_contents_changed(verify(None))
        self.assertEqual(verify(current_hash)[0], setup.PASS)
        self.assertEqual(baseline.read_bytes(), old_hash.encode("utf-8"))
        baseline.write_bytes(current_hash.encode("utf-8"))
        self.assertEqual(verify(None)[0], setup.PASS)
        baseline.unlink()
        baseline.mkdir()
        for saved_hash in (None, current_hash):
            with self.subTest(saved_hash=saved_hash):
                state, evidence = verify(saved_hash)
                self.assertEqual(state, setup.MANUAL)
                self.assertIn("trust baseline could not be read", evidence)
                self.assertIn(str(baseline), evidence)
                self.assertTrue(baseline.is_dir())

        original_open = Path.open

        def open_except_bundle_extra(path, *args, **kwargs):
            if path == cache / "bundle-extra":
                raise PermissionError(f"access denied: {path}")
            return original_open(path, *args, **kwargs)

        with mock.patch.object(Path, "open", open_except_bundle_extra):
            state, evidence = verify(current_hash)
        self.assertEqual(state, setup.MANUAL)
        self.assertIn("plugin contents could not be read", evidence)
        self.assertIn(str(cache / "bundle-extra"), evidence)

    def test_codex_legacy_trust_checks_canonical_and_lexical_home(self):
        home = self.env.codex.resolve()
        cache = home / "plugins" / "cache" / setup.MARKETPLACE / setup.CONTINUITY / setup.canonical_version()
        for rel in setup.CONTINUITY_FILES:
            (cache / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(setup.CONTINUITY_SOURCE / rel, cache / rel)
        body = f'[plugins."{setup.CONTINUITY_ID}"]\nenabled = true\n'
        body += "".join(f'[hooks.state."{key}"]\ntrusted_hash = "{digest}"\n'
                        for key, digest in setup.codex_trust_hashes().items())
        write_files(home, {"config.toml": body})

        def baseline_path(spelling):
            config = os.fsencode(spelling / "config.toml")
            plugin = setup.CONTINUITY_ID.encode("utf-8")
            identity = len(config).to_bytes(8, "little") + config + len(plugin).to_bytes(8, "little") + plugin
            return home / ".hook-trust" / hashlib.sha256(identity).hexdigest()

        alias = Path(self.temp.name) / "codex-home-alias"
        directory_alias(home, alias)
        spellings = [alias]
        if os.name == "nt":
            spellings.append(Path(home.drive.swapcase() + str(home)[len(home.drive):]))
        canonical = baseline_path(home)
        canonical.parent.mkdir()
        current = setup.codex_plugin_content_hash(cache)
        stale = "sha256:" + "0" * 64
        with mock.patch.object(setup, "codex_features", return_value={"hooks": True, "plugins": True}):
            for spelling in spellings:
                lexical = baseline_path(spelling)
                self.assertNotEqual(lexical, canonical)
                canonical.write_text(stale, encoding="utf-8")
                with self.subTest(spelling=spelling, stale="canonical"):
                    ok, note = setup.codex_home_trust(spelling, self.env, "codex")
                    self.assertFalse(ok, note)
                    self.assertIn("3 of 3 aiws-continuity hooks not trusted", note)
                    self.assertFalse(lexical.exists())
                canonical.write_text(current, encoding="utf-8")
                lexical.write_text(stale, encoding="utf-8")
                with self.subTest(spelling=spelling, stale="lexical"):
                    ok, note = setup.codex_home_trust(spelling, self.env, "codex")
                    self.assertFalse(ok, note)
                    self.assertIn("plugin contents changed since they were trusted", note)
                lexical.write_text(current, encoding="utf-8")
                with self.subTest(spelling=spelling, stale="neither"):
                    ok, note = setup.codex_home_trust(spelling, self.env, "codex")
                    self.assertTrue(ok, note)

    def test_codex_trust_rejects_directory_alias_inside_bundle_and_as_root(self):
        home = self.env.codex
        cache = home / "plugins" / "cache" / setup.MARKETPLACE / setup.CONTINUITY / setup.canonical_version()
        for rel in setup.CONTINUITY_FILES:
            (cache / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(setup.CONTINUITY_SOURCE / rel, cache / rel)
        body = f'[plugins."{setup.CONTINUITY_ID}"]\nenabled = true\n'
        body += "".join(f'[hooks.state."{key}"]\ntrusted_hash = "{digest}"\n'
                        for key, digest in setup.codex_trust_hashes().items())
        write_files(home, {"config.toml": body})
        target = Path(self.temp.name) / "real-bundle"
        child = cache / "extra"
        with mock.patch.object(setup, "codex_features", return_value={"hooks": True, "plugins": True}):
            ok, note = setup.codex_home_trust(home, self.env, "codex")
            self.assertTrue(ok, note)
            target.mkdir()
            directory_alias(target, child)
            ok, note = setup.codex_home_trust(home, self.env, "codex")
            self.assertFalse(ok, note)
            self.assertIn(f"unsupported plugin entry type: {child}", note)
            if os.name == "nt":
                child.rmdir()
            else:
                child.unlink()
            target.rmdir()
            cache.rename(target)
            directory_alias(target, cache)
            ok, note = setup.codex_home_trust(home, self.env, "codex")
            self.assertFalse(ok, note)
            self.assertIn(f"unsupported plugin entry type: {cache}", note)

    def test_disabled_claude_plugin_is_not_an_active_legacy_hook(self):
        write_files(self.env.claude, {"settings.json": {"enabledPlugins": {"aiews-continuity@aiews-local": False}},
                                      "plugins/installed_plugins.json": {"plugins": {"aiews-continuity@aiews-local": []}}})
        comp = setup.detect_split_brain(self.env, ["claude"])
        self.assertEqual(comp["state"], setup.PASS)
        self.assertIn("disabled by the user", comp["evidence"])
        write_files(self.env.claude, {"settings.json": {"enabledPlugins": {}}})  # installed, never switched off
        self.assertEqual(setup.detect_split_brain(self.env, ["claude"])["state"], setup.FAIL)

    def test_codex_home_commands_fit_the_shell_and_always_set_codex_home(self):
        home = Path("C:/Users/O'Brien/.codex") if os.name == "nt" else Path("/home/o'brien/.codex")
        with mock.patch.object(setup.os, "name", "nt"), mock.patch.dict(os.environ, {}, clear=False):
            os.environ.pop("MSYSTEM", None)
            ps = setup.with_codex_home(home, "python -B x.py")
        self.assertTrue(ps.startswith("$prev = $env:CODEX_HOME; try { $env:CODEX_HOME = '"))
        self.assertIn("O''Brien" if os.name == "nt" else "o''brien", ps)
        self.assertTrue(ps.endswith("finally { $env:CODEX_HOME = $prev }"))  # restored, even on failure
        with mock.patch.dict(os.environ, {"MSYSTEM": "MINGW64"}):
            sh = setup.with_codex_home(home, "python -B x.py")
        self.assertTrue(sh.startswith("CODEX_HOME='") and sh.endswith("' python -B x.py"))
        self.assertIn("'\\''", sh)
        report = {"facts": {"aiws_version": "t", "os": "t", "python": "t", "source": "t", "source_head": "t",
                            "aiws_home": "t", "isolated_root": None, "codex_home": str(home)}, "components": []}
        self.assertIn(f"- Acting on CODEX_HOME: `{home}`", setup.markdown(report, {}))
        text = setup.markdown(report, {"apply": {"applied": [], "blocked": [], "backup": "b1", "memory": None}})
        self.assertIn("rollback --backup b1", text)
        self.assertIn("CODEX_HOME", text.split("Recovery:")[1])  # explicit, also for the system home

    def test_a_junction_from_the_new_home_into_the_legacy_one_is_refused_before_any_write(self):
        legacy_backups = self.env.legacy / "backups"
        legacy_backups.mkdir(parents=True)
        self.env.aiws.mkdir(parents=True, exist_ok=True)
        link = self.env.aiws / "backups"
        try:
            link.symlink_to(legacy_backups, target_is_directory=True)
        except OSError:
            if os.name != "nt" or subprocess.run(["cmd", "/c", "mklink", "/J", str(link), str(legacy_backups)],
                                                 capture_output=True).returncode:
                self.skipTest("cannot create directory links here")
        with self.assertRaises(setup.SetupError):
            setup.apply(self.env, self.report("codex"), allow_repoint=False)
        with self.assertRaisesRegex(setup.SetupError, "read-only"):
            setup.guard_write(self.env, link / "x" / "manifest.json")
        self.assertEqual(list(legacy_backups.iterdir()), [])
        self.assertFalse(self.env.core_path("codex").exists())
        os.rmdir(link) if os.name == "nt" and not link.is_symlink() else link.unlink()

    def test_reports_and_backups_never_land_in_the_legacy_home(self):
        legacy = setup.Env(Path(self.temp.name))
        legacy.aiws = legacy.legacy  # AIWS_HOME at the AIEWS home
        with self.assertRaisesRegex(setup.SetupError, "read-only"):
            setup.require_outside_legacy(legacy)
        report = {"facts": {"aiws_version": "t", "os": "t", "python": "t", "source": "t", "source_head": "t",
                            "aiws_home": "t", "isolated_root": None}, "components": [], "_pkgs": mock.Mock()}
        with mock.patch.dict(os.environ, {"AIWS_HOME": str(Path(self.temp.name) / "legacy-home"),
                                          "AIEWS_HOME": str(Path(self.temp.name) / "legacy-home")}), \
                mock.patch.object(setup, "detect", return_value=report), \
                contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(setup.main(["verify"]), 1)
        self.assertFalse((Path(self.temp.name) / "legacy-home").exists())
        store = setup.Env(Path(self.temp.name))
        store.memory_db = store.legacy / "memory" / "memory.db"
        with self.assertRaisesRegex(setup.SetupError, "Agent Memory store"):
            setup.require_outside_legacy(store)
        self.assertEqual(setup.detect_memory(store)["state"], setup.CONFLICT)

    def test_new_home_never_falls_back_to_the_legacy_one(self):
        with mock.patch.dict(os.environ, {"AIEWS_HOME": str(Path(self.temp.name) / "legacy")}):
            os.environ.pop("AIWS_HOME", None)
            env = setup.Env(None)
        self.assertEqual(env.legacy, Path(self.temp.name) / "legacy")
        self.assertFalse(setup.same_path(env.aiws, env.legacy))
        self.assertEqual(self.env.legacy, self.env.home / ".aiews")  # --root redirects the AIEWS home as well
        overlapping = setup.Env(Path(self.temp.name))
        overlapping.aiws = overlapping.legacy
        with self.assertRaisesRegex(setup.SetupError, "overlaps"):
            setup.apply(overlapping, self.report("codex"), allow_repoint=False)
        with self.assertRaisesRegex(setup.SetupError, "read-only"):
            setup.Backup(self.env).save(self.env.legacy / "state.json")

    # ------------------------------------------------------------ 0.9.301 `install`

    EVERYONE = ["codex", "claude", "antigravity"]

    def orca_account(self, shared_cache=False, env=None):
        home = (env or self.env).orca_accounts / "acct-1" / "home"
        home.mkdir(parents=True)
        (home / "config.toml").write_text("", encoding="utf-8")
        if shared_cache:
            self.link_dir(home / "plugins", self.env.codex / "plugins")
        return home

    def installing(self, fake, run=None, packages=None):
        """Agent CLIs faked; one package build shared by every detect of the run."""
        return [*fake.patches([mock.patch.object(setup, "Packages", **(packages or {"return_value": self.pkgs})),
                               mock.patch.object(self.pkgs, "close")]),
                *([mock.patch.object(setup, "run", side_effect=run)] if run else [])]

    def install(self, fake, env, choice=None, allow_repoint=False, extra=()):
        chunks = []
        with contextlib.ExitStack() as stack:
            for patch in [*self.installing(fake), *extra]:
                stack.enter_context(patch)
            result = setup.install(env, self.EVERYONE, choice, allow_repoint, chunks.append)
        return result, "\n".join(chunks)

    def cli(self, fake, *argv, run=None, packages=None, environ=None):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.ExitStack() as stack:
            for patch in self.installing(fake, run, packages):
                stack.enter_context(patch)
            stack.enter_context(mock.patch.dict(os.environ, environ or {}))
            stack.enter_context(contextlib.redirect_stdout(out))
            stack.enter_context(contextlib.redirect_stderr(err))
            code = setup.main(list(argv))
        return code, out.getvalue(), err.getvalue()

    def main(self, fake, *argv, run=None, packages=None, root=None):
        return self.cli(fake, "install", "--root", str(root or self.temp.name), *argv, run=run, packages=packages)

    def verify(self, fake, *args, home=None, run=None):
        return self.cli(fake, "verify", "--root", self.temp.name, "--json", *args, run=run,
                        environ={"CODEX_HOME": str(home or self.env.codex)})

    def assert_one_hook_installation(self, fake, *extra_homes):
        self.assertEqual(set(fake.claude["markets"]), {setup.MARKETPLACE})
        self.assertEqual(set(fake.claude["plugins"]), {setup.PLUGIN_ID, setup.CONTINUITY_ID})
        self.assertEqual(set(fake.agy), {setup.PLUGIN, setup.CONTINUITY})
        for home in (self.env.codex, *extra_homes):
            state = fake.codex[str(home)]
            self.assertEqual(set(state["markets"]), {setup.MARKETPLACE})
            self.assertEqual(set(state["plugins"]), {setup.PLUGIN_ID, setup.CONTINUITY_ID})
            sections = setup.toml_sections((home / "config.toml").read_text(encoding="utf-8"))
            self.assertEqual([section for section, _ in sections if section.startswith("plugins.")],
                             [f"plugins.{setup.PLUGIN_ID}", f"plugins.{setup.CONTINUITY_ID}"])

    def previous_install(self, fake):
        """Install actual packages and the SOUL block produced by the v0.9.500 setup engine (the AIEWS one): it writes
        to ~/.aiews, which the current engine only reads."""
        root = Path(self.temp.name)
        archive = root / "release.zip"
        subprocess.run(["git", "-C", str(setup.REPO), "archive", "--format=zip", f"--output={archive}",
                        PREVIOUS_RELEASE], check=True)
        previous = root / "previous"
        with zipfile.ZipFile(archive) as release:
            release.extractall(previous)
        spec = importlib.util.spec_from_file_location("previous_setup", previous / "deployment/setup/aiews_setup.py")  # the v0.9.500 file name
        old = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(old)
        old_env = old.Env(root)
        self.assertEqual(old_env.aiews, self.env.legacy)
        fake.orca_tool = "orca"
        _, codex = fake.home(self.env)
        codex["extra"] = 'model = "synthetic-model"\n'
        soul_root = self.env.home / ".orca" / "bots" / "atlas"
        original = b"\xef\xbb\xbfMy persona.\r\n\r\nMy notes stay as written."
        write_files(soul_root, {"bot.json": {"id": "p1", "name": "Atlas"}, "SOUL.md": original})
        done = self.go(fake, old.install, old_env, self.EVERYONE, "atlas", False,
                       extra=[mock.patch.object(old, "find_tool", side_effect=lambda name: setup.find_tool(name)),
                              mock.patch.object(old, "run", side_effect=fake.run)])
        self.assertEqual(done["exit"], 0)
        self.assertEqual(json.loads((self.env.legacy / "state.json").read_text(encoding="utf-8"))["version"], "0.9.500")
        soul = soul_root / "SOUL.md"
        self.assertIn(OLD_COMPANION_BEGIN.encode(), soul.read_bytes())
        # A note written after the old install is outside the managed segment.
        with soul.open("ab") as out:
            out.write(b"\r\nMy later note.\n")
        self.assertEqual(set(fake.claude["plugins"]), set(setup.LEGACY_IDS))
        return soul, original + b"\r\nMy later note.\n", done["applies"][0]["backup"]

    def test_install_applies_each_home_in_order_and_ends_with_what_is_left(self):
        self.assertFalse(self.env.aiws.exists() or self.env.legacy.exists())
        orca_home = self.orca_account()
        fake = FakeAgents(self.env)
        fake.orca_tool = "orca"
        bots = self.env.home / ".orca" / "bots"
        write_files(bots, {"atlas/bot.json": {"id": "p1", "name": "Atlas"}, "atlas/SOUL.md": "I am Atlas.\n",
                           "nova/bot.json": {"id": "o1", "name": "Nova"}, "nova/SOUL.md": "I am Nova.\n"})
        nova, atlas = ((bots / name / "SOUL.md").read_bytes() for name in ("nova", "atlas"))
        system = self.env.codex
        # An agent session inside Orca exports its own CODEX_HOME: install still starts with the system home.
        result, text = self.install(fake, self.orca_env(orca_home), "atlas")
        # Preflight: every home's plan is shown before any write.
        self.assertEqual([p["codex_home"] for p in result["plans"]], [str(system), str(orca_home)])
        self.assertLess(text.index(f"## Plan for the Codex home `{orca_home}` (codex)"), text.index("## Apply"))
        self.assertIn(f"run `{setup.setup_command(self.env)}`", text)  # the quick path, with --root
        self.assertEqual([(a["codex_home"], a["agents"]) for a in result["applies"]],
                         [(str(system), self.EVERYONE), (str(orca_home), ["codex"]), (str(system), ["codex"])])
        first_change = next(c for c in fake.calls if c[0] == "codex" and c[2].startswith("plugin marketplace add"))
        self.assertEqual(first_change[1], str(system))
        backups = [a["backup"] for a in result["applies"]]
        self.assertTrue(backups[0] and backups[1])
        self.assertIsNone(backups[2])  # nothing left for the system home: already-PASS components are skipped
        self.assertEqual(result["exit"], 0)  # trust:codex is MANUAL, the rest PASS or UNAVAILABLE
        states = {(v["codex_home"], c["id"]): c["state"] for v in result["verify"] for c in v["components"]}
        self.assertEqual({k: v for k, v in states.items() if v != setup.PASS},
                         {(str(home), "trust:codex"): setup.MANUAL for home in (system, orca_home)})
        self.assertEqual(states[(str(system), "orca-head-of-engineering:atlas")], setup.PASS)
        self.assertIn(setup.COMPANION_END, (bots / "atlas" / "SOUL.md").read_text(encoding="utf-8"))
        self.assertEqual((bots / "nova" / "SOUL.md").read_bytes(), nova)  # never another bot
        self.assert_one_hook_installation(fake, orca_home)
        for section in ("# AIWS", "## Apply", "## Verify (structural)", "## Steps only you can do", "## How to check"):
            self.assertIn(section, text)
        steps = text.split("## Steps only you can do")[1].split("## How to check")[0]
        self.assertIn(f"Codex home `{system}`: open a Codex session in that home", steps)
        self.assertIn(f"Codex home `{orca_home}`: open a Codex terminal in Orca, type `/hooks`", steps)
        self.assertIn("trust this folder", steps)
        self.assertIn("Restart the agent sessions", steps)
        self.assertNotIn("--orca-bot", steps)  # a bot was chosen
        self.assertNotIn("still waited", steps)
        check = text.split("## How to check")[1]
        flags = " --orca-bot atlas" + setup.root_flag(self.env)
        verify = [setup.with_codex_home(system, f"{setup.SETUP} verify{flags}"),
                  setup.with_codex_home(orca_home, f"{setup.SETUP} verify --agents codex{flags}")]
        self.assertEqual(result["check"]["verify"], verify)  # one per home, its CODEX_HOME, the chosen bot, the root
        for command in verify:
            self.assertIn(f"`{command}`", check)
        undo = [setup.rollback_command(self.env, backups[1], orca_home), setup.rollback_command(self.env, backups[0], system)]
        self.assertEqual(result["check"]["rollback"], undo)  # reverse order, each with its own CODEX_HOME
        self.assertIn(f"1. `{undo[0]}`", check)
        self.assertIn(f"2. `{undo[1]}`", check)

        # Again, from the command line: idempotent, and the chosen bot is checked without the flag.
        files = setup.tree(self.env.home)
        code, out, _ = self.main(fake, "--json")
        again = json.loads(out)
        self.assertEqual((code, [a["backup"] for a in again["applies"]]), (0, [None, None, None]))
        self.assert_one_hook_installation(fake, orca_home)
        self.assertEqual({k: v for k, v in setup.tree(self.env.home).items() if not k.startswith(".aiws/reports")},
                         {k: v for k, v in files.items() if not k.startswith(".aiws/reports")})
        for home in (system, orca_home):
            code, report, err = self.verify(fake, home=home)
            self.assertEqual(code, 0, err)
            self.assertEqual(self.states(json.loads(report))["continuity:codex"], setup.PASS)
        self.assertFalse(self.env.legacy.exists() or self.env.memory_db.exists())
        self.assertIn("orca-head-of-engineering:atlas", {c["id"] for c in again["verify"][0]["components"]})
        self.assertFalse(any("Restart" in s for s in again["steps"]))
        self.assertTrue(list((self.env.aiws / "reports").glob("*-install.md")))
        code, out, _ = self.main(fake, "--orca-bot", "nobody")
        self.assertEqual(code, 2)  # a CONFLICT is not an installation that works
        self.assertIn("orca-head-of-engineering (left untouched): no bot named nobody; bots: Atlas, Nova", out)
        code, out, _ = self.main(fake, "--orca-bot", "none")
        self.assertEqual(code, 0)
        self.assertNotIn("orca-head-of-engineering:atlas", out)
        self.assertIn("skipped by the member's choice", out)
        with self.assertRaises(SystemExit), contextlib.redirect_stderr(io.StringIO()):
            setup.main(["install", "--live", "--root", self.temp.name])  # live checks keep their own consent

        # The listed rollbacks, in that order, undo the install.
        for backup, home in ((backups[1], orca_home), (backups[0], system)):
            results = self.go(fake, setup.rollback, setup.scoped_env(self.env, home), backup)
            self.assertEqual([r for r in results if r["result"] in ("FAILED", "SKIPPED")], [])
        self.assertEqual((bots / "atlas" / "SOUL.md").read_bytes(), atlas)
        self.assertFalse(setup.open_backups(self.env))

    def test_install_migrates_a_0_9_500_installation_and_leaves_its_home_untouched(self):
        fake = FakeAgents(self.env)
        soul, _, _ = self.previous_install(fake)
        before = soul.read_bytes()
        memory = setup.load_memory_module()
        legacy_db = self.env.legacy / "memory" / "memory.db"
        with contextlib.closing(memory.connect(legacy_db)) as conn:
            memory.save(conn, "Existing learning", "Saved under the old release.", "", "global", "codex", "")
        write_files(self.env.legacy, {"events/before.jsonl": b"old events\n", "evidence/local.txt": b"local evidence\n"})
        legacy_before = setup.tree(self.env.legacy)
        result, _ = self.install(fake, self.env, "atlas")
        plan = self.states(result["plans"][0])
        for agent in self.EVERYONE:
            self.assertEqual((plan[f"core:{agent}"], plan[f"plugin:{agent}"], plan[f"continuity:{agent}"],
                              plan[f"legacy:{agent}"]), (setup.UPDATE, setup.MISSING, setup.MISSING, setup.UPDATE))
        self.assertEqual((plan["memory"], plan["orca-head-of-engineering:atlas"]), (setup.MISSING, setup.UPDATE))
        self.assertEqual(setup.load_state(self.env)["version"], "0.9.501")
        self.assertEqual(setup.tree(self.env.legacy), legacy_before)  # the AIEWS home is only read
        with contextlib.closing(memory.connect(self.env.memory_db)) as conn:
            self.assertEqual([row["title"] for row in memory.search(conn, "learning", "global")], ["Existing learning"])
        self.assertEqual(json.loads((self.env.claude / "settings.json").read_text(encoding="utf-8"))["theme"], "dark")
        self.assertTrue((self.env.codex / "config.toml").read_text(encoding="utf-8").startswith('model = "synthetic-model"'))
        after = soul.read_bytes()
        begin = setup.COMPANION_BEGIN.format("0.9.501").encode()
        self.assertIn(begin, after)
        self.assertEqual(before.split(OLD_COMPANION_BEGIN.encode())[0], after.split(begin)[0])
        self.assertEqual(before.split(OLD_COMPANION_END.encode())[1], after.split(setup.COMPANION_END.encode())[1])
        self.assertEqual(set(fake.claude["plugins"]), {setup.PLUGIN_ID, setup.CONTINUITY_ID})  # AIEWS retired in Claude
        code, out, err = self.verify(fake, "--orca-bot", "atlas")
        self.assertEqual({c["id"] for c in json.loads(out)["components"] if c["state"] != setup.PASS},
                         {"trust:codex", "legacy:codex", "split-brain"})  # Codex keeps AIEWS until the Human trusts the new hooks

    def test_failed_migration_rolls_back_the_0_9_500_plugins_core_and_both_soul_generations(self):
        fake = FakeAgents(self.env)
        soul, original_with_later_note, _ = self.previous_install(fake)
        old_soul = soul.read_bytes()
        paths = [self.env.core_path(agent) for agent in self.EVERYONE]
        paths += [self.env.legacy / rel for rel in ("channels", "releases/0.9.500", "state.json")]
        paths += [self.env.claude / "settings.json", self.env.codex / "config.toml", self.env.gemini / "import_manifest.json"]
        snapshots = {p: setup.fingerprint(p) for p in paths}
        records = {f"{kind}:{agent}" for kind in ("plugin", "continuity", "legacy-plugin", "legacy-continuity")
                   for agent in self.EVERYONE}
        def snapshots_cli():
            return {cid: setup.cli_snapshot(cid, self.env, TOOLS) for cid in records}

        before_cli = self.go(fake, snapshots_cli)
        write_companion = setup.write_companion

        def fail_after_soul_write(*args):
            write_companion(*args)
            self.assertIn(setup.COMPANION_BEGIN.format("0.9.501").encode(), soul.read_bytes())
            raise setup.SetupError("injected failure after the managed SOUL write")

        with mock.patch.object(setup, "write_companion", side_effect=fail_after_soul_write):
            code, _, err = self.cli(fake, "apply", "--yes", "--root", self.temp.name, "--orca-bot", "atlas")
        self.assertEqual(code, 1, err)
        self.assertIn("injected failure", err)
        self.assertTrue(setup.pending_path(self.env).is_file())
        code, out, err = self.cli(fake, "rollback", "--root", self.temp.name, "--json")
        self.assertEqual(code, 0, out + err)
        self.assertEqual(soul.read_bytes(), old_soul)
        self.assertEqual({p: setup.fingerprint(p) for p in paths}, snapshots)
        self.assertEqual(self.go(fake, snapshots_cli), before_cli)
        self.assertFalse(setup.tree(self.env.aiws / "releases" / "0.9.501"))
        self.assertFalse(setup.pending_path(self.env).exists())
        self.assertEqual(set(fake.claude["plugins"]), set(setup.LEGACY_IDS))  # AIEWS is back, AIWS is gone
        # The 0.9.500 engine's own journal, in the AIEWS home, was never touched by the current engine.
        self.assertEqual(soul.read_bytes(), old_soul)
        self.assertNotEqual(old_soul, original_with_later_note)

    def test_a_home_that_still_holds_an_aiws_0_9_2_install_is_refused_before_any_write(self):
        write_files(self.env.aiws, {"state.json": {"version": "0.9.203", "files": {}}})
        with self.assertRaises(setup.SetupError) as raised:
            setup.require_outside_legacy(self.env)
        self.assertIn("rename the whole folder", str(raised.exception))
        write_files(self.env.aiws, {"state.json": {"version": "0.9.501", "files": {}}})
        setup.require_outside_legacy(self.env)  # a current home is fine

    def test_frozen_legacy_home_and_diverged_memory_are_read_only(self):
        self.legacy_home()
        fake = FakeAgents(self.env)
        first, _ = self.install(fake, self.env, "none")
        self.assertEqual(first["applies"][0]["memory"]["result"], "migrated")
        self.assertEqual({k: v for k, v in self.states(first["verify"][0]).items() if k.startswith("legacy:")},
                         {f"legacy:{agent}": setup.PASS for agent in self.EVERYONE})
        self.assert_one_hook_installation(fake)

        # The fixture models an AIEWS session that edited one copied UID and then closed.
        memory = setup.load_memory_module()
        for diverged in (False, True):
            with self.subTest(diverged=diverged):
                if diverged:
                    with contextlib.closing(memory.connect(self.env.legacy_db)) as conn:
                        uid = conn.execute("SELECT uid FROM memories ORDER BY id LIMIT 1").fetchone()[0]
                        conn.execute("UPDATE memories SET tags = 'edited' WHERE uid = ?", (uid,))
                        memory.log(conn, "tag", uid, "codex")
                        conn.commit()
                legacy_before = setup.fingerprint(self.env.legacy)
                memory_before = self.env.memory_db.read_bytes()
                result, _ = self.install(fake, self.env, "none")
                self.assertEqual(result["exit"], 0)
                self.assertTrue(all(a["backup"] is None for a in result["applies"]))
                code, out, err = self.verify(fake, "--orca-bot", "none")
                self.assertEqual(code, 0, err)
                components = {c["id"]: c for c in json.loads(out)["components"]}
                self.assertEqual(components["memory"]["state"], setup.MANUAL if diverged else setup.PASS)
                if diverged:
                    self.assertIn(f"changed in AIEWS afterwards ({uid})", components["memory"]["evidence"])
                self.assertTrue(all(components[f"legacy:{a}"]["state"] == setup.PASS for a in self.EVERYONE))
                self.assertEqual(setup.fingerprint(self.env.legacy), legacy_before)
                self.assertEqual(self.env.memory_db.read_bytes(), memory_before)
                self.assert_one_hook_installation(fake)

    def test_unmanaged_home_stops_before_writing_settings_or_reports(self):
        root = Path(self.temp.name) / "unmanaged"
        write_files(root / "home" / ".aiws", {"my-data.txt": b"unmanaged, keep exactly\n"})
        before = setup.tree(root)
        fake = FakeAgents(self.env)
        for command, flags in (("install", ()), ("apply", ("--yes",))):
            with self.subTest(command=command):
                code, _, err = self.cli(fake, command, "--root", str(root), *flags)
                self.assertEqual(code, 1, err)
                self.assertIn("is not managed by AIWS", err)
                self.assertEqual(setup.tree(root), before)
                self.assertFalse(fake.calls)

    def test_verify_reports_structural_results_without_writing_to_unmanaged_home(self):
        fake = FakeAgents(self.env)
        result, _ = self.install(fake, self.env, "none")
        self.assertEqual(result["exit"], 0)
        code, out, err = self.verify(fake, "--orca-bot", "none")
        self.assertEqual(code, 0, err)
        expected = self.states(json.loads(out))
        (self.env.aiws / "state.json").unlink()
        write_files(self.env.aiws, {"unknown.dat": b"unmanaged content\n"})
        before = setup.tree(self.env.home)

        code, out, err = self.verify(fake, "--orca-bot", "none")
        self.assertEqual(code, 0, err)
        self.assertEqual(self.states(json.loads(out)), expected)
        self.assertEqual(setup.tree(self.env.home), before)

    def test_runtime_data_survives_full_rollback_and_is_managed_by_all_commands(self):
        fake = FakeAgents(self.env)
        result, _ = self.install(fake, self.env, "none")
        self.assertEqual(result["exit"], 0)
        files = {"events/events-v1.jsonl": b"events\n", "guard/events.log": b"guard\n",
                 "live-loop/cache/verdict.json": b"loop\n"}
        write_files(self.env.aiws, files)
        backup = result["applies"][0]["backup"]

        for command, flags, expected_exit in (("verify", (), 2), ("apply", ("--yes",), 0), ("install", (), 0)):
            with self.subTest(command=command):
                if backup:
                    done = self.go(fake, setup.rollback, self.env, backup)
                    self.assertFalse([r for r in done if r["result"] in ("FAILED", "SKIPPED")])
                self.assertFalse((self.env.aiws / "state.json").exists())
                code, out, err = self.cli(fake, command, "--root", self.temp.name, "--orca-bot", "none", "--json", *flags)
                self.assertEqual(code, expected_exit, err)
                result = json.loads(out)
                if command == "verify":
                    self.assertEqual(self.states(result)["continuity:codex"], setup.MISSING)
                    self.assertTrue(list((self.env.aiws / "reports").glob("*-verify.md")))
                    backup = None
                elif command == "apply":
                    backup = result["apply"]["backup"]
                    self.assertTrue(backup)
                else:
                    self.assertEqual(self.states(result["verify"][0])["continuity:codex"], setup.PASS)
                self.assertEqual({p: (self.env.aiws / p).read_bytes() for p in files}, files)

    def test_noncanonical_enabled_registration_blocks_plan_apply_and_install(self):
        for kind, name in (("plugin", setup.PLUGIN), ("continuity", setup.CONTINUITY)):
            for agent, source in (("claude", "inventory"), ("codex", "inventory"), ("codex", "config")):
                with self.subTest(plugin=name, agent=agent, source=source):
                    root = Path(self.temp.name) / f"{kind}-{agent}-{source}"
                    env = setup.Env(root, prepare=False)
                    env.home.mkdir(parents=True)
                    if agent == "codex":
                        env.codex.mkdir()  # Codex cannot return a plugin inventory without its home.
                    fake = FakeAgents(env)
                    alt = f"{name}@dev-local"
                    if source == "config":
                        _, state = fake.home(env)
                        state["extra"] = f'[plugins."{alt}"]\nenabled = true\n'
                        fake.write_codex_config(str(env.codex))
                    before = setup.tree(env.home)

                    def listing(cmd, target, **kwargs):
                        if cmd[1:] == ["plugin", "list", "--json"] and source == "inventory":
                            if cmd[0] == "claude" and agent == "claude":
                                row = {"id": f"{name}@{setup.MARKETPLACE}", "scope": "project", "enabled": True}
                                return 0, json.dumps([row]), ""
                            if cmd[0] == "codex" and agent == "codex":
                                row = {"pluginId": alt, "installed": True, "enabled": True}
                                return 0, json.dumps({"installed": [row]}), ""
                        return fake.run(cmd, target, **kwargs)

                    for command, flags in (("plan", ()), ("apply", ("--yes",)), ("install", ())):
                        code, out, err = self.cli(fake, command, "--root", str(root), "--orca-bot", "none", "--json",
                                                  *flags, run=listing)
                        self.assertEqual(code, 2, err)
                        result = json.loads(out)
                        rows = result["plans"][0]["components"] if command == "install" else result["components"]
                        conflict = next(c for c in rows if c["id"] == f"{kind}:{agent}")
                        self.assertEqual(conflict["state"], setup.CONFLICT)
                        self.assertIn("1 enabled registration", conflict["evidence"])
                        self.assertIn("scope project" if agent == "claude" else alt, conflict["evidence"])
                        self.assertEqual(conflict["actions"], [])
                        self.assertNotIn("_registration_conflict", conflict)
                        self.assertEqual(setup.tree(env.home), before)
                    self.assertFalse([call for call in fake.calls if call[2].startswith("plugin ")
                                      and " list" not in call[2]])

    def test_antigravity_mixed_registrations_use_enabled_package_as_conflict_evidence(self):
        fake = FakeAgents(self.env)
        for kind, name, path in (("plugin", setup.PLUGIN, self.pkgs.codex / setup.PLUGIN),
                                 ("continuity", setup.CONTINUITY, self.pkgs.continuity)):
            with self.subTest(plugin=name):
                active = {"name": name, "enabled": True, "version": setup.canonical_version(), "path": str(path)}
                disabled = {**active, "enabled": False, "path": str(self.env.gemini / "disabled")}

                def listing(cmd, env, **kwargs):
                    if cmd == ["agy", "plugin", "list", "--json"]:
                        return 0, json.dumps([disabled, active]), ""
                    return fake.run(cmd, env, **kwargs)

                before = setup.tree(self.env.home)
                code, out, err = self.cli(fake, "install", "--root", self.temp.name, "--agents", "antigravity", "--json",
                                          run=listing)
                self.assertEqual(code, 2, err)
                rows = json.loads(out)["plans"][0]["components"]
                conflict = next(c for c in rows if c["id"] == f"{kind}:antigravity")
                self.assertEqual(conflict["state"], setup.CONFLICT)
                self.assertIn("1 enabled and 1 disabled", conflict["evidence"])
                self.assertIn(str(path), conflict["evidence"])
                self.assertIn("matches the package", conflict["evidence"])
                self.assertEqual(setup.tree(self.env.home), before)

    def test_verify_fails_duplicate_enabled_hook_registrations_and_marketplaces(self):
        fake = FakeAgents(self.env)
        result, _ = self.install(fake, self.env, "none")
        self.assertEqual(result["exit"], 0)
        self.assert_one_hook_installation(fake)
        for agent in self.EVERYONE:
            for marketplace in (False, True) if agent != "antigravity" else (False,):
                with self.subTest(agent=agent, marketplace=marketplace):
                    tool = TOOLS[agent]

                    def duplicate(cmd, env, **kwargs):
                        code, out, err = fake.run(cmd, env, **kwargs)
                        action = ["plugin", "marketplace", "list"] if marketplace else ["plugin", "list"]
                        if cmd[0] != tool or cmd[1:] != action + ["--json"]:
                            return code, out, err
                        obj = json.loads(out)
                        rows = obj["marketplaces" if marketplace else "installed"] if agent == "codex" else obj
                        key = "name" if marketplace or agent == "antigravity" else "pluginId" if agent == "codex" else "id"
                        name = setup.MARKETPLACE if marketplace else setup.CONTINUITY if agent == "antigravity" \
                            else setup.CONTINUITY_ID
                        hook = next(r for r in rows if r[key] == name)
                        rows.append(hook.copy())
                        return code, json.dumps(obj), err

                    code, out, err = self.verify(fake, "--agents", agent, "--orca-bot", "none", run=duplicate)
                    self.assertEqual(code, 2, err)
                    comp = next(c for c in json.loads(out)["components"] if c["id"] == f"continuity:{agent}")
                    phrase = f"2 {setup.MARKETPLACE} marketplace" if marketplace else f"2 enabled {setup.CONTINUITY}"
                    self.assertEqual(comp["state"], setup.FAIL)
                    self.assertIn(phrase, comp["evidence"])
        config = self.env.codex / "config.toml"
        with config.open("a", encoding="utf-8") as out:
            out.write(f'\n[plugins."{setup.CONTINUITY_ID}"]\nenabled = true\n')
        code, out, err = self.verify(fake, "--agents", "codex", "--orca-bot", "none")
        self.assertEqual(code, 2, err)
        comp = next(c for c in json.loads(out)["components"] if c["id"] == "continuity:codex")
        self.assertEqual(comp["state"], setup.FAIL)
        self.assertIn("registration tables", comp["evidence"])

    def test_plan_lists_opencode_leftovers_as_optional_cleanup_and_changes_nothing(self):
        """0.9.500 step 4 (I3): `plan` reports what an OpenCode install left as an optional cleanup, writes nothing."""
        fake = FakeAgents(self.env)
        result, _ = self.install(fake, self.env)
        self.assertEqual(result["exit"], 0)
        code, out, _ = self.cli(fake, "plan", "--root", self.temp.name, "--json")
        self.assertEqual(json.loads(out)["optional_cleanup"], [])  # a clean install has none
        self.assertNotIn("Optional cleanup", self.cli(fake, "plan", "--root", self.temp.name)[1])
        old = self.env.home / ".config" / "opencode"
        write_files(old, {"plugins/aiws-continuity.js": "// AIWS 0.9.400\n"})  # one leftover still on disk
        channel = next((self.env.aiws / "channels").rglob(setup.CONTINUITY))
        write_files(channel, {"opencode/aiws-continuity.js": "// AIWS 0.9.400\n"})
        kept = self.env.aiws / "releases" / "0.9.303" / "claude" / setup.CONTINUITY  # an earlier release install keeps
        write_files(kept, {"opencode/aiws-continuity.js": "// AIWS 0.9.303\n"})
        state_path = self.env.aiws / "state.json"
        state = json.loads(state_path.read_text(encoding="utf-8"))
        state["files"].update({str(old / "AGENTS.md"): "x", str(old / "plugins" / "aiws-continuity.js"): "x"})
        state_path.write_text(json.dumps(state), encoding="utf-8")

        def tree():
            root = Path(self.temp.name)
            return {p.relative_to(root).as_posix(): (p.is_dir(), p.stat().st_mtime_ns,
                                                     None if p.is_dir() else hashlib.sha256(p.read_bytes()).hexdigest())
                    for p in sorted(root.rglob("*"))}
        before, calls = tree(), len(fake.calls)
        code, out, _ = self.cli(fake, "plan", "--root", self.temp.name, "--json")
        items = json.loads(out)["optional_cleanup"]
        self.assertEqual([(i["kind"], Path(i["path"]).name, i["exists"]) for i in items],
                         [("state-entry", "AGENTS.md", False), ("state-entry", "aiws-continuity.js", True),
                          ("channel-folder", "opencode", True), ("release-folder", "opencode", True)])
        code, text, _ = self.cli(fake, "plan", "--root", self.temp.name)
        self.assertIn("## Optional cleanup: removed channel OpenCode", text)
        self.assertIn(f"| channel-folder | `{channel / 'opencode'}` | yes |", text)
        self.assertIn(f"| release-folder | `{kept / 'opencode'}` | yes |", text)
        self.assertEqual(tree(), before)  # plan wrote, moved and deleted nothing
        self.assertFalse([c for c in fake.calls[calls:] if " add" in f" {c[2]}" or "remove" in c[2]])

    def test_install_over_a_0_9_400_opencode_install_drops_its_leftovers_without_recreating_them(self):
        """0.9.400 also installed into OpenCode: its state.json keeps owned ~/.config/opencode paths (deleted by hand
        since) and every channel's aiws-continuity/ has an opencode/ folder. A newer install must neither fail on nor
        recreate those paths, must drop the channel folder, verify and roll back."""
        fake = FakeAgents(self.env)
        result, _ = self.install(fake, self.env)
        self.assertEqual(result["exit"], 0)
        old = self.env.home / ".config" / "opencode"
        stale = {str(old / "AGENTS.md"): "x", str(old / "skills" / "data-analysis"): "x",
                 str(old / "aiws-continuity"): "x", str(old / "plugins" / "aiws-continuity.js"): "x"}
        channels = sorted(p for where in ("channels", "releases") for p in (self.env.aiws / where).rglob(setup.CONTINUITY))
        self.assertTrue(channels)
        for folder in channels:  # 0.9.400 shipped the OpenCode adapter inside the plugin folder
            write_files(folder, {"opencode/aiws-continuity.js": "// AIWS 0.9.400\n"})
            self.assertNotEqual(setup.tree(folder), self.pkgs.continuity_tree)
        state_path = self.env.aiws / "state.json"
        state = json.loads(state_path.read_text(encoding="utf-8"))
        for key in state["files"]:  # what 0.9.400 recorded as its own output included that folder
            if any(Path(key) in folder.parents for folder in channels):
                state["files"][key] = setup.fingerprint(Path(key))
        state["files"].update(stale)
        state_path.write_text(json.dumps(state), encoding="utf-8")

        again, _ = self.install(fake, self.env)
        self.assertEqual(again["exit"], 0)
        self.assertFalse(old.exists())  # never recreated
        self.assertFalse(any((folder / "opencode").exists() for folder in channels))
        states = {(v["codex_home"], c["id"]): c["state"] for v in again["verify"] for c in v["components"]}
        self.assertEqual({k: v for k, v in states.items() if v not in (setup.PASS, setup.UNAVAILABLE)},
                         {(str(self.env.codex), "trust:codex"): setup.MANUAL})
        # The stale keys are inert: nothing reads them for a path AIWS still manages.
        self.assertTrue(set(stale) <= set(json.loads(state_path.read_text(encoding="utf-8"))["files"]))
        for backup in reversed([a["backup"] for a in again["applies"] if a["backup"]]):
            results = self.go(fake, setup.rollback, self.env, backup)
            self.assertEqual([r for r in results if r["result"] in ("FAILED", "SKIPPED")], [])
        self.assertFalse(old.exists())

    def test_install_without_a_choice_asks_for_the_bot(self):
        fake = FakeAgents(self.env)
        fake.orca_tool = "orca"
        soul = self.env.home / ".orca" / "bots" / "atlas" / "SOUL.md"
        write_files(soul.parent.parent, {"atlas/bot.json": {"id": "p1", "name": "Atlas"}, "atlas/SOUL.md": "I am Atlas.\n"})
        original = soul.read_bytes()
        result, text = self.install(fake, self.env)
        self.assertEqual(result["exit"], 0)  # MANUAL: optional, never chosen by default
        self.assertEqual(soul.read_bytes(), original)
        self.assertIn("Tell your agent which Orca bot should be your Head of Engineering (`--orca-bot <name>`; "
                      "bots: Atlas), or `--orca-bot none`.", result["steps"])
        self.assertEqual([a["codex_home"] for a in result["applies"]], [str(self.env.codex)])  # one Codex home
        self.assertEqual(result["check"]["verify"], [setup.with_codex_home(
            self.env.codex, f"{setup.SETUP} verify{setup.root_flag(self.env)}")])

    def test_one_install_retires_a_shared_cache_legacy_install_in_every_home(self):
        """Homes sharing one plugin cache retire 0.9.203 one after the other: the system home only once Orca's home
        has AIWS (the second system pass), Orca's home only after that (the one extra Codex round)."""
        self.legacy_home()
        orca_home = self.orca_account(shared_cache=True)
        fake = FakeAgents(self.env)
        fake.codex[str(orca_home)] = {"markets": {}, "plugins": {}, "extra": ""}
        self.install_legacy(fake, orca_home)
        before = self.snapshot_agents(fake, orca_home)
        for home in (self.env.codex, orca_home):  # trusted earlier (trust entries survive a rollback)
            fake.codex[str(home)]["trust"] = setup.codex_trust_hashes()
            fake.write_codex_config(str(home))
        result, text = self.install(fake, self.env, "none")
        system, orca = str(self.env.codex), str(orca_home)
        self.assertEqual([a["codex_home"] for a in result["applies"]], [system, orca, system, orca, system])
        self.assertIn("legacy:codex", result["applies"][0]["blocked"])
        self.assertIn("legacy:codex", result["applies"][1]["blocked"])
        self.assertEqual([a["applied"] for a in result["applies"][2:]], [["legacy:codex"], ["legacy:codex"], []])
        self.assertEqual(result["exit"], 0)  # one command
        self.assertNotIn("/hooks", text)
        self.assertFalse(any("still waited" in s for s in result["steps"]))
        self.assertEqual(self.states({"components": [c for v in result["verify"] for c in v["components"]]})
                         ["split-brain"], setup.PASS)
        for a in reversed([a for a in result["applies"] if a["backup"]]):
            results = self.go(fake, setup.rollback, setup.scoped_env(self.env, Path(a["codex_home"])), a["backup"])
            self.assertEqual([r for r in results if r["result"] in ("FAILED", "SKIPPED")], [])
        self.assertEqual(self.snapshot_agents(fake, orca_home), before)

    def test_steps_name_the_home_that_still_needs_install_again(self):
        verify = [{"codex_home": "home-1", "components": [setup.component("legacy:codex", setup.UPDATE, "waits")]},
                  {"codex_home": "home-2", "components": [setup.component("plugin:codex", setup.PASS, "ok")]}]
        steps = setup.human_steps(self.env, verify, [])
        self.assertIn(f"Run `{setup.setup_command(self.env)}` again for CODEX_HOME `home-1`: legacy:codex still "
                      "waited for another home or step in this run.", steps)
        self.assertFalse(any("home-2" in s for s in steps))

    def test_install_stops_at_a_failing_apply_and_names_its_recovery(self):
        orca_home = self.orca_account()
        fake = FakeAgents(self.env)

        def failing(cmd, env, **kwargs):
            # Orca's home: `plugin add` fails after AGENTS.md was written and the marketplace registered, which also
            # changed what the Project Persistence plugin (same marketplace, not run yet) reports.
            if cmd[0] == "codex" and env.vars.get("CODEX_HOME") == str(orca_home) and cmd[1:3] == ["plugin", "add"]:
                return (1, "", "simulated failure")
            return fake.run(cmd, env, **kwargs)
        code, out, err = self.main(fake, run=failing)
        self.assertEqual(code, 1)
        pending = setup.pending_path(self.env).read_text(encoding="utf-8").strip()
        completed = next(b for b, _ in setup.open_backups(self.env) if b != pending)
        self.assertIn("## Apply", out)  # the plans and the system apply were printed before the failure
        self.assertIn(f"1. `{setup.rollback_command(self.env, pending, orca_home)}`", err)
        self.assertIn(f"2. `{setup.rollback_command(self.env, completed, self.env.codex)}`", err)
        results = self.go(fake, setup.rollback, setup.scoped_env(self.env, orca_home), pending)
        self.assertEqual([r for r in results if r["result"] in ("FAILED", "SKIPPED")], [])
        self.assertIn({"path": str(orca_home / "AGENTS.md"), "result": "RESTORED"}, results)
        self.assertEqual(fake.codex[str(orca_home)]["markets"], {})  # the registered marketplace is undone
        following = next(r for r in results if r["result"] == "NEXT")
        self.assertEqual(following["path"], completed)
        self.go(fake, setup.rollback, self.env, following["path"])
        self.assertFalse(setup.pending_path(self.env).exists() or setup.open_backups(self.env))
        self.assertFalse((orca_home / "AGENTS.md").exists() or self.env.core_path("codex").exists())

    def test_install_refuses_an_unfinished_apply_and_keeps_completed_passes_undoable(self):
        self.orca_account()
        fake = FakeAgents(self.env)
        unfinished = "20990101T000000000000Z"
        self.env.aiws.mkdir(parents=True, exist_ok=True)
        setup.pending_path(self.env).write_text(unfinished, encoding="utf-8")
        code, out, err = self.main(fake)
        self.assertEqual(code, 1)  # never exit 0 with a guard in place, even with nothing to apply
        self.assertIn(f"did not finish (backup {unfinished})", err)
        self.assertIn(f"1. `{setup.rollback_command(self.env, unfinished)}`", err)
        self.assertFalse([c for c in fake.calls if c[0] == "codex" and " add " in f" {c[2]} "])  # nothing applied
        setup.pending_path(self.env).unlink()
        # A later pass fails before its own guard exists (a package build error): the completed pass stays listed.
        # Detections: the plan of each home (2), the system pass (3), then Orca's pass fails.
        build = {"side_effect": [self.pkgs, self.pkgs, self.pkgs, setup.SetupError("package build failed")]}
        code, out, err = self.main(fake, "--json", packages=build)
        self.assertEqual(code, 1)
        failed = json.loads(out)
        self.assertIn("package build failed", failed["error"])
        self.assertEqual(failed["rollback"], [setup.rollback_command(self.env, failed["applies"][0]["backup"],
                                                                     self.env.codex)])
        self.assertIn("Recovery: run these rollbacks in this order", err)
        self.assertFalse(setup.pending_path(self.env).exists())

    def test_printed_rollback_and_verify_work_from_the_command_line_under_a_root_with_a_space(self):
        root = Path(self.temp.name) / "my root"
        env = setup.Env(root)
        orca_home = self.orca_account(env=env)
        fake = FakeAgents(env)
        code, out, _ = self.main(fake, "--json", root=root)
        result = json.loads(out)
        self.assertEqual(code, 0)
        quoted = setup.shell_quote(env.root)
        self.assertNotEqual(quoted, str(env.root))  # the space needs quoting
        self.assertTrue(all(f"--root {quoted}" in c for c in result["check"]["rollback"] + result["check"]["verify"]))
        # CODEX_HOME exactly as the printed commands set it, through the command line.
        code, out, err = self.cli(fake, "verify", "--agents", "codex", "--root", str(root), "--json",
                                  environ={"CODEX_HOME": str(orca_home)})
        self.assertEqual((code, json.loads(out)["facts"]["codex_home"]), (0, str(orca_home)), err)
        applies = [(a["backup"], a["codex_home"]) for a in result["applies"] if a["backup"]]
        self.assertEqual([h for _, h in applies], [str(env.codex), str(orca_home)])
        for backup, home in reversed(applies):
            code, out, err = self.cli(fake, "rollback", "--backup", backup, "--root", str(root),
                                      environ={"CODEX_HOME": home})
            self.assertEqual(code, 0, out + err)
        self.assertFalse(setup.open_backups(env))
        outside = Path(self.temp.name) / "elsewhere"
        with mock.patch.dict(os.environ, {"CODEX_HOME": str(outside)}):
            self.assertEqual(setup.Env(root).codex, env.home / ".codex")  # outside the root: never used

    def test_repoint_consent_covers_only_what_the_preflight_showed(self):
        orca_home = self.orca_account()
        fake = FakeAgents(self.env)
        checkouts = [Path(self.temp.name) / name for name in ("checkout-a", "checkout-b")]
        for checkout in checkouts:
            write_files(checkout, {".agents/plugins/marketplace.json": {"name": setup.MARKETPLACE}})
        fake.codex[str(orca_home)] = {"markets": {setup.MARKETPLACE: str(checkouts[0])}, "plugins": {}, "extra": ""}
        fake.write_codex_config(str(orca_home))
        result, text = self.install(fake, self.env, "none")  # no consent: shown before any write, then blocked
        self.assertIn("| plugin:codex | REPOINT |", text.split("## Apply")[0].split(f"Codex home `{orca_home}`")[1])
        self.assertIn("plugin:codex", result["applies"][1]["blocked"])
        self.assertTrue(any("--allow-repoint" in s for s in result["steps"]))
        real = setup.apply

        def apply_then_move(target, report, *args):  # the folder changes after the preflight
            done = real(target, report, *args)
            if setup.same_path(target.codex, self.env.codex):
                fake.codex[str(orca_home)]["markets"][setup.MARKETPLACE] = str(checkouts[1])
            return done
        result, _ = self.install(fake, self.env, "none", True, [mock.patch.object(setup, "apply", side_effect=apply_then_move)])
        self.assertIn("plugin:codex", result["applies"][1]["blocked"])  # consent covered checkout-a, not checkout-b
        self.assertEqual(fake.codex[str(orca_home)]["markets"][setup.MARKETPLACE], str(checkouts[1]))
        result, _ = self.install(fake, self.env, "none", True)  # consent for exactly what the preflight showed
        self.assertIn("plugin:codex", result["applies"][1]["applied"])
        self.assertTrue(setup.same_path(fake.codex[str(orca_home)]["markets"][setup.MARKETPLACE],
                                        self.env.aiws / "channels" / "codex"))

    def test_first_install_creates_a_missing_system_codex_home(self):
        fake = FakeAgents(self.env)
        shutil.rmtree(self.env.codex)  # Codex installed but never started: no ~/.codex yet
        result, text = self.install(fake, self.env, "none")
        self.assertTrue(self.env.codex.is_dir())
        self.assertIn("Created the empty system Codex home", text)
        self.assertIn("plugin:codex", result["applies"][0]["applied"])
        self.assertEqual(result["exit"], 0)  # one run: trust:codex MANUAL only

    def seed_marketplace(self, fake, home, checkout):
        write_files(checkout, {".agents/plugins/marketplace.json": {"name": setup.MARKETPLACE}})
        fake.codex.setdefault(str(home), {"markets": {}, "plugins": {}, "extra": ""})["markets"][setup.MARKETPLACE] = \
            str(checkout)
        fake.write_codex_config(str(home))

    def test_plan_shows_every_codex_home_with_its_repoint_source(self):
        orca_home = self.orca_account()
        fake = FakeAgents(self.env)
        checkout = Path(self.temp.name) / "managed-checkout"
        self.seed_marketplace(fake, orca_home, checkout)
        code, out, _ = self.cli(fake, "plan", "--root", self.temp.name, "--json")
        plan = json.loads(out)
        self.assertEqual(code, 2)
        self.assertEqual([p["codex_home"] for p in plan["plans"]], [str(self.env.codex), str(orca_home)])
        self.assertEqual(plan["facts"]["codex_home"], str(self.env.codex))  # the system home stays at the top
        repoint = next(c for c in plan["plans"][1]["components"] if c["state"] == setup.REPOINT)
        self.assertEqual((repoint["id"], setup.plain_path(repoint["current"])), ("plugin:codex", str(checkout)))
        code, out, _ = self.cli(fake, "plan", "--root", self.temp.name)
        managed = out.split(f"## Plan for the Codex home `{orca_home}` (codex)")[1]
        self.assertIn(f"| plugin:codex | REPOINT | aiws-local points to \\\\?\\{checkout}", managed)
        self.assertFalse([c for c in fake.calls if " add" in f" {c[2]}" or "remove" in c[2]])  # plan never writes

    def test_a_system_repoint_follows_the_source_shown_and_rolls_back(self):
        orca_home = self.orca_account()
        fake = FakeAgents(self.env)
        shown, moved = Path(self.temp.name) / "checkout-a", Path(self.temp.name) / "checkout-b"
        self.seed_marketplace(fake, self.env.codex, shown)
        write_files(moved, {".agents/plugins/marketplace.json": {"name": setup.MARKETPLACE}})
        real, calls = setup.detect, []

        def move_after_the_plans(target, names, choice):  # the registration moves while Orca's home is inventoried
            report = real(target, names, choice)
            calls.append(target.codex)
            if calls == [self.env.codex, orca_home]:
                self.seed_marketplace(fake, self.env.codex, moved)
            return report
        result, _ = self.install(fake, self.env, "none", True, [mock.patch.object(setup, "detect",
                                                                               side_effect=move_after_the_plans)])
        self.assertIn("plugin:codex", result["applies"][0]["blocked"])  # consent covered checkout-a only
        self.assertEqual(fake.codex[str(self.env.codex)]["markets"][setup.MARKETPLACE], str(moved))
        for a in reversed([a for a in result["applies"] if a["backup"]]):
            results = self.go(fake, setup.rollback, setup.scoped_env(self.env, Path(a["codex_home"])), a["backup"])
            self.assertEqual([r for r in results if r["result"] in ("FAILED", "SKIPPED")], [])
        self.assertFalse(setup.pending_path(self.env).exists())
        self.assertEqual(fake.codex[str(self.env.codex)]["markets"][setup.MARKETPLACE], str(moved))
        # Between a pass's own detection and its apply: the fresh snapshot apply takes decides, and is the pre-state.
        report = self.go(fake, setup.detect, self.env, ["codex"])
        try:
            key = setup.repoint_key(next(c for c in report["components"] if c["id"] == "plugin:codex"))
            self.seed_marketplace(fake, self.env.codex, shown)
            done = self.go(fake, setup.apply, self.env, report, True, {key})
        finally:
            report["_pkgs"].close()
        self.assertIn("plugin:codex", done["blocked"])
        self.assertEqual(fake.codex[str(self.env.codex)]["markets"][setup.MARKETPLACE], str(shown))
        if done["backup"]:
            self.go(fake, setup.rollback, self.env, done["backup"])
        # Consent for exactly the source shown: moved, and rollback puts that very registration back.
        result, _ = self.install(fake, self.env, "none", True)
        self.assertIn("plugin:codex", result["applies"][0]["applied"])
        for a in reversed([a for a in result["applies"] if a["backup"]]):
            results = self.go(fake, setup.rollback, setup.scoped_env(self.env, Path(a["codex_home"])), a["backup"])
            self.assertEqual([r for r in results if r["result"] in ("FAILED", "SKIPPED")], [])
        self.assertEqual(fake.codex[str(self.env.codex)]["markets"][setup.MARKETPLACE], str(shown))
        self.assertFalse(setup.pending_path(self.env).exists() or setup.open_backups(self.env))


class CompanionTest(unittest.TestCase):
    """0.9.301: the official Head of Engineering block in the SOUL.md of the Orca bot the member chose."""

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.env = setup.Env(Path(self.temp.name))
        self.block = setup.companion_block()
        self.version = setup.canonical_version()
        self.stack = contextlib.ExitStack()
        self.stack.enter_context(mock.patch.object(setup, "find_tool", side_effect=lambda n: "orca" if n == "orca" else None))
        # Under --root the bot folders are scanned: any CLI call fails the test.
        self.stack.enter_context(mock.patch.object(setup, "run", side_effect=AssertionError("no CLI call expected")))

    def tearDown(self):
        self.stack.close()
        self.temp.cleanup()

    def bot(self, name, soul, folder=None, bot_id=None):
        folder = self.env.home / ".orca" / "bots" / (folder or name.lower())
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "bot.json").write_text(json.dumps({"id": bot_id or "id-" + name, "name": name}), encoding="utf-8")
        for other in ("MEMORY.md", "AGENTS.md", "CLAUDE.md"):
            (folder / other).write_bytes(b"owned by Orca or the bot\r\n")
        if soul is not None:
            (folder / "SOUL.md").write_bytes(soul)
        return folder / "SOUL.md"

    def marked(self, version=None, inside=None, nl="\n"):
        return (setup.COMPANION_BEGIN.format(version or self.version) + "\n" + (inside or self.block)
                + setup.COMPANION_END + "\n").replace("\n", nl).encode()

    def others(self):
        """Every bot file except SOUL.md, by content: setup never writes them."""
        return {p: p.read_bytes() for p in (self.env.home / ".orca").rglob("*") if p.is_file() and p.name != "SOUL.md"}

    def detect(self, choice=None):
        return setup.detect_companion(self.env, {"orca": "orca"}, setup.load_state(self.env), choice)

    def state(self, choice="atlas"):
        return [c["state"] for c in self.detect(choice)]

    def apply(self, choice="atlas"):
        return setup.apply(self.env, {"facts": {"source_head": "test"}, "_pkgs": None, "components": self.detect(choice)},
                           allow_repoint=False)

    def roundtrip(self, original, expected, choice="atlas"):
        """Apply, check the bytes, idempotence and PASS, roll back to the exact original bytes."""
        soul = self.bot("Atlas", original)
        untouched = self.others()
        done = self.apply(choice)
        self.assertEqual(done["applied"], ["orca-head-of-engineering:atlas"])
        self.assertEqual(soul.read_bytes(), expected)
        self.assertEqual(self.state(), [setup.PASS])
        self.assertEqual(self.state(None), [setup.PASS])  # without a choice: the bots that have the block
        self.assertIsNone(self.apply()["backup"])
        results = setup.rollback(self.env, done["backup"])
        self.assertIn({"path": str(soul), "result": "RESTORED"}, results)
        self.assertTrue(any(r["result"] == "REFERENCE" and r["path"] == str(soul) for r in results))
        self.assertEqual(soul.read_bytes(), original)
        self.assertEqual(self.others(), untouched)
        return done

    def test_fresh_block_is_appended_after_one_blank_line(self):
        for original, sep in ((b"I am Atlas.\n", b"\n"), (b"I am Atlas.", b"\n\n"), (b"I am Atlas.\n\n", b""),
                              (b"", b"")):
            with self.subTest(original=original):
                self.bot("Atlas", original)
                self.assertEqual(self.state("ATLAS"), [setup.MISSING])  # names in any case
                self.roundtrip(original, original + sep + self.marked())

    def test_crlf_file_keeps_crlf(self):
        original = b"Line 1\r\nLine 2\r\n"
        self.roundtrip(original, original + b"\r\n" + self.marked(nl="\r\n"))
        self.bot("Atlas", original)
        self.apply()
        data = (self.env.home / ".orca" / "bots" / "atlas" / "SOUL.md").read_bytes()
        self.assertNotIn(b"\n", data.replace(b"\r\n", b""))

    def test_hand_pasted_block_is_wrapped_in_place_without_duplicating_it(self):
        begin, end = setup.COMPANION_BEGIN.format(self.version), setup.COMPANION_END
        for nl in ("\n", "\r\n"):
            with self.subTest(nl=repr(nl)):
                original = ("# Atlas\n\nMy personality.\n\n" + self.block + "\n## Later section\n").replace("\n", nl).encode()
                self.bot("Atlas", original)
                self.assertEqual(self.state(), [setup.UPDATE])
                self.assertIn("pasted by hand", self.detect("atlas")[0]["evidence"])
                soul = self.env.home / ".orca" / "bots" / "atlas" / "SOUL.md"
                done = self.apply()
                after = soul.read_bytes().decode().split(nl)
                added = [line for line in after if line in (begin, end)]
                self.assertEqual(added, [begin, end])  # exactly the two marker lines
                self.assertEqual([line for line in after if line not in (begin, end)], original.decode().split(nl))
                self.assertEqual(soul.read_text(encoding="utf-8").count("## AIWS Head of Engineering"), 1)
                self.assertEqual(self.state(), [setup.PASS])
                setup.rollback(self.env, done["backup"])
                self.assertEqual(soul.read_bytes(), original)  # the unmarked block, as it was
        tail = b"Me.\n\n" + self.block.rstrip("\n").encode()  # pasted at the very end, no final newline
        self.roundtrip(tail, b"Me.\n\n" + self.marked())

    def test_older_block_is_updated_in_place(self):
        soul = self.bot("Atlas", None)
        old = "Old official text.\n"
        self.env.aiws.mkdir(parents=True)
        (self.env.aiws / "state.json").write_text(json.dumps({"files": {f"orca-head-of-engineering:{soul}": setup.sha(old.encode())}}),
                                                   encoding="utf-8")
        original = b"Top.\n\n" + self.marked("0.9.299", old) + b"\nBottom.\n"
        soul.write_bytes(original)
        self.assertEqual(self.state(), [setup.UPDATE])
        self.roundtrip(original, b"Top.\n\n" + self.marked() + b"\nBottom.\n")
        # Official content under another version needs no record; unrecorded content is someone's edit.
        self.roundtrip(self.marked("0.9.299"), self.marked())
        soul.write_bytes(self.marked("0.9.299", "Someone else's text.\n"))
        self.assertEqual(self.state(), [setup.CONFLICT])

    def test_conflicts_are_reported_and_never_touched(self):
        begin = setup.COMPANION_BEGIN.format(self.version).encode()
        cases = {"edited inside": self.marked(inside=self.block + "My own line.\n"),
                 "BEGIN without END": begin + b"\n" + self.block.encode(),
                 "END without BEGIN": self.block.encode() + setup.COMPANION_END.encode() + b"\n",
                 "END before BEGIN": setup.COMPANION_END.encode() + b"\n" + begin + b"\n",
                 "two blocks": self.marked() + b"\n" + self.marked(),
                 "edited marker": self.marked().replace(b"(managed by", b"(owned by"),
                 "official block twice": self.block.encode() + b"\n" + self.block.encode(),
                 "different unmarked section": b"## AIWS Head of Engineering\n\nMy older version.\n",
                 "not UTF-8": b"\xff\xfe broken\n"}
        for name, data in cases.items():
            with self.subTest(case=name):
                soul = self.bot("Atlas", data)
                self.assertEqual(self.state(), [setup.CONFLICT])
                self.assertIn("left untouched", self.detect("atlas")[0]["evidence"])
                self.assertIsNone(self.apply()["backup"])
                self.assertEqual(soul.read_bytes(), data)

    def test_old_markers_with_recorded_block_upgrade_in_place_without_adding_an_end_newline(self):
        body = setup.normalize(release_bytes("deployment/orca/companion/SOUL-block.md")).rstrip(b"\n") + b"\n"
        prefix = b"\xef\xbb\xbfMy notes.\r\n\r\n"
        original = prefix + (OLD_COMPANION_BEGIN.encode() + b"\n" + body + OLD_COMPANION_END.encode()).replace(
            b"\n", b"\r\n")
        soul = self.bot("Atlas", original)
        write_files(self.env.aiws, {"state.json": {"files": {f"orca-head-of-engineering:{soul}": setup.sha(body)}}})
        self.assertEqual(self.state(), [setup.UPDATE])
        self.assertEqual(self.state(None), [setup.MANUAL])  # old marker is still found without --orca-bot
        self.roundtrip(original, prefix + self.marked(nl="\r\n").removesuffix(b"\r\n"))

    def test_a_block_written_by_an_earlier_release_upgrades_without_any_record(self):
        """The new home has no record of the old install: the hashes of the earlier official blocks stand for it."""
        body = setup.normalize(release_bytes("deployment/orca/companion/SOUL-block.md")).rstrip(b"\n") + b"\n"
        self.assertIn(setup.sha(body), setup.COMPANION_PREVIOUS_BLOCKS)
        original = b"My notes.\n\n" + OLD_COMPANION_BEGIN.encode() + b"\n" + body + OLD_COMPANION_END.encode()
        self.bot("Atlas", original)
        self.assertEqual(self.state(), [setup.UPDATE])
        edited = original.replace(body, body + b"Edited by the user.\n")
        self.bot("Nova", edited)
        self.assertEqual(self.state("nova"), [setup.CONFLICT])

    def test_mixed_marker_pairs_both_generations_and_edited_old_block_are_conflicts(self):
        body = setup.normalize(release_bytes("deployment/orca/companion/SOUL-block.md")).rstrip(b"\n") + b"\n"
        old = OLD_COMPANION_BEGIN.encode() + b"\n" + body + OLD_COMPANION_END.encode() + b"\n"
        soul = self.bot("Atlas", old)
        write_files(self.env.aiws, {"state.json": {"files": {f"orca-head-of-engineering:{soul}": setup.sha(body)}}})
        cases = {
            "old BEGIN and new END": (old.replace(OLD_COMPANION_END.encode(), setup.COMPANION_END.encode()), "marker lines were edited"),
            "new BEGIN and old END": (old.replace(OLD_COMPANION_BEGIN.encode(), setup.COMPANION_BEGIN.format(self.version).encode()),
                                      "marker lines were edited"),
            "old and new blocks": (old + self.marked(), "2 BEGIN and 2 END"),
            "edited old block": (old.replace(body, body + b"Edited by the user.\n"), "marked block was edited"),
        }
        for name, (data, evidence) in cases.items():
            with self.subTest(case=name):
                soul.write_bytes(data)
                self.assertEqual(self.state(), [setup.CONFLICT])
                self.assertIn(evidence, self.detect("atlas")[0]["evidence"])
                self.assertIsNone(self.apply()["backup"])
                self.assertEqual(soul.read_bytes(), data)
        self.assertEqual([(c["id"], c["state"]) for c in self.detect("nobody")], [("orca-head-of-engineering", setup.CONFLICT)])
        self.assertIn("no bot named nobody; bots: Atlas", self.detect("nobody")[0]["evidence"])
        self.bot("Ghost", None)
        self.assertEqual(self.state("ghost"), [setup.CONFLICT])  # no SOUL.md: nothing is created
        self.assertFalse((self.env.home / ".orca" / "bots" / "ghost" / "SOUL.md").exists())
        soul = self.bot("Atlas", b"Me.\n")
        original = setup.is_link
        with mock.patch.object(setup, "is_link", side_effect=lambda p: Path(p) == soul.parent or original(p)):
            self.assertEqual(self.state(), [setup.CONFLICT])  # linked bot folder

    def test_choice_none_and_no_choice(self):
        self.assertEqual(self.detect()[0]["evidence"], "no Orca bots")
        self.assertEqual(self.state(None), [setup.UNAVAILABLE])
        self.bot("Atlas", b"Me.\n")
        self.bot("Nova", b"Nova.\n")
        comp = self.detect()[0]
        self.assertEqual((comp["id"], comp["state"]), ("orca-head-of-engineering", setup.MANUAL))
        self.assertIn("--orca-bot <name> (bots: Atlas, Nova), or --orca-bot none", comp["evidence"])
        for choice in ("none", "None"):
            comp = self.detect(choice)[0]
            self.assertEqual((comp["state"], comp["evidence"]),
                             (setup.UNAVAILABLE, "skipped by the member's choice (--orca-bot none)"))
        self.assertIsNone(self.apply("none")["backup"])
        with mock.patch.object(setup, "find_tool", return_value=None):
            self.assertEqual(setup.detect_companion(self.env, {"orca": None}, {}, "atlas")[0]["state"], setup.UNAVAILABLE)

    def test_rollback_keeps_later_edits_elsewhere_and_refuses_an_edited_block(self):
        soul = self.bot("Atlas", b"Intro.\n")
        done = self.apply()
        installed = soul.read_bytes()
        soul.write_bytes(b"Edited intro.\n" + installed + b"Later notes.\n")
        results = setup.rollback(self.env, done["backup"])
        self.assertIn({"path": str(soul), "result": "RESTORED"}, results)
        self.assertEqual(soul.read_bytes(), b"Edited intro.\nIntro.\nLater notes.\n")

        soul.write_bytes(b"Intro.\n")
        done = self.apply()
        installed = soul.read_bytes()
        edited = installed.replace(setup.COMPANION_END.encode(), b"My own line.\n" + setup.COMPANION_END.encode())
        soul.write_bytes(edited)
        results = setup.rollback(self.env, done["backup"])
        self.assertEqual([r["result"] for r in results if r["path"] == str(soul)], ["SKIPPED"])
        self.assertEqual(soul.read_bytes(), edited)  # nothing was changed anywhere
        self.assertFalse(setup.pending_path(self.env).exists())
        soul.write_bytes(b"Intro.\n")  # put back by hand: the rollback then finds it done
        results = setup.rollback(self.env, done["backup"])
        self.assertIn({"path": str(soul), "result": "ALREADY"}, results)
        self.assertFalse(setup.open_backups(self.env))

    def test_apply_refuses_a_file_changed_since_diagnosis(self):
        soul = self.bot("Atlas", b"Me.\n")
        report = {"facts": {"source_head": "test"}, "_pkgs": None, "components": self.detect("atlas")}
        soul.write_bytes(b"Me, edited.\n")
        with self.assertRaisesRegex(setup.SetupError, "changed since diagnosis"):
            setup.apply(self.env, report, allow_repoint=False)
        self.assertEqual(soul.read_bytes(), b"Me, edited.\n")
        setup.rollback(self.env, None)  # the interrupted apply wrote nothing in SOUL.md
        self.assertEqual(soul.read_bytes(), b"Me, edited.\n")

    def test_root_scans_bot_folders_by_their_bot_json(self):
        soul = self.bot("Alpha", b"A.\n", folder="f1")
        (self.env.home / ".orca" / "bots" / "broken").mkdir()  # no bot.json: not a bot
        comps = self.detect("alpha")
        self.assertEqual([(c["id"], c["path"]) for c in comps], [("orca-head-of-engineering:f1", str(soul))])

    def test_cli_bots_map_to_folders_only_by_bot_json_id(self):
        atlas = self.bot("Atlas", b"P.\n", folder="custom-dir", bot_id="abc")
        nova = self.bot("Nova", b"N.\n", bot_id="another-id")  # folder named like the bot, but another bot's id
        loose = self.env.home / ".orca" / "bots" / "vega" / "SOUL.md"  # a folder without bot.json
        loose.parent.mkdir(parents=True)
        loose.write_bytes(b"V.\n")
        self.env.root = None  # the real machine: Orca's CLI lists the bots
        listing = {"id": "1", "ok": True, "result": {"bots": [{"id": "abc", "name": "Atlas", "agent": "claude"},
                                                              {"id": "zzz", "name": "Nova"}, {"id": "v", "name": "Vega"}],
                                                     "unreachable": []}}
        untouched, souls = self.others(), (nova.read_bytes(), loose.read_bytes())
        with mock.patch.object(setup, "run", return_value=(0, json.dumps(listing, indent=2), "")) as cli:
            self.assertEqual(self.detect("atlas")[0]["path"], str(atlas))
            for name in ("nova", "vega"):  # never the folder named after it: fail closed, nothing to write
                comp = self.detect(name)[0]
                self.assertEqual((comp["id"], comp["state"], comp["actions"]), ("orca-head-of-engineering", setup.CONFLICT, []))
                self.assertIn("no bot folders have a bot.json with its id", comp["evidence"])
            self.assertIsNone(self.apply("nova")["backup"])
            self.assertIn("not usable (no single bot folder whose bot.json has its id): Nova, Vega",
                          self.detect()[0]["evidence"])
        self.assertEqual(cli.call_args[0][0], ["orca", "bot", "list", "--json"])
        self.assertEqual((self.others(), (nova.read_bytes(), loose.read_bytes())), (untouched, souls))

    def test_writes_need_one_unambiguous_explicit_bot(self):
        old = self.marked("0.9.299")
        for name in ("Atlas", "Nova"):
            self.bot(name, old)
        comps = self.detect()  # without a choice: inspected, never written
        self.assertEqual([(c["id"], c["state"], c["actions"]) for c in comps],
                         [("orca-head-of-engineering:atlas", setup.MANUAL, []), ("orca-head-of-engineering:nova", setup.MANUAL, [])])
        self.assertIn("run install with --orca-bot Atlas to update it", comps[0]["evidence"])
        self.assertIsNone(self.apply(None)["backup"])
        self.assertEqual(self.apply("nova")["applied"], ["orca-head-of-engineering:nova"])
        self.assertEqual([c["state"] for c in self.detect()], [setup.MANUAL, setup.PASS])
        # Two bots named alike in any case, or one id in two folders: ambiguous, nothing written.
        self.bot("ATLAS", b"Twin.\n", folder="atlas-2", bot_id="id-twin")
        comp = self.detect("atlas")[0]
        self.assertEqual((comp["state"], comp["actions"]), (setup.CONFLICT, []))
        self.assertIn("ambiguous: 2 bots are named atlas", comp["evidence"])
        self.bot("Vega", b"V.\n", bot_id="shared")
        self.bot("Vega copy", b"V2.\n", folder="vega-copy", bot_id="shared")
        comp = self.detect("vega")[0]
        self.assertEqual(comp["state"], setup.CONFLICT)
        self.assertIn("2 bot folders have a bot.json with its id shared (ambiguous)", comp["evidence"])
        upper = self.env.home / ".orca" / "bots" / "Sirius"
        upper.mkdir()
        if not (self.env.home / ".orca" / "bots" / "sirius").exists():  # a case-sensitive file system
            self.bot("Sirius", b"S.\n", bot_id="s1")
            (upper / "bot.json").write_text(json.dumps({"id": "s2", "name": "Sirius II"}), encoding="utf-8")
            comp = self.detect("sirius")[0]
            self.assertEqual(comp["state"], setup.CONFLICT)
            self.assertIn("differ only in case", comp["evidence"])

    def test_marker_lines_count_only_as_whole_lines_in_plan_and_rollback(self):
        soul = self.bot("Atlas", self.block.encode())
        done = self.apply()
        installed = soul.read_bytes()
        for edited in (b"Additional text " + installed,  # BEGIN line prefixed: an edited marker
                       installed.replace(setup.COMPANION_END.encode(), setup.COMPANION_END.encode() + b" (mine)")):
            with self.subTest(edited=edited[:20]):
                soul.write_bytes(edited)
                self.assertEqual(self.state(), [setup.CONFLICT])
                results = setup.rollback(self.env, done["backup"])
                self.assertEqual([r["result"] for r in results if r["path"] == str(soul)], ["SKIPPED"])
                self.assertEqual(soul.read_bytes(), edited)
        soul.write_bytes(installed)
        setup.rollback(self.env, done["backup"])
        self.assertEqual(soul.read_bytes(), self.block.encode())

    def test_rollback_keeps_a_later_note_on_its_own_line(self):
        soul = self.bot("Atlas", b"Original without newline")
        done = self.apply()
        soul.write_bytes(soul.read_bytes() + b"New notes\n")
        self.assertIn({"path": str(soul), "result": "RESTORED"}, setup.rollback(self.env, done["backup"]))
        self.assertEqual(soul.read_bytes(), b"Original without newline\nNew notes\n")
        self.roundtrip(b"Original without newline", b"Original without newline\n\n" + self.marked())  # no later text

    def test_marked_block_plus_another_companion_section_is_a_conflict(self):
        for extra in (self.block.encode(), b"## AIWS Head of Engineering\n\nMy own notes.\n"):
            with self.subTest(extra=extra[:40]):
                soul = self.bot("Atlas", self.marked() + b"\n" + extra)
                comp = self.detect("atlas")[0]
                self.assertEqual(comp["state"], setup.CONFLICT)
                self.assertIn("a second '## AIWS Head of Engineering' section outside the markers", comp["evidence"])
                self.assertIsNone(self.apply()["backup"])
                self.assertEqual(soul.read_bytes(), self.marked() + b"\n" + extra)

    def concurrent_edit(self, soul):
        """Append to SOUL.md right after setup staged its new bytes (copymode runs between staging and the replace)."""
        real, done = shutil.copymode, []

        def edit_then_copy(src, dst, *args, **kwargs):
            if Path(src) == soul and not done:
                done.append(soul.write_bytes(soul.read_bytes() + b"Concurrent edit\n"))
            return real(src, dst, *args, **kwargs)
        return mock.patch.object(setup.shutil, "copymode", side_effect=edit_then_copy)

    def test_an_edit_while_setup_writes_is_never_lost(self):
        soul = self.bot("Atlas", b"Me.\n")
        with self.concurrent_edit(soul), self.assertRaisesRegex(setup.SetupError, "changed during write"):
            self.apply()
        self.assertEqual(soul.read_bytes(), b"Me.\nConcurrent edit\n")
        self.assertEqual([p.name for p in soul.parent.iterdir() if p.name.startswith(".SOUL.md.")], [])  # staged: gone
        results = setup.rollback(self.env, None)  # recovery: nothing was written in SOUL.md
        self.assertFalse(setup.pending_path(self.env).exists())
        self.assertEqual(soul.read_bytes(), b"Me.\nConcurrent edit\n")
        self.assertFalse(any(r["result"] in ("FAILED", "SKIPPED") for r in results))

        soul.write_bytes(b"Me.\n")
        done = self.apply()
        with self.concurrent_edit(soul):
            results = setup.rollback(self.env, done["backup"])
        self.assertTrue(any(r["result"] == "FAILED" and "changed during write" in r.get("reason", "") for r in results))
        self.assertIn(b"Concurrent edit\n", soul.read_bytes())
        self.assertIn(setup.COMPANION_END.encode(), soul.read_bytes())  # not replaced
        setup.rollback(self.env, done["backup"])  # retry: the block goes, the edit stays
        self.assertEqual(soul.read_bytes(), b"Me.\nConcurrent edit\n")
        self.assertFalse(setup.pending_path(self.env).exists())

    def test_the_bot_must_still_be_the_one_diagnosed(self):
        nova = json.dumps({"id": "id-Nova", "name": "Nova"}).encode()
        for name, change in (("another identity", lambda folder: (folder / "bot.json").write_bytes(nova)),
                             ("same id, other bot.json", lambda folder: (folder / "bot.json").write_bytes(
                                 json.dumps({"id": "id-Atlas", "name": "Atlas", "agent": "codex"}).encode())),
                             ("its id in a second folder", lambda folder: self.bot("Atlas copy", b"C.\n", "copy",
                                                                                   "id-Atlas"))):
            with self.subTest(case=name):
                soul = self.bot("Atlas", b"Template bytes\n")
                shutil.rmtree(soul.parent.parent / "copy", ignore_errors=True)
                report = {"facts": {"source_head": "test"}, "_pkgs": None, "components": self.detect("atlas")}
                change(soul.parent)  # SOUL.md itself is byte-identical
                with self.assertRaisesRegex(setup.SetupError, "bot changed since diagnosis"):
                    setup.apply(self.env, report, allow_repoint=False)
                self.assertEqual(soul.read_bytes(), b"Template bytes\n")
                setup.rollback(self.env, None)
                self.assertFalse(setup.pending_path(self.env).exists())
        # Also checked in the instant before the replace (after the new bytes are staged).
        soul = self.bot("Atlas", b"Template bytes\n")
        shutil.rmtree(soul.parent.parent / "copy", ignore_errors=True)
        real = shutil.copymode

        def swap_then_copy(src, dst, *args, **kwargs):
            if Path(src) == soul:
                (soul.parent / "bot.json").write_bytes(nova)
            return real(src, dst, *args, **kwargs)
        with mock.patch.object(setup.shutil, "copymode", side_effect=swap_then_copy), \
                self.assertRaisesRegex(setup.SetupError, "bot changed since diagnosis"):
            self.apply()
        self.assertEqual(soul.read_bytes(), b"Template bytes\n")
        setup.rollback(self.env, None)

    def test_rollback_with_an_edited_separator_keeps_the_original_ending(self):
        for original in (b"Original\n", b"Original", b"Original\r\n"):
            nl = b"\r\n" if b"\r\n" in original else b"\n"
            for later in (b"", b"Later note" + nl):
                with self.subTest(original=original, later=later):
                    soul = self.bot("Atlas", original)
                    done = self.apply()
                    begin = setup.COMPANION_BEGIN.format(self.version).encode()
                    installed = soul.read_bytes()
                    edited = installed.replace(nl + nl + begin, nl + begin)  # the blank line before BEGIN removed
                    self.assertNotEqual(edited, installed)
                    soul.write_bytes(edited + later)
                    self.assertIn({"path": str(soul), "result": "RESTORED"}, setup.rollback(self.env, done["backup"]))
                    expected = original + (later if original.endswith(nl) or not later else nl + later)
                    self.assertEqual(soul.read_bytes(), expected)  # original ending kept, nothing else taken

    def test_two_unmarked_companion_sections_are_a_conflict_before_any_write(self):
        other = "## AIWS Head of Engineering\n\nAn earlier custom section.\n"
        for text in (self.block + "\n" + other, other + "\n" + self.block):
            with self.subTest(first=text[:40]):
                soul = self.bot("Atlas", text.encode())
                comp = self.detect("atlas")[0]
                self.assertEqual((comp["state"], comp["actions"]), (setup.CONFLICT, []))
                self.assertIn("another '## AIWS Head of Engineering' section besides the official block",
                              comp["evidence"])
                self.assertIsNone(self.apply()["backup"])
                self.assertEqual(soul.read_bytes(), text.encode())

    def test_interrupted_block_rollback_resumes(self):
        soul = self.bot("Atlas", b"Original\n")
        done = self.apply()
        soul.write_bytes(soul.read_bytes() + b"Before rollback edit\n")
        real = setup.write_atomic

        def replace_then_stop(path, data, **kwargs):
            real(path, data, **kwargs)
            if Path(path) == soul:
                raise OSError("simulated interruption right after the replace")
        with mock.patch.object(setup, "write_atomic", side_effect=replace_then_stop):
            self.assertTrue(any(r["result"] == "FAILED" for r in setup.rollback(self.env, done["backup"])))
        self.assertTrue(setup.pending_path(self.env).exists())
        results = setup.rollback(self.env, done["backup"])
        self.assertIn({"path": str(soul), "result": "ALREADY"}, results)
        self.assertFalse(setup.pending_path(self.env).exists() or setup.open_backups(self.env))
        self.assertEqual(soul.read_bytes(), b"Original\nBefore rollback edit\n")

    def test_failing_bot_list_falls_back_to_the_bot_folders(self):
        """Orca's runtime not running (or an unexpected answer): the bots are read from their folders, and the
        evidence says so; UNKNOWN only when no folder has a usable bot.json either."""
        soul = self.bot("Atlas", b"P.\n", folder="custom-dir", bot_id="abc")
        self.env.root = None
        for output, why in (((1, "", "Error: Orca runtime is not running"), "Error: Orca runtime is not running"),
                            ((0, '{"ok": false}', ""), "unexpected answer (KeyError: 'result')")):
            with self.subTest(why=why), mock.patch.object(setup, "run", return_value=output):
                comp = self.detect("atlas")[0]
                self.assertEqual((comp["id"], comp["state"], comp["path"]), ("orca-head-of-engineering:custom-dir", setup.MISSING, str(soul)))
                self.assertTrue(comp["evidence"].endswith(f"; orca bot list failed: {why}; bots read from their folders"))
                self.assertEqual(self.detect()[0]["state"], setup.MANUAL)  # no choice: still asks, from the folders
        shutil.rmtree(soul.parent)
        with mock.patch.object(setup, "run", return_value=(1, "", "Error: Orca runtime is not running")):
            comp = self.detect("atlas")[0]
        self.assertEqual(comp["state"], setup.UNKNOWN)
        self.assertIn("orca bot list failed: Error: Orca runtime is not running; no bot folder", comp["evidence"])


class ProjectInitTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.repo = Path(self.temp.name) / "my-repo"
        (self.repo / ".git").mkdir(parents=True)

    def tearDown(self):
        self.temp.cleanup()

    def test_init_is_idempotent_and_never_overwrites(self):
        actions = setup.init_project(self.repo)
        self.assertEqual(len(actions), 4)
        context = (self.repo / "project" / "context.md").read_text(encoding="utf-8")
        self.assertIn("active_plan: none", context)
        self.assertNotIn("\r", context)
        self.assertTrue((self.repo / "project" / "plans" / ".gitkeep").is_file())
        self.assertEqual(setup.init_project(self.repo), ["already initialized; nothing changed"])
        (self.repo / "project" / "context.md").write_text("# Mine\nactive_plan: none\n", encoding="utf-8")
        (self.repo / "project" / "plans" / ".gitkeep").unlink()
        (self.repo / "project" / "plans" / "m.md").write_text("status: completed\n", encoding="utf-8")
        self.assertEqual(setup.init_project(self.repo), ["already initialized; nothing changed"])
        self.assertEqual((self.repo / "project" / "context.md").read_text(encoding="utf-8"), "# Mine\nactive_plan: none\n")
        self.assertFalse((self.repo / "project" / "plans" / ".gitkeep").exists())

    def test_init_refuses_non_repository_and_file_in_place(self):
        with self.assertRaises(setup.SetupError):
            setup.init_project(Path(self.temp.name))
        (self.repo / "project").write_text("not a dir", encoding="utf-8")
        with self.assertRaises(setup.SetupError):
            setup.init_project(self.repo)

    def test_init_then_check_passes(self):
        setup.init_project(self.repo)
        code, text = setup.project_check(self.repo)
        self.assertEqual(code, 0, text)
        self.assertIn("PASS", text)


class PackagesTest(unittest.TestCase):
    def test_packages_are_built_outside_the_checkout(self):
        pkgs = setup.Packages()
        try:
            self.assertFalse(pkgs.temp.resolve().is_relative_to(setup.REPO.resolve()))
            self.assertEqual(set(pkgs.zips), {"claude", "codex"})
            for name in setup.SKILLS:
                self.assertEqual(pkgs.skill_tree(name), setup.tree(setup.REPO / "skills" / name))
            catalog = json.loads((pkgs.codex / ".agents" / "plugins" / "marketplace.json").read_text(encoding="utf-8"))
            self.assertEqual(catalog["plugins"][0]["source"]["path"], "./aiws")
        finally:
            pkgs.close()


if __name__ == "__main__":
    unittest.main()

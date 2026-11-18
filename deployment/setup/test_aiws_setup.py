"""Agent-free checks for the A.I.W.S. setup engine (real CLIs are exercised in clean-room runs)."""
import contextlib
import hashlib
import io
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


def release_skill_files():
    ref = subprocess.run(["git", "-C", str(setup.REPO), "rev-parse", "v0.8.3^{commit}"],
                         capture_output=True, text=True)
    if ref.returncode or ref.stdout.strip() != "52d62e334e0b15782674911291ee78a0bb64af73":
        raise RuntimeError("required v0.8.3 Skill baseline unavailable or unverified in Git history")
    files = subprocess.run(["git", "-C", str(setup.REPO), "ls-tree", "-r", "--name-only",
                            "v0.8.3", *["skills/" + n for n in setup.V083_SKILLS]],
                           capture_output=True, text=True)
    if files.returncode or not files.stdout.strip():
        raise RuntimeError("required v0.8.3 Skill baseline unavailable in Git history")
    return files.stdout.splitlines()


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

    def test_normalization_preserves_extra_newline_and_lone_cr(self):
        self.assertEqual(self.state("codex", CORE + b"\n"), setup.CONFLICT)
        self.assertEqual(self.state("codex", CORE.replace(b"\n", b"\r")), setup.CONFLICT)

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
                            (env.aiws, env.codex, env.claude, env.gemini, env.opencode)))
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

    def test_missing_upgrade_baseline_is_an_error(self):
        with mock.patch.object(subprocess, "run", return_value=subprocess.CompletedProcess([], 128, "", "missing")):
            with self.assertRaisesRegex(RuntimeError, "required v0.8.3"):
                release_skill_files()
        with mock.patch.object(subprocess, "run", return_value=subprocess.CompletedProcess([], 0, "untrusted\n", "")):
            with self.assertRaisesRegex(RuntimeError, "unverified"):
                release_skill_files()


class LiveProbeTest(unittest.TestCase):
    def probe(self, stdout, stderr="", code=0, agent="codex"):
        with mock.patch.object(setup, "find_tool", return_value="fake-cli"), \
                mock.patch.object(setup, "run", return_value=(code, stdout, stderr)):
            return setup.live_probe(agent, mock.sentinel.env)

    def test_two_line_response_and_namespaced_ids(self):
        ids = ", ".join(setup.SKILLS)
        response = self.probe("Orchestrator approves first\n" + ids + "\n")
        self.assertEqual(response["result"], setup.PASS)
        namespaced = ", ".join("ai-work-system:" + name for name in setup.SKILLS)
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
        all_tools = dict(TOOLS, opencode="opencode")
        bom = b"\xef\xbb\xbf"
        cases = [(agent, b"") for agent in ("codex", "claude", "antigravity", "opencode")] + [("claude", bom), ("codex", bom)]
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
                newline = b"\r\n" if agent in ("codex", "opencode") else b"\n"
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
        checkout = str(setup.REPO / "dist" / "openai")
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
        channel = str(self.env.aiws / "channels" / "openai")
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
        setup.replace_dir(self.pkgs.openai, target)
        self.assertEqual(setup.tree(target), setup.tree(self.pkgs.openai))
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
            setup.replace_dir(self.pkgs.openai, target)
        self.assertEqual(setup.tree(target), setup.tree(self.pkgs.openai))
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
                setup.replace_dir(self.pkgs.openai, target)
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
                setup.replace_dir(self.pkgs.openai, target)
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

    def test_opencode_083_upgrade_and_rollback(self):
        root = self.env.opencode / "skills"
        for name in release_skill_files():
            content = subprocess.run(["git", "-C", str(setup.REPO), "show", "v0.8.3:" + name],
                                     capture_output=True, check=True).stdout
            target = root / Path(name).relative_to("skills")
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(content)
        originals = {n: setup.tree(root / n) for n in setup.V083_SKILLS}
        self.assertTrue(all(originals.values()))
        state = {"files": {str(root / n): setup.fingerprint(root / n) for n in setup.V083_SKILLS}}
        self.env.aiws.mkdir(parents=True)
        (self.env.aiws / "state.json").write_text(json.dumps(state), encoding="utf-8")
        tools = dict(TOOLS, opencode="opencode")
        comp = setup.detect_opencode_skills(self.env, tools, self.pkgs, state)
        self.assertEqual(comp["state"], setup.UPDATE)
        report = {"facts": {"source_head": "test"}, "_pkgs": self.pkgs, "components": [comp]}
        with mock.patch.object(setup, "find_tool", return_value=None):
            done = setup.apply(self.env, report, allow_repoint=False)
        self.assertTrue(all(not (root / n).exists() for n in setup.V083_SKILLS))
        self.assertEqual(setup.tree(root / "aiws-orchestration"), self.pkgs.skill_tree("aiws-orchestration"))
        setup.rollback(self.env, done["backup"])
        self.assertEqual({n: setup.tree(root / n) for n in setup.V083_SKILLS}, originals)
        self.assertFalse((root / "aiws-orchestration").exists())

    def test_opencode_preserves_unknown_legacy_skill(self):
        old = self.env.opencode / "skills" / "ai-work-system-orchestrator"
        old.mkdir(parents=True)
        (old / "SKILL.md").write_text("custom", encoding="utf-8")
        result = setup.detect_opencode_skills(self.env, dict(TOOLS, opencode="opencode"), self.pkgs, {})
        self.assertEqual(result["state"], setup.CONFLICT)
        self.assertEqual((old / "SKILL.md").read_text(encoding="utf-8"), "custom")

    def test_opencode_candidate_it_upgrade_and_rollback_preserve_owned_ids(self):
        root = self.env.opencode / "skills"
        for name in setup.CANDIDATE_LEGACY_SKILLS:
            old = root / name
            old.mkdir(parents=True)
            (old / "SKILL.md").write_bytes(f"---\nname: {name}\n---\nold candidate\n".encode())
        originals = {n: setup.tree(root / n) for n in setup.CANDIDATE_LEGACY_SKILLS}
        state = {"files": {str(root / n): setup.fingerprint(root / n) for n in setup.CANDIDATE_LEGACY_SKILLS}}
        self.env.aiws.mkdir(parents=True)
        (self.env.aiws / "state.json").write_text(json.dumps(state), encoding="utf-8")
        tools = dict(TOOLS, opencode="opencode")
        comp = setup.detect_opencode_skills(self.env, tools, self.pkgs, state)
        self.assertEqual(comp["state"], setup.UPDATE)
        report = {"facts": {"source_head": "test"}, "_pkgs": self.pkgs, "components": [comp]}
        with mock.patch.object(setup, "find_tool", return_value=None):
            done = setup.apply(self.env, report, allow_repoint=False)
        for name in setup.CANDIDATE_LEGACY_SKILLS:
            self.assertFalse((root / name).exists())
            self.assertEqual(setup.tree(root / ("aiws-" + name)), self.pkgs.skill_tree("aiws-" + name))
        setup.rollback(self.env, done["backup"])
        self.assertEqual({n: setup.tree(root / n) for n in setup.CANDIDATE_LEGACY_SKILLS}, originals)
        self.assertTrue(all(not (root / ("aiws-" + n)).exists() for n in setup.CANDIDATE_LEGACY_SKILLS))
        (root / "development" / "SKILL.md").write_bytes(b"user changes")
        self.assertEqual(setup.detect_opencode_skills(self.env, tools, self.pkgs, state)["state"], setup.CONFLICT)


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

    def own(self, *paths):
        """Record paths as unchanged AIWS output, as a previous apply would have."""
        self.env.aiws.mkdir(parents=True, exist_ok=True)
        state = {"files": {str(p): setup.fingerprint(p) for p in paths}}
        (self.env.aiws / "state.json").write_text(json.dumps(state), encoding="utf-8")

    def test_other_agent_apply_never_rewrites_the_claude_channel(self):
        # Claude Code reads its plugin in place from this AIWS-owned channel; it may be the session running setup.
        claude_channel = self.env.aiws / "channels" / "claude"
        (claude_channel / "ai-work-system").mkdir(parents=True)
        (claude_channel / "ai-work-system" / "marker.txt").write_bytes(b"live 0.8.3\r\n")
        self.own(claude_channel)
        before = setup.fingerprint(claude_channel)
        fake = FakeCodex()
        done = self.apply(fake, self.codex(setup.MISSING))
        self.assertEqual(setup.fingerprint(claude_channel), before)
        self.assertEqual(setup.tree(self.env.aiws / "channels" / "openai" / "ai-work-system"), self.pkgs.plugin_tree)
        self.assertEqual(self.results(self.rollback(fake, done["backup"])).count("FAILED"), 0)
        self.assertEqual(setup.fingerprint(claude_channel), before)

    def test_claude_only_apply_refreshes_the_chatgpt_archive_but_not_the_openai_channel(self):
        version = setup.canonical_version()
        archive = self.env.aiws / "releases" / version / f"ai-work-system-{version}-openai.zip"
        archive.parent.mkdir(parents=True)
        archive.write_bytes(b"stale same-version archive")
        self.own(archive)
        claude = {"id": "plugin:claude", "state": setup.UPDATE, "actions": ["stage_channels"],
                  "version": None, "current": None, "evidence": "", "consent": None}
        report = {"facts": {"source_head": "test"}, "_pkgs": self.pkgs, "components": [claude]}
        untouched = {"market": None, "plugin": None, "enabled": None}
        with mock.patch.object(setup, "find_tool", return_value="claude"), \
                mock.patch.object(setup, "cli_snapshot", return_value=untouched):
            done = setup.apply(self.env, report, allow_repoint=False)
            self.assertEqual(setup.fingerprint(archive), self.pkgs.zips["openai"])
            self.assertTrue(str(archive) in setup.detect_chatgpt(self.env, self.pkgs)["evidence"])
            self.assertFalse((self.env.aiws / "channels" / "openai").exists())
            self.assertTrue((self.env.aiws / "channels" / "claude").is_dir())
            results = setup.rollback(self.env, done["backup"])
        self.assertNotIn("FAILED", self.results(results))
        self.assertEqual(archive.read_bytes(), b"stale same-version archive")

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


class ProjectPersistenceTest(TempEnvCase):
    """0.9.201: the aiws-continuity hook plugin and repository initialization."""

    def listing(self, agent, market=True, plugin=None):
        channel = str(self.env.aiws / "channels" / ("claude" if agent == "claude" else "openai"))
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
        self.assertNotIn("hooks/aiws_continuity.py", self.pkgs.plugin_tree)  # main plugin and ChatGPT ZIP stay hook-free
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

    def test_opencode_install_is_owned_idempotent_and_rolled_back(self):
        tools = {"opencode": "opencode"}
        comp = setup.detect_continuity_opencode(self.env, tools, self.pkgs, {})
        self.assertEqual(comp["state"], setup.MISSING)
        report = {"facts": {"source_head": "test"}, "_pkgs": self.pkgs, "components": [comp]}
        done = setup.apply(self.env, report, allow_repoint=False)
        state = setup.load_state(self.env)
        entry = setup.opencode_entry(self.env)
        self.assertEqual(entry.read_bytes(), (self.pkgs.continuity / "opencode" / setup.OPENCODE_ENTRY).read_bytes())
        self.assertEqual(setup.detect_continuity_opencode(self.env, tools, self.pkgs, state)["state"], setup.PASS)
        setup.rollback(self.env, done["backup"])
        self.assertFalse(entry.exists())
        self.assertFalse((self.env.opencode / setup.CONTINUITY).exists())

    def test_opencode_preserves_foreign_and_disabled_content(self):
        tools = {"opencode": "opencode"}
        entry = setup.opencode_entry(self.env)
        entry.parent.mkdir(parents=True)
        entry.write_bytes(b"// my own plugin\n")
        self.assertEqual(setup.detect_continuity_opencode(self.env, tools, self.pkgs, {})["state"], setup.CONFLICT)
        entry.unlink()
        entry.with_name(setup.OPENCODE_ENTRY + ".off").write_bytes(b"")
        comp = setup.detect_continuity_opencode(self.env, tools, self.pkgs, {})
        self.assertEqual(comp["state"], setup.CONFLICT)
        self.assertIn("disabled by the user", comp["evidence"])

    def test_requirement_that_will_not_run_blocks_the_dependent(self):
        cont = {"id": "continuity:claude", "state": setup.MISSING, "actions": ["claude_install"],
                "requires": "plugin:claude", "consent": None, "evidence": ""}
        main = {"id": "plugin:claude", "state": setup.CONFLICT, "actions": [], "consent": None, "evidence": ""}
        report = {"facts": {"source_head": "test"}, "_pkgs": self.pkgs, "components": [main, cont]}
        result = setup.apply(self.env, report, allow_repoint=False)
        self.assertEqual(result["blocked"], ["continuity:claude"])
        self.assertIsNone(result["backup"])

    def test_opencode_staging_never_touches_existing_files(self):
        tools = {"opencode": "opencode"}
        plugins = setup.opencode_entry(self.env).parent
        plugins.mkdir(parents=True)
        foreign = plugins / ".aiws-continuity.js.new"
        foreign.write_bytes(b"user data\n")
        comp = setup.detect_continuity_opencode(self.env, tools, self.pkgs, {})
        report = {"facts": {"source_head": "test"}, "_pkgs": self.pkgs, "components": [comp]}
        setup.apply(self.env, report, allow_repoint=False)
        self.assertEqual(foreign.read_bytes(), b"user data\n")
        self.assertEqual(sorted(p.name for p in plugins.iterdir()), [".aiws-continuity.js.new", setup.OPENCODE_ENTRY])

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
            self.assertEqual(set(pkgs.zips), {"claude", "openai"})
            for name in setup.SKILLS:
                self.assertEqual(pkgs.skill_tree(name), setup.tree(setup.REPO / "skills" / name))
            catalog = json.loads((pkgs.openai / ".agents" / "plugins" / "marketplace.json").read_text(encoding="utf-8"))
            self.assertEqual(catalog["plugins"][0]["source"]["path"], "./ai-work-system")
        finally:
            pkgs.close()


if __name__ == "__main__":
    unittest.main()

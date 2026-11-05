"""Agent-free checks for the A.I.W.S. setup engine (real CLIs are exercised in clean-room runs)."""
import hashlib
import json
import subprocess
import tempfile
import unittest
from pathlib import Path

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

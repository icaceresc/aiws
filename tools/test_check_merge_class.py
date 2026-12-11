"""Unit tests for the proposed merge-class gate (`tools/check_merge_class.py`)."""
from __future__ import annotations

import contextlib
import io
import subprocess
import tempfile
import unittest
from pathlib import Path

import check_merge_class

SCRATCH = Path(__file__).resolve().parents[1] / "scratch"


class ClassifyPathTests(unittest.TestCase):
    def test_human_only_paths(self):
        samples = [
            ".github/workflows/aiews-checks.yml",
            ".github/CODEOWNERS",
            "deployment/setup/aiews_setup.py",
            "deployment/windows/bootstrap.ps1",
            "deployment/continuity/aiews-continuity/hooks/aiews_guard.py",
            "deployment/continuity/aiews-continuity/hooks/aiews_hook.py",
            "deployment/evidence-loop/aiews_verify/verify.py",
            "tools/check_all.py",
            "tools/check_private_terms.py",
            "tools/check_merge_class.py",
            "tools/build_claude_plugin.py",
            "tools/retain_previous_plugins.py",
            "tools/verify_plugin_packages.py",
            "worker/aiews-worker.md",
            "worker/core_fingerprints.json",
            "AGENTS.md",
            "CLAUDE.md",
            "INSTALL.md",
            "distribution/plugin.json",
            ".gitignore",
            ".gitattributes",
            "LICENSE",
            "local.example/private-terms.txt",
            "docs/auto-merge-policy.md",
        ]
        for path in samples:
            with self.subTest(path=path):
                cls, _, explicit = check_merge_class.classify_path(path)
                self.assertEqual(cls, "human-only")
                self.assertTrue(explicit)

    def test_safe_paths(self):
        samples = [
            "README.md",
            "README.es.md",
            "CHANGELOG.md",
            "docs/hero-dark.svg",
            "docs/flags/gb.svg",
            "assets/logo.png",
            "evals/README.md",
            "evals/aiws-09501/test_check_routing.py",
            "tools/measure_overhead.py",
            "tools/token_meter.py",
            "tools/test_check_links.py",
            "skills/aiews-orchestration/SKILL.md",
            "integrations/orca/README.md",
            "project/context.md",
            "project/plans/jp-aiws-half.md",
        ]
        for path in samples:
            with self.subTest(path=path):
                cls, _, explicit = check_merge_class.classify_path(path)
                self.assertEqual(cls, "safe")
                self.assertTrue(explicit)

    def test_fail_closed_for_unlisted_and_invalid_paths(self):
        for path in (
            "secrets/prod.env",
            "new_dir/script.py",
            "tools/test_nested/evil.py",
            "README.x/evil.md",
            "",
            "../outside.md",
            "/etc/passwd",
            "docs/../.github/workflows/ci.yml",
        ):
            with self.subTest(path=path):
                cls, _, explicit = check_merge_class.classify_path(path)
                self.assertEqual(cls, "human-only")
                self.assertFalse(explicit)

    def test_windows_separators_and_dot_prefix(self):
        self.assertEqual(check_merge_class.classify_path(r".\docs\hero-dark.svg")[:2][0], "safe")
        self.assertEqual(
            check_merge_class.classify_path(r"deployment\setup\aiews_setup.py")[:2][0],
            "human-only",
        )


class GateVerdictTests(unittest.TestCase):
    def run_cli(self, *args: str, repo: Path = check_merge_class.REPO) -> tuple[int, str]:
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = check_merge_class.main(list(args), repo=repo)
        return code, out.getvalue()

    def test_safe_paths_require_approval(self):
        code, output = self.run_cli("--files", "README.md", "docs/hero-dark.svg")
        self.assertEqual(code, 1, output)
        self.assertIn("FAIL:", output)

        code, output = self.run_cli("--files", "README.md", "--cross-family-approved")
        self.assertEqual(code, 0, output)
        self.assertIn("PASS:", output)

        code, output = self.run_cli("--files", "README.md", "--human-approved")
        self.assertEqual(code, 0, output)

    def test_mixed_pr_rejects_agent_only_approval(self):
        code, output = self.run_cli(
            "--files", "README.md", ".github/workflows/aiews-checks.yml", "--cross-family-approved",
        )
        self.assertEqual(code, 1, output)
        self.assertIn("human-only", output)

        code, output = self.run_cli(
            "--files", "README.md", ".github/workflows/aiews-checks.yml", "--human-approved",
        )
        self.assertEqual(code, 0, output)

    def test_empty_change_set_fails_closed(self):
        code, summary, _ = check_merge_class.evaluate([], human_approved=True)
        self.assertEqual(code, 1)
        self.assertIn("fail closed", summary)

    def test_git_base_diff_and_missing_ref(self):
        SCRATCH.mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(prefix="tmp-merge-class-", dir=SCRATCH) as tmp:
            repo = Path(tmp)
            git = lambda *args: subprocess.run(["git", *args], cwd=repo, check=True, capture_output=True)
            git("init", "-q")
            (repo / "README.md").write_text("base\n", encoding="utf-8")
            git("add", ".")
            git("-c", "user.name=Fixture", "-c", "user.email=fixture@example.com", "commit", "-qm", "base")
            git("update-ref", "refs/remotes/origin/main", "HEAD")

            (repo / "README.md").write_text("updated\n", encoding="utf-8")
            git("add", "README.md")
            git("-c", "user.name=Fixture", "-c", "user.email=fixture@example.com", "commit", "-qm", "safe")

            code, output = self.run_cli("--base", "origin/main", "--cross-family-approved", repo=repo)
            self.assertEqual(code, 0, output)

            (repo / "AGENTS.md").write_text("changed\n", encoding="utf-8")
            git("add", "AGENTS.md")
            git("-c", "user.name=Fixture", "-c", "user.email=fixture@example.com", "commit", "-qm", "sensitive")

            code, output = self.run_cli("--base", "origin/main", "--cross-family-approved", repo=repo)
            self.assertEqual(code, 1, output)

            code, output = self.run_cli("--base", "origin/main", "--human-approved", repo=repo)
            self.assertEqual(code, 0, output)

            code, output = self.run_cli("--base", "refs/heads/does-not-exist", repo=repo)
            self.assertEqual(code, 2, output)

    def test_real_repo_audit_has_no_unlisted_paths(self):
        code, output = self.run_cli("--audit")
        self.assertEqual(code, 0, output)
        self.assertIn("0 unlisted", output)


if __name__ == "__main__":
    unittest.main()

"""Tests for tools/check_links.py using disposable Git repositories.

Run: python -B tools/test_check_links.py
"""
from __future__ import annotations

import contextlib
import io
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "tools"))
import check_links  # noqa: E402


def git(cwd: Path, *args: str) -> None:
    subprocess.run(["git", "-C", str(cwd), *args], check=True, capture_output=True)


class CheckLinksTests(unittest.TestCase):
    def setUp(self):
        scratch = REPO / "scratch"
        scratch.mkdir(exist_ok=True)
        self.tmp = Path(tempfile.mkdtemp(prefix="tmp-check-links-test-", dir=scratch))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.repo = self.tmp / "repo"
        self.repo.mkdir()
        git(self.repo, "init", "-q", "-b", "main")
        git(self.repo, "config", "user.name", "Test")
        git(self.repo, "config", "user.email", "test@example.invalid")

    def commit(self, rel_path: str, text: str) -> None:
        target = self.repo / rel_path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")
        git(self.repo, "add", rel_path)
        git(self.repo, "commit", "-q", "-m", f"update {rel_path}")

    def run_check(self, *extra: str) -> tuple[int, str]:
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = check_links.main(["--repo", str(self.repo), *extra])
        return code, out.getvalue()

    def test_known_missing_list_is_explicit_and_exact(self):
        self.commit("a.md", "See [raw](raw.json) and [other](other.json).\n")
        self.commit("b.md", "See [raw](raw.json).\n")
        original = check_links.KNOWN_MISSING
        check_links.KNOWN_MISSING = {"a.md": ("raw.json",)}
        self.addCleanup(setattr, check_links, "KNOWN_MISSING", original)
        code, out = self.run_check("--all")
        self.assertEqual(code, 1)
        self.assertNotIn("a.md:1: raw.json", out)  # listed for that file and that target
        self.assertIn("a.md:1: other.json", out)  # another target in the same file still fails
        self.assertIn("b.md:1: raw.json", out)  # the same target in another file still fails
        self.assertIn("ignored 1 listed known-missing", out)

    def test_missing_file_fails(self):
        self.commit("README.md", "See [guide](missing.md).\n")
        code, out = self.run_check("--all")
        self.assertEqual(code, 1)
        self.assertIn("README.md:1: missing.md", out)

    def test_moved_file_fails(self):
        self.commit("docs/target.md", "# Target\n")
        self.commit("README.md", "See [target](docs/target.md).\n")
        git(self.repo, "mv", "docs/target.md", "docs/renamed.md")
        git(self.repo, "commit", "-q", "-m", "move target")
        code, out = self.run_check("--all")
        self.assertEqual(code, 1)
        self.assertIn("README.md:1: docs/target.md", out)

    def test_bad_anchor_fails(self):
        self.commit("target.md", "# Real Heading\n")
        self.commit("README.md", "See [section](target.md#nonexistent-heading).\n")
        code, out = self.run_check("--all")
        self.assertEqual(code, 1)
        self.assertIn("missing anchor '#nonexistent-heading'", out)

    def test_valid_relative_link_with_anchor_passes(self):
        self.commit("docs/guide.md", "# Setup & Usage\n\nDetails here.\n")
        self.commit("README.md", "Read [the guide](docs/guide.md#setup--usage).\n")
        code, out = self.run_check("--all")
        self.assertEqual(code, 0, out)
        self.assertIn("PASS", out)

    def test_code_fences_and_inline_code_are_skipped(self):
        self.commit(
            "README.md",
            "Inline `[broken](no-such-file.md)` is ignored.\n\n"
            "```markdown\n"
            "[also-broken](missing.md)\n"
            "[ref]: missing-ref.md\n"
            "```\n",
        )
        code, out = self.run_check("--all")
        self.assertEqual(code, 0, out)

    def test_external_urls_and_anchor_only_are_skipped(self):
        self.commit(
            "README.md",
            "# Top\n\n"
            "- [web](https://example.invalid/page)\n"
            "- [insecure](http://example.invalid/page)\n"
            "- [mail](mailto:user@example.invalid)\n"
            "- [local](#top)\n",
        )
        code, out = self.run_check("--all")
        self.assertEqual(code, 0, out)

    def test_changed_only_mode_skips_unchanged_broken_and_catches_changed_broken(self):
        self.commit("unchanged.md", "Old [broken](missing.md).\n")
        git(self.repo, "checkout", "-q", "-b", "feature")
        # In default changed-only mode against main, unchanged.md is not checked.
        code, out = self.run_check("--base", "main")
        self.assertEqual(code, 0, out)

        # Now change another file with a broken link: default mode must fail.
        self.commit("changed.md", "New [broken](still-missing.md).\n")
        code, out = self.run_check("--base", "main")
        self.assertEqual(code, 1)
        self.assertIn("changed.md:1: still-missing.md", out)
        self.assertNotIn("unchanged.md", out)

    def test_reference_style_percent_encoded_and_angle_brackets(self):
        self.commit("docs/my file.md", "# Hello\n")
        self.commit(
            "README.md",
            "See [encoded](docs/my%20file.md#hello) and [angled][ref].\n\n"
            "[ref]: <docs/my file.md#hello>\n",
        )
        code, out = self.run_check("--all")
        self.assertEqual(code, 0, out)

    def test_untracked_file_does_not_count_as_existing(self):
        (self.repo / "untracked.md").write_text("# Untracked\n", encoding="utf-8")
        self.commit("README.md", "See [untracked](untracked.md).\n")
        code, out = self.run_check("--all")
        self.assertEqual(code, 1)
        self.assertIn("missing in git tree", out)

    def test_exclude_glob_and_missing_base_fallback(self):
        self.commit("skip-me.md", "See [broken](missing.md).\n")
        code, out = self.run_check("--base", "nonexistent-ref", "--exclude", "skip-me.md")
        self.assertEqual(code, 0, out)
        self.assertIn("falling back", out)

    def test_balanced_parens_and_angle_brackets_in_inline_links(self):
        self.commit("docs/file_(1).md", "# One\n")
        self.commit("docs/with (space).md", "# Two\n")
        self.commit(
            "README.md",
            "See [one](docs/file_(1).md) and [two](<docs/with (space).md>) "
            "and [broken](docs/missing_(1).md).\n",
        )
        code, out = self.run_check("--all")
        self.assertEqual(code, 1, out)
        self.assertNotIn("file_(1).md", out)
        self.assertNotIn("with (space).md", out)
        self.assertIn("missing_(1).md", out)

    def test_fenced_code_inside_blockquote_is_skipped(self):
        self.commit(
            "README.md",
            "> ```markdown\n"
            "> [ignored](missing-in-quote.md)\n"
            "> ```\n",
        )
        code, out = self.run_check("--all")
        self.assertEqual(code, 0, out)

    def test_setext_heading_anchor_and_root_relative_dot_dot_pass(self):
        self.commit("docs/guide.md", "Setext Title\n============\n\nBack to [root](../).\n")
        self.commit("README.md", "See [title](docs/guide.md#setext-title).\n")
        code, out = self.run_check("--all")
        self.assertEqual(code, 0, out)

    def test_deleted_working_tree_target_with_anchor_reports_diagnostic(self):
        self.commit("target.md", "# Heading\n")
        self.commit("README.md", "See [h](target.md#heading).\n")
        (self.repo / "target.md").unlink()
        code, out = self.run_check("--all")
        self.assertEqual(code, 1)
        self.assertIn("README.md:1: target.md#heading ->", out)

    def test_exclude_uses_case_sensitive_posix_matching(self):
        self.commit("Docs/Keep.md", "See [broken](missing.md).\n")
        code, out = self.run_check("--all", "--exclude", "docs/*")
        self.assertEqual(code, 1, out)
        self.assertIn("Docs/Keep.md:1: missing.md", out)


if __name__ == "__main__":
    unittest.main()

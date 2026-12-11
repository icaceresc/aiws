"""Test for tools/check_private_terms.py with a throwaway Git repository (no network, no real overlay).

Run: python -B tools/test_check_private_terms.py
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
import check_private_terms  # noqa: E402

TERM = "Zebrafinch-Quillon"  # synthetic private term


def git(cwd: Path, *args: str) -> None:
    subprocess.run(["git", "-C", str(cwd), *args], check=True, capture_output=True)


class CheckPrivateTerms(unittest.TestCase):
    def setUp(self):
        scratch = REPO / "scratch"
        scratch.mkdir(exist_ok=True)
        self.tmp = Path(tempfile.mkdtemp(prefix="tmp-private-terms-test-", dir=scratch))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.repo = self.tmp / "repo"
        self.repo.mkdir()
        git(self.repo, "init", "-q")
        git(self.repo, "config", "user.name", "Test")
        git(self.repo, "config", "user.email", "test@example.invalid")
        self.terms = self.tmp / "private-terms.txt"
        self.terms.write_text("# comment\n\n" + TERM.lower() + "\n", encoding="utf-8")

    def commit(self, name: str, text: str) -> None:
        (self.repo / name).write_text(text, encoding="utf-8")
        git(self.repo, "add", name)
        git(self.repo, "commit", "-q", "-m", "add " + name)

    def run_check(self, *extra: str) -> tuple[int, str]:
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = check_private_terms.main(["--repo", str(self.repo), "--terms", str(self.terms), *extra])
        return code, out.getvalue()

    def test_clean_repository_passes(self):
        self.commit("a.txt", "nothing private\n")
        code, out = self.run_check("--history")
        self.assertEqual(code, 0)
        self.assertIn("PASS", out)

    def test_head_hit_reports_path_but_never_the_term(self):
        self.commit("notes.md", "met " + TERM + " today\n")
        code, out = self.run_check()
        self.assertEqual(code, 1)
        self.assertIn("notes.md", out)
        self.assertNotIn(TERM.lower(), out.lower())

    def test_history_hit_after_removal(self):
        self.commit("notes.md", "met " + TERM + "\n")
        self.commit("notes.md", "clean\n")
        self.assertEqual(self.run_check()[0], 0)
        code, out = self.run_check("--history")
        self.assertEqual(code, 1)
        self.assertNotIn(TERM.lower(), out.lower())

    def test_history_ignores_internal_refs_but_not_publishable_ones(self):
        self.commit("a.txt", "clean\n")
        base = subprocess.run(["git", "-C", str(self.repo), "rev-parse", "HEAD"], capture_output=True, text=True,
                              check=True).stdout.strip()
        git(self.repo, "switch", "-q", "-c", "work")
        self.commit("notes.md", "met " + TERM + "\n")
        leaked = subprocess.run(["git", "-C", str(self.repo), "rev-parse", "HEAD"], capture_output=True, text=True,
                                check=True).stdout.strip()
        git(self.repo, "checkout", "-q", base)
        git(self.repo, "branch", "-q", "-D", "work")
        # reachable only from an internal ref (what Orca keeps per turn): not published, not scanned
        git(self.repo, "update-ref", "refs/orca/checkpoints/test/turn-1", leaked)
        code, out = self.run_check("--history")
        self.assertEqual(code, 0, out)
        # the same commit reachable from a branch: publishable, so found
        git(self.repo, "branch", "-q", "publishable", leaked)
        code, out = self.run_check("--history")
        self.assertEqual(code, 1)
        self.assertNotIn(TERM.lower(), out.lower())
        # a remote-tracking ref only
        git(self.repo, "branch", "-q", "-D", "publishable")
        git(self.repo, "update-ref", "refs/remotes/origin/publishable", leaked)
        self.assertEqual(self.run_check("--history")[0], 1)
        # a lightweight tag only
        git(self.repo, "update-ref", "-d", "refs/remotes/origin/publishable")
        git(self.repo, "tag", "leaked-tag", leaked)
        self.assertEqual(self.run_check("--history")[0], 1)
        # an annotated tag whose message is the only hit, on a clean commit
        git(self.repo, "tag", "-d", "leaked-tag")
        git(self.repo, "tag", "-a", "-m", "met " + TERM, "annotated-tag", base)
        self.assertEqual(self.run_check("--history")[0], 1)

    def test_term_only_in_a_file_name_is_found_and_redacted(self):
        self.commit("notes-" + TERM + ".md", "nothing private\n")
        code, out = self.run_check()
        self.assertEqual(code, 1)
        self.assertIn("notes-[private].md", out)
        self.assertNotIn(TERM.lower(), out.lower())

    def test_non_ascii_names_and_terms(self):
        self.terms.write_text("ñandú-señal\n", encoding="utf-8")
        self.commit("diseño-ñandú-señal.md", "clean\n")
        code, out = self.run_check()
        self.assertEqual(code, 1)
        self.assertNotIn("ñandú-señal", out.lower())

    def test_uncommitted_change_is_not_head(self):
        self.commit("a.txt", "clean\n")
        (self.repo / "a.txt").write_text(TERM + "\n", encoding="utf-8")
        self.assertEqual(self.run_check()[0], 0)

    def test_require_fails_without_overlay(self):
        self.commit("a.txt", "clean\n")
        self.terms.unlink()
        code, out = self.run_check("--require")
        self.assertEqual(code, 1)
        self.assertIn("FAIL", out)

    def test_missing_overlay_is_skipped(self):
        self.commit("a.txt", TERM + "\n")
        self.terms.unlink()
        code, out = self.run_check()
        self.assertEqual(code, 0)
        self.assertIn("SKIP", out)


if __name__ == "__main__":
    unittest.main()

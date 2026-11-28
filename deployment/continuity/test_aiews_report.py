"""Tests for the AIEWS report check (0.9.400) on a disposable repository with a bare remote."""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPT = HERE / "aiews-continuity" / "hooks" / "aiews_report.py"


def git(repo: Path, *args: str) -> str:
    done = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, timeout=60)
    if done.returncode:
        raise RuntimeError(done.stderr)
    return done.stdout.strip()


def git_ok(repo: Path, *args: str) -> bool:
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, timeout=60).returncode == 0


class Report(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)
        self.remote, self.repo, self.home = root / "remote.git", root / "work", root / "aiews"
        self.home.mkdir()
        git(root, "init", "-q", "--bare", str(self.remote))
        self.repo.mkdir()
        git(self.repo, "init", "-q", "-b", "main")
        for key, value in (("user.name", "T"), ("user.email", "t@example.invalid"), ("core.autocrlf", "false")):
            git(self.repo, "config", key, value)
        git(self.repo, "remote", "add", "origin", str(self.remote))
        self.write("a.txt", "a\n")
        self.base = self.commit("base")
        git(self.repo, "push", "-q", "origin", "main")
        git(self.repo, "switch", "-q", "-c", "feat/x")
        self.write("b.txt", "b\n")
        self.c1 = self.commit("one")
        self.write("c.txt", "c\n")
        self.c2 = self.commit("two")

    def tearDown(self):
        self.tmp.cleanup()

    def write(self, name: str, text: str) -> None:
        (self.repo / name).write_text(text, encoding="utf-8", newline="\n")

    def commit(self, message: str) -> str:
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-qm", message)
        return git(self.repo, "rev-parse", "HEAD")

    def run_check(self, *args: str, repo: Path | None = None, base: str = "main") -> tuple[int, dict]:
        out = Path(self.tmp.name) / "out.json"
        env = dict(os.environ, AIEWS_HOME=str(self.home))
        for name in ("PYTHONUTF8", "PYTHONIOENCODING"):  # the default runtime: cp1252 for child pipes on Windows
            env.pop(name, None)
        done = subprocess.run([sys.executable, "-B", str(SCRIPT), "check", "--repo", str(repo or self.repo), "--base",
                               base, *args, "--json", str(out)], capture_output=True, text=True, env=env, timeout=120)
        self.assertIn(done.returncode, (0, 1, 3), done.stdout + done.stderr)
        self.last_stdout = done.stdout
        return done.returncode, json.loads(out.read_text(encoding="utf-8"))

    def reviewer_clone(self) -> Path:
        """A second checkout, as an orchestrator's: it has feat/x only as origin/feat/x."""
        clone = Path(self.tmp.name) / "review"
        git(Path(self.tmp.name), "clone", "-q", "-b", "main", str(self.remote), str(clone))
        return clone

    def claims(self, result: dict) -> dict:
        return {f["claim"]: f["level"] for f in result["findings"]}

    def test_true_report_passes(self):
        git(self.repo, "push", "-q", "origin", "feat/x")
        code, result = self.run_check("--branch", "feat/x", "--files", "b.txt,c.txt", "--commits",
                                      f"{self.c1[:7]},{self.c2}", "--pushed", "--clean",
                                      "--test", f'"{sys.executable}" -c "pass"',
                                      "--body", f"Done in {self.c2[:7]} (task_0123456789ab, ctx_abcdefabcdef).")
        self.assertNotIn("guard", self.claims(result))
        self.assertEqual((code, result["verdict"]), (0, "PASS"), result)
        self.assertEqual((result["changed_files"], result["commits_in_range"]), (2, 2))

    def test_false_claims_fail(self):
        self.write("dirty.txt", "x\n")
        code, result = self.run_check("--branch", "feat/x", "--files", "b.txt,never.txt", "--commits",
                                      f"{self.base},deadbeefdeadbeef", "--pushed", "--clean",
                                      "--test", f'"{sys.executable}" -c "raise SystemExit(3)"',
                                      "--body", "Merged as 1234abc and 0f0f0f0.")
        self.assertEqual(code, 1)
        claims = self.claims(result)
        self.assertEqual(claims["file never.txt"], "FAIL")
        self.assertEqual(claims[f"commit {self.base}"], "FAIL")  # exists, outside the range
        self.assertEqual(claims["commit deadbeefdeadbeef"], "FAIL")
        self.assertEqual(claims["pushed"], "FAIL")  # not on the remote
        self.assertEqual(claims["clean"], "FAIL")
        self.assertTrue(any(k.startswith("test ") and v == "FAIL" for k, v in claims.items()))
        self.assertEqual(claims["prose names 1234abc"], "REVIEW")  # free text: inspect, never FAIL by itself
        self.assertEqual(claims["files"], "REVIEW")  # c.txt changed and was not declared

    def test_unknown_hex_in_free_text_never_fails_by_itself(self):
        body = (f"Merged as {self.c2[:7]}. Content hash d84f6c17599b match; agent memory c4841ffc; the fixture "
                "printed 'PASS: 8194dee against 47f2577'. Content SHA: d84f6c17599b.\n\nLatest commit\n\n"
                "d84f6c17599b starts this paragraph.\nNotes:\n- c4841ffc memory\n\nContent `SHA`: d84f6c17599b; "
                "Content  SHA: d84f6c17599b; **Content SHA:** d84f6c17599b; plugin sha d84f6c17599b.\n\n"
                "Merge #1234567 and PR #7654321.")
        code, result = self.run_check("--branch", "feat/x", "--body", body)
        self.assertEqual((code, result["verdict"], result["findings"]), (0, "PASS", []), result)

    def test_unknown_id_called_a_commit_needs_review(self):
        for body in ("Done: commit 1234abc.", "PR head is `abcdef1`.", "Fusionado como 0f0f0f0.",
                     f"Commits {self.c1[:7]} and 1234abc.", "**Commit:** `1234abc`", "Commit «1234abc»",
                     "Commit 1234ABC.", "commit 1234567", "commit abcdefa",
                     f"Commits:\n- `{self.c1[:7]}` one\n- 1234abc two\n", "## Commits\n\n1. 1234abc one\n",
                     "commits " + ", ".join(f"{i:07x}a" for i in range(23))):
            code, result = self.run_check("--branch", "feat/x", "--body", body)
            self.assertEqual((code, result["verdict"]), (3, "REVIEW"), body)
            self.assertEqual({f["level"] for f in result["findings"]}, {"REVIEW"}, body)
            self.assertNotIn(f"prose names {self.c1[:7]}", self.claims(result), body)  # a real commit is no finding
            self.assertIn("--commits", result["findings"][0]["detail"])
        long = [f"{i:07x}a" for i in range(23)]
        code, result = self.run_check("--branch", "feat/x", "--body", "commits " + ", ".join(long))
        self.assertEqual(self.claims(result), {f"prose names {i}": "REVIEW" for i in long})
        code, result = self.run_check("--branch", "feat/x", "--body", "Content SHA d84f6c17599b; commit 1234abc.")
        self.assertEqual(self.claims(result), {"prose names 1234abc": "REVIEW"})  # the qualifier stays local
        body = ("**Content SHA:**\n- d84f6c17599b plugin\n- c4841ffcab bundle\n\n## Commits\n\n"
                f"- `{self.c1[:7]}` one\n- 1234abc two\n")
        code, result = self.run_check("--branch", "feat/x", "--body", body)
        self.assertEqual(self.claims(result), {"prose names 1234abc": "REVIEW"})  # hashes listed under a hash label

    def test_explicit_false_claims_keep_fail_beside_clean_prose(self):
        code, result = self.run_check("--branch", "feat/x", "--commits", f"{self.c1[:7]},deadbeefdeadbeef",
                                      "--body", f"Done in commit {self.c1[:7]}; content hash d84f6c17599b.")
        self.assertEqual((code, self.claims(result)), (1, {"commit deadbeefdeadbeef": "FAIL"}), result)
        git(self.repo, "push", "-q", "origin", "feat/x")
        self.write("late.txt", "x\n")
        self.commit("not pushed")
        code, result = self.run_check("--branch", "feat/x", "--pushed", "--body", "Pushed; hash d84f6c17599b.")
        self.assertEqual((code, self.claims(result)), (1, {"pushed": "FAIL"}), result)

    def test_pilot_reports_give_no_false_fail(self):
        """The three worker reports of mission JP-AIEWS-09500-R that 0.9.400 judged (two false FAILs)."""
        fixtures = HERE.parents[1] / "evals" / "aiews-09500" / "report-check-fixtures"
        noise = ("d84f6c17599b", "8194dee", "47f2577", "c4841ffc")
        # the commit ids of aie-ws each report names: absent from this disposable repository, so REVIEW here
        named = {"c1-first-report.txt": ["51da7681a6eb25de341092145e092cfd24178479"],
                 "c2-first-report.txt": ["ce6c8f1"], "c2-cycle1-report.txt": ["35b00be"]}
        for name, ids in named.items():
            code, result = self.run_check("--branch", "feat/x", "--report", str(fixtures / name))
            self.assertEqual((code, self.claims(result)), (3, {f"prose names {i}": "REVIEW" for i in ids}), name)
            claims = " ".join(f["claim"] + f["detail"] for f in result["findings"])
            self.assertFalse([t for t in noise if t in claims], (name, result))

    def test_file_list_from_a_file(self):
        listing = Path(self.tmp.name) / "files.txt"
        listing.write_text("b.txt\r\nc.txt\n", encoding="utf-8")
        code, result = self.run_check("--branch", "feat/x", "--files-file", str(listing))
        self.assertEqual((code, result["verdict"]), (0, "PASS"), result)

    def test_stale_push_fails(self):
        git(self.repo, "push", "-q", "origin", "feat/x")
        self.write("d.txt", "d\n")
        self.commit("three, not pushed")
        code, result = self.run_check("--branch", "feat/x", "--pushed")
        self.assertEqual((code, self.claims(result)["pushed"]), (1, "FAIL"))

    def test_working_copy_counts_uncommitted_files(self):
        self.write("e.txt", "e\n")
        code, result = self.run_check("--files", "b.txt,c.txt,e.txt")
        self.assertEqual((code, result["verdict"]), (0, "PASS"), result)

    def guard_log(self, cwd: str, at: str = "2999-01-01T00:00:00Z", session: str = "s-1") -> None:
        (self.home / "guard").mkdir(exist_ok=True)
        (self.home / "guard" / "events.log").write_text(json.dumps(
            {"at": at, "kind": "deny", "rule": "environment-exposure", "runtime": "codex", "session": session,
             "cwd": cwd}) + "\n", encoding="utf-8")

    def test_unmentioned_guard_events_in_the_repository_need_review(self):
        self.guard_log(str(self.repo / "src"))
        report = Path(self.tmp.name) / "report.txt"
        report.write_text("All done.", encoding="utf-8")
        code, result = self.run_check("--branch", "feat/x", "--report", str(report))
        self.assertEqual((code, self.claims(result)["guard"]), (3, "REVIEW"))
        report.write_text("The guard blocked one command (environment-exposure).", encoding="utf-8")
        self.assertEqual(self.run_check("--branch", "feat/x", "--report", str(report))[0], 0)
        report.write_text("All done.", encoding="utf-8")
        self.assertEqual(self.run_check("--branch", "feat/x", "--report", str(report), "--session", "other")[0], 0)
        self.guard_log(str(Path(self.tmp.name) / "elsewhere"))
        self.assertEqual(self.run_check("--branch", "feat/x", "--report", str(report))[0], 0)
        self.guard_log(str(self.repo), at="2000-01-01T00:00:00Z")  # before the work began
        self.assertEqual(self.run_check("--branch", "feat/x", "--report", str(report))[0], 0)

    def test_review_round_1_false_fails(self):
        (self.repo / "Documentación.md").write_text("x\n", encoding="utf-8")
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-qm", "accented name")
        git(self.repo, "mv", "b.txt", "renamed.txt")
        git(self.repo, "commit", "-qm", "rename")
        self.write("a.txt", "changed in the working tree only\n")  # status line starts with a space: " M a.txt"
        code, result = self.run_check("--files", "./b.txt,c.txt,Documentación.md,renamed.txt,a.txt",
                                      "--body", "Fix 1e10000 and defaced values; see v0.9.400.")
        self.assertEqual((code, result["verdict"]), (0, "PASS"), result)

    def test_unreadable_remote_is_review_not_fail(self):
        git(self.repo, "remote", "set-url", "origin", str(Path(self.tmp.name) / "missing.git"))
        code, result = self.run_check("--branch", "feat/x", "--pushed")
        self.assertEqual((code, self.claims(result)["pushed"]), (3, "REVIEW"))

    def test_remote_only_branch_passes(self):
        git(self.repo, "push", "-q", "origin", "feat/x")
        clone = self.reviewer_clone()
        code, result = self.run_check("--branch", "feat/x", "--files", "b.txt,c.txt", "--commits",
                                      f"{self.c1[:7]},{self.c2}", "--pushed", "--clean",
                                      repo=clone, base="origin/main")
        self.assertEqual((code, result["verdict"]), (0, "PASS"), result)
        self.assertEqual((result["head"], result["changed_files"], result["commits_in_range"]), (self.c2, 2, 2))
        self.assertIn("refs/remotes/origin/feat/x", result["note"])
        self.assertIn("NOTE: ", self.last_stdout)

    def test_remote_only_branch_moved_after_fetch_fails_pushed(self):
        git(self.repo, "push", "-q", "origin", "feat/x")
        clone = self.reviewer_clone()
        self.write("d.txt", "d\n")
        self.commit("three, pushed after the reviewer fetched")
        git(self.repo, "push", "-q", "origin", "feat/x")
        code, result = self.run_check("--branch", "feat/x", "--pushed", repo=clone, base="origin/main")
        self.assertEqual((code, self.claims(result)["pushed"]), (1, "FAIL"))
        self.assertEqual(result["head"], self.c2)  # the stale remote-tracking ref, not the remote

    def test_local_branch_wins_over_the_remote_tracking_ref(self):
        git(self.repo, "push", "-q", "origin", "feat/x")
        git(self.repo, "fetch", "-q", "origin")
        self.write("d.txt", "d\n")
        local = self.commit("three, local only")
        code, result = self.run_check("--branch", "feat/x", "--pushed")
        self.assertEqual((code, self.claims(result)["pushed"], result["head"], result["note"]), (1, "FAIL", local, ""))

    def usage_error(self, repo: Path, name: str) -> str:
        done = subprocess.run([sys.executable, "-B", str(SCRIPT), "check", "--repo", str(repo), "--base",
                               "origin/main", f"--branch={name}"], capture_output=True, text=True, timeout=60)
        self.assertEqual(done.returncode, 2, done.stdout + done.stderr)
        return done.stdout

    def test_unknown_branch_is_a_usage_error_that_says_fetch(self):
        clone = self.reviewer_clone()
        out = self.usage_error(clone, "no/such-branch")
        self.assertIn("branch no/such-branch exists neither locally nor as refs/remotes/origin/no/such-branch", out)
        self.assertIn("fetch", out)

    def test_branch_is_a_branch_name_not_a_revision(self):
        git(self.repo, "push", "-q", "origin", "feat/x", "feat/x:refs/heads/topic")
        clone = self.reviewer_clone()
        for name in ("HEAD", "main@{0}", "origin/topic^", "--no-such-option", "a..b", ""):
            self.assertIn("is not a branch name", self.usage_error(clone, name), name)
        for name in ("refs/heads/main", "origin/topic", "refs/remotes/origin/topic"):  # no such branch: never that ref
            self.assertIn("exists neither locally nor as", self.usage_error(clone, name), name)

    def test_a_tag_named_like_the_branch_changes_nothing(self):
        git(self.repo, "push", "-q", "origin", "feat/x")
        git(self.repo, "tag", "feat/x", self.base)
        code, result = self.run_check("--branch", "feat/x", "--pushed")
        self.assertEqual((code, result["head"], result["note"]), (0, self.c2, ""), result)
        clone = self.reviewer_clone()
        git(clone, "tag", "feat/x", "origin/main")
        code, result = self.run_check("--branch", "feat/x", "--pushed", repo=clone, base="origin/main")
        self.assertEqual((code, result["head"]), (0, self.c2), result)
        self.assertIn("refs/remotes/origin/feat/x", result["note"])

    def test_refs_named_like_a_full_ref_never_stand_in_for_the_branch(self):
        clone = self.reviewer_clone()
        git(self.repo, "push", "-q", "origin", "feat/x:refs/heads/actual")
        git(clone, "fetch", "-q", "origin")
        git(clone, "tag", "refs/heads/ghost", "origin/actual")  # stored as refs/tags/refs/heads/ghost
        git(clone, "tag", "refs/remotes/origin/phantom", "origin/actual")
        git(clone, "branch", "refs/heads/local-ghost", "origin/actual")  # stored as refs/heads/refs/heads/local-ghost
        for name in ("ghost", "phantom", "local-ghost"):
            self.assertIn("exists neither locally nor as", self.usage_error(clone, name), name)
        git(clone, "tag", "refs/heads/actual", "origin/main")  # would shadow refs/remotes/origin/actual in a lookup
        code, result = self.run_check("--branch", "actual", "--pushed", repo=clone, base="origin/main")
        self.assertEqual((code, result["head"]), (0, self.c2), result)
        self.assertIn("refs/remotes/origin/actual", result["note"])

    def test_a_case_variant_is_not_the_branch(self):
        git(self.repo, "branch", "topic", "feat/x")
        if not git_ok(self.repo, "rev-parse", "--verify", "--quiet", "refs/heads/TOPIC"):
            self.skipTest("this file system or ref store does not match ref names case-insensitively")
        self.assertIn("exists neither locally nor as", self.usage_error(self.repo, "TOPIC"))

    def test_non_ascii_branch_names_are_pushed(self):
        names = ["café"]
        if git_ok(self.repo, "check-ref-format", "refs/heads/line separator"):
            names.append("line separator")
        for name in names:
            git(self.repo, "branch", name, "feat/x")
            git(self.repo, "push", "-q", "origin", name)
            code, result = self.run_check(f"--branch={name}", "--pushed")
            self.assertEqual((code, result["verdict"], result["head"]), (0, "PASS", self.c2), (name, result))
        if len(names) == 1:
            self.skipTest("this Git does not accept U+2028 in a branch name; the accented name passed")

    def test_pushed_compares_only_the_exact_remote_ref(self):
        # ls-remote also lists refs whose tail matches: a decoy at the old commit must not hide a moved branch
        git(self.repo, "push", "-q", "origin", "feat/x:refs/heads/moved", "feat/x:refs/heads/aaa/refs/heads/moved")
        clone = self.reviewer_clone()
        git(self.repo, "switch", "-q", "-c", "moved")
        self.write("d.txt", "d\n")
        self.commit("moved on the remote after the reviewer fetched")
        git(self.repo, "push", "-q", "origin", "moved")
        code, result = self.run_check("--branch=moved", "--pushed", repo=clone, base="origin/main")
        self.assertEqual((code, self.claims(result)["pushed"]), (1, "FAIL"), result)
        # only a decoy on the remote: the branch itself is not pushed
        git(self.repo, "push", "-q", "origin", "feat/x:refs/heads/nested/refs/heads/absent")
        git(self.repo, "branch", "absent", "feat/x")
        code, result = self.run_check("--branch=absent", "--pushed")
        self.assertEqual((code, self.claims(result)["pushed"]), (1, "FAIL"), result)
        self.assertIn("does not exist on the remote", result["findings"][0]["detail"])

    def test_usage_error(self):
        done = subprocess.run([sys.executable, "-B", str(SCRIPT), "check", "--repo", str(self.repo), "--base",
                               "no-such-ref"], capture_output=True, text=True, timeout=60)
        self.assertEqual(done.returncode, 2)


if __name__ == "__main__":
    unittest.main()

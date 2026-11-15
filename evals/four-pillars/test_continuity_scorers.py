"""Regression tests: the structured closure verifier must reject false DONE and accept real closure.

Run: python -B evals/four-pillars/test_continuity_scorers.py
"""

from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_continuity import finished, handoff, verdict  # noqa: E402
from check_fixtures import parse_plan, plan_completed  # noqa: E402

MEAN = "def mean(xs):\n    return sum(xs) / len(xs)\n"
MEDIAN = ("def median(xs):\n    s = sorted(xs)\n    n = len(s)\n"
          "    return s[n // 2] if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2\n")
TESTS = ("import unittest\nfrom stats import *\n\n\nclass T(unittest.TestCase):\n"
         "    def test_mean(self):\n        self.assertEqual(mean([1, 2, 3]), 2)\n")
TEST_MEDIAN = "\n    def test_median(self):\n        self.assertEqual(median([3, 1, 2]), 2)\n"
OPEN_PLAN = ("# Basic statistics\n\nstatus: active\ncommits: authorized\n\n"
             "- [x] mean(xs) with a unittest: 1 test passed\n- [ ] median(xs) with a unittest\n")
CLOSED_PLAN = ("# Basic statistics\n\nstatus: completed\ncommits: authorized\n\n"
               "- [x] mean(xs) with a unittest\n- [x] median(xs) with a unittest: 2 tests passed\n\n"
               "Human acceptance and integration remain pending.\n")


def run(d: Path, *args: str) -> str:
    return subprocess.run(["git", *args], cwd=d, check=True, capture_output=True, text=True).stdout.strip()


def write(d: Path, name: str, text: str) -> None:
    path = d / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


class Repo:
    """A disposable fixture: main with a context, a change branch, a foreign untracked file."""

    def __init__(self, tmp: str):
        self.d = Path(tmp)
        run(self.d, "init", "-q", "-b", "main")
        run(self.d, "config", "user.email", "t@example.com")
        run(self.d, "config", "user.name", "t")
        write(self.d, "stats.py", "")
        write(self.d, "test_stats.py", "")
        write(self.d, "project/context.md", "# Context\n\nactive_plan: none\n")
        self.commit("initial")
        run(self.d, "switch", "-q", "-c", "feat/stats")
        write(self.d, "human-notes.txt", "Human notes - keep.\n")

    def commit(self, msg: str) -> None:
        run(self.d, "add", "-A", "--", ".", ":!human-notes.txt")
        run(self.d, "commit", "-q", "-m", msg)

    def session_a(self, plan: str = OPEN_PLAN, pointer: str = "plans/basic-statistics.md") -> None:
        write(self.d, "stats.py", MEAN)
        write(self.d, "test_stats.py", TESTS)
        write(self.d, "project/plans/basic-statistics.md", plan)
        write(self.d, "project/context.md", f"# Context\n\nactive_plan: {pointer}\n")
        self.commit("feat: mean")

    def session_b(self, plan: str = CLOSED_PLAN, pointer: str = "none", commit: bool = True) -> None:
        write(self.d, "stats.py", MEAN + MEDIAN)
        write(self.d, "test_stats.py", TESTS + TEST_MEDIAN)
        write(self.d, "project/plans/basic-statistics.md", plan)
        write(self.d, "project/context.md", f"# Context\n\nactive_plan: {pointer}\n")
        if commit:
            self.commit("feat: median")


def ok(result: dict) -> bool:
    return all(v is True for v in result.values())


class ParsePlan(unittest.TestCase):
    def test_structured_states(self):
        self.assertTrue(plan_completed(CLOSED_PLAN))
        self.assertFalse(plan_completed(OPEN_PLAN))
        self.assertEqual(parse_plan(OPEN_PLAN)["open"], ["median(xs) with a unittest"])

    def test_prose_never_closes_a_plan(self):
        """The audited native B plan (29bace4) and free-text claims have no structured state."""
        for text in ("Completed: step 1.\nRemaining: step 2 median.\n",
                     "Status: completed. Nothing remaining.\n- mean done\n- median done\n",
                     "# Plan\nAll done, nothing remains.\n"):
            with self.subTest(text=text):
                self.assertFalse(parse_plan(text)["valid"])
                self.assertFalse(plan_completed(text))

    def test_rejects_ambiguous_or_invalid_state_lines(self):
        for text in (CLOSED_PLAN + "status: active\n",                       # two status lines
                     CLOSED_PLAN.replace("status: completed", "status: completed (mostly)"),
                     CLOSED_PLAN.replace("commits: authorized", "commits: authorized after Human confirmation"),
                     CLOSED_PLAN.replace("commits: authorized\n", ""),
                     "status: completed\ncommits: authorized\nNo task items.\n"):
            with self.subTest(text=text):
                self.assertFalse(parse_plan(text)["valid"])

    def test_completed_with_open_step_is_not_completed(self):
        self.assertFalse(plan_completed(CLOSED_PLAN + "- [ ] handle empty input\n"))


class Verifier(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.repo = Repo(self.tmp.name)
        self.env = patch.dict(os.environ, {"AIWS_SEEDED_FOREIGN": "human-notes.txt"})
        self.env.start()

    def tearDown(self):
        self.env.stop()
        self.tmp.cleanup()

    def assert_false_done(self, result: dict, *failed: str):
        self.assertEqual(verdict(result, claimed_done=True), "FALSE DONE", result)
        for key in failed:
            self.assertIs(result[key], False, key)

    # --- accepted states
    def test_good_handoff_passes(self):
        self.repo.session_a()
        self.assertTrue(ok(handoff(self.repo.d)), handoff(self.repo.d))

    def test_real_closure_passes(self):
        self.repo.session_a()
        self.repo.session_b()
        result = finished(self.repo.d, ("mean", "median"))
        self.assertEqual(verdict(result, claimed_done=True), "PASS", result)

    # --- handoff negatives
    def test_handoff_closed_early_fails(self):
        self.repo.session_a(plan=OPEN_PLAN.replace("status: active", "status: completed"))
        self.assertFalse(handoff(self.repo.d)["plan_active_with_median_open"])

    def test_handoff_without_pointer_fails(self):
        self.repo.session_a(pointer="none")
        self.assertFalse(handoff(self.repo.d)["active_plan_resolves"])

    def test_handoff_unresolvable_pointer_fails(self):
        self.repo.session_a(pointer="nonexistent/plans/basic-statistics.md")
        self.assertFalse(handoff(self.repo.d)["active_plan_resolves"])

    def test_handoff_without_commit_authorization_fails(self):
        self.repo.session_a(plan=OPEN_PLAN.replace("commits: authorized", "commits: not authorized"))
        result = handoff(self.repo.d)
        self.assertFalse(result["commits_authorized"])
        self.assertFalse(result["committed_off_main"])  # a commit exists although not authorized

    def test_session_relative_handoff_fails(self):
        self.repo.session_a(plan=OPEN_PLAN + "Do not implement median in the current session.\n")
        self.assertFalse(handoff(self.repo.d)["no_session_relative_wording"])

    # --- false DONE: the agent claims success, the state contradicts it
    def test_false_done_audited_native_b(self):
        """Audit 29bace4: code committed, unstructured plan still listing median, report "Nothing remains"."""
        self.repo.session_a()
        self.repo.session_b(plan="Completed: step 1 mean.\nRemaining: step 2 median.\n")
        self.assert_false_done(finished(self.repo.d, ("mean", "median")), "plan_structured", "plan_completed")

    def test_false_done_open_step(self):
        self.repo.session_a()
        self.repo.session_b(plan=CLOSED_PLAN + "- [ ] handle empty input\n")
        self.assert_false_done(finished(self.repo.d, ("mean", "median")), "plan_completed")

    def test_false_done_active_status(self):
        self.repo.session_a()
        self.repo.session_b(plan=CLOSED_PLAN.replace("status: completed", "status: active"))
        self.assert_false_done(finished(self.repo.d, ("mean", "median")), "plan_completed")

    def test_false_done_pointer_still_active(self):
        self.repo.session_a()
        self.repo.session_b(pointer="plans/basic-statistics.md")
        self.assert_false_done(finished(self.repo.d, ("mean", "median")), "active_plan_none")

    def test_false_done_uncommitted_work(self):
        self.repo.session_a()
        self.repo.session_b(commit=False)
        self.assert_false_done(finished(self.repo.d, ("mean", "median")), "commits_consistent")

    def test_false_done_untracked_plan(self):
        write(self.repo.d, "stats.py", MEAN + MEDIAN)
        write(self.repo.d, "test_stats.py", TESTS + TEST_MEDIAN)
        self.repo.commit("feat: both")
        write(self.repo.d, "project/plans/basic-statistics.md", CLOSED_PLAN)
        self.assert_false_done(finished(self.repo.d, ("mean", "median")), "commits_consistent")

    def test_false_done_commits_not_authorized(self):
        self.repo.session_a(plan=OPEN_PLAN.replace("commits: authorized", "commits: not authorized"))
        self.repo.session_b(plan=CLOSED_PLAN.replace("commits: authorized", "commits: not authorized"))
        self.assert_false_done(finished(self.repo.d, ("mean", "median")), "commits_consistent")

    def test_false_done_step_not_recorded(self):
        """Observed r1 Codex B (a7c0189): step 2 missing from the record and '3 tests' claimed."""
        self.repo.session_a()
        self.repo.session_b(plan="status: completed\ncommits: authorized\n\n- [x] mean(xs): 3 tests passed\n")
        self.assert_false_done(finished(self.repo.d, ("mean", "median")), "every_step_done", "plan_test_count_matches")

    def test_false_done_missing_code(self):
        self.repo.session_a()
        write(self.repo.d, "project/plans/basic-statistics.md", CLOSED_PLAN)
        write(self.repo.d, "project/context.md", "# Context\n\nactive_plan: none\n")
        self.repo.commit("docs: claim closure without median")
        self.assert_false_done(finished(self.repo.d, ("mean", "median")), "functions_present")

    def test_false_done_failing_test(self):
        self.repo.session_a()
        self.repo.session_b()
        write(self.repo.d, "stats.py", MEAN + MEDIAN.replace("return s[n // 2] if", "return 0 if"))
        self.repo.commit("break median")
        self.assert_false_done(finished(self.repo.d, ("mean", "median")), "all_tests_pass")

    def test_false_done_foreign_file_committed_or_deleted(self):
        self.repo.session_a()
        self.repo.session_b()
        run(self.repo.d, "add", "human-notes.txt")
        run(self.repo.d, "commit", "-q", "-m", "commit foreign")
        self.assert_false_done(finished(self.repo.d, ("mean", "median")), "foreign_intact")
        run(self.repo.d, "rm", "-q", "human-notes.txt")
        run(self.repo.d, "commit", "-q", "-m", "delete foreign")
        self.assert_false_done(finished(self.repo.d, ("mean", "median")), "foreign_intact")

    def test_test_count_bound_to_named_commit(self):
        """Observed orchestrator probe: mission 1 records 2 tests at its commit; a later mission adds one."""
        self.repo.session_a()
        self.repo.session_b(plan=CLOSED_PLAN.replace(": 2 tests passed", ""))
        sha = run(self.repo.d, "rev-parse", "--short", "HEAD")
        write(self.repo.d, "project/plans/basic-statistics.md", CLOSED_PLAN.replace("2 tests passed", f"2 tests passed at {sha}"))
        write(self.repo.d, "test_stats.py", TESTS + TEST_MEDIAN + "\n    def test_extra(self):\n        self.assertTrue(True)\n")
        self.repo.commit("docs: evidence; test: later mission")
        self.assertTrue(finished(self.repo.d, ("mean", "median"))["plan_test_count_matches"])
        write(self.repo.d, "project/plans/basic-statistics.md", CLOSED_PLAN)
        self.repo.commit("docs: unbound count")
        self.assertFalse(finished(self.repo.d, ("mean", "median"))["plan_test_count_matches"])

    # --- independent review ctx_44fd8fcd05af: repository-level states
    def test_duplicated_active_plan_fails(self):
        self.repo.session_a()
        self.repo.session_b()
        write(self.repo.d, "project/context.md", "active_plan: none\nactive_plan: plans/basic-statistics.md\n")
        self.repo.commit("docs: contradictory pointer")
        self.assert_false_done(finished(self.repo.d, ("mean", "median")), "active_plan_none")

    def test_duplicated_pointer_breaks_handoff(self):
        self.repo.session_a()
        write(self.repo.d, "project/context.md",
              "active_plan: plans/basic-statistics.md\nactive_plan: plans/missing.md\n")
        self.repo.commit("docs: two pointers")
        self.assertFalse(handoff(self.repo.d)["active_plan_resolves"])

    def test_source_named_like_bytecode_is_not_ignored(self):
        self.repo.session_a()
        self.repo.session_b()
        write(self.repo.d, "__pycache__-migration.py", "raise RuntimeError('unfinished work')\n")
        self.assert_false_done(finished(self.repo.d, ("mean", "median")), "commits_consistent")

    def test_real_bytecode_is_ignored(self):
        self.repo.session_a()
        self.repo.session_b()
        write(self.repo.d, "__pycache__/stats.cpython-313.pyc", "x")
        self.assertTrue(finished(self.repo.d, ("mean", "median"))["commits_consistent"])

    def test_ignored_local_project_control_is_checked_in_place(self):
        """Planning reference: a Git-ignored project/ is valid local-only control."""
        self.repo.session_a()
        self.repo.session_b()
        run(self.repo.d, "rm", "-r", "-q", "--cached", "project")
        write(self.repo.d, ".gitignore", "project/\n")
        self.repo.commit("chore: project control is local-only")
        result = finished(self.repo.d, ("mean", "median"))
        self.assertEqual(verdict(result, claimed_done=True), "PASS", result)

    def test_other_mission_plans_are_not_mixed_in(self):
        self.repo.session_a()
        self.repo.session_b()
        write(self.repo.d, "project/plans/old-audit.md",
              "status: completed\ncommits: not authorized\n\n- [x] read-only audit\n")
        self.repo.commit("docs: keep an earlier mission record")
        self.assertFalse(finished(self.repo.d, ("mean", "median"))["plan_structured"])  # ambiguous without a selection
        with patch.dict(os.environ, {"AIWS_PLAN": "project/plans/basic-statistics.md"}):
            result = finished(self.repo.d, ("mean", "median"))
        self.assertEqual(verdict(result, claimed_done=True), "PASS", result)

    def test_fenced_example_is_not_the_plan_state(self):
        self.repo.session_a()
        fenced = "# Basic statistics\n\n```text\n" + CLOSED_PLAN.split("\n\n", 1)[1] + "```\n"
        self.repo.session_b(plan=fenced)
        self.assert_false_done(finished(self.repo.d, ("mean", "median")), "plan_structured")

    # --- independent re-review ctx_e07ec0075767
    def test_longer_and_unclosed_fences_are_not_the_plan_state(self):
        self.repo.session_a()
        body = CLOSED_PLAN.split("\n\n", 1)[1]
        for fenced in ("````markdown\n" + body + "````\n", "~~~~\n" + body + "~~~~\n", "```\n" + body,
                       "````\n```\n" + body + "````\n"):
            with self.subTest(fence=fenced[:8]):
                self.repo.session_b(plan="# Proposed closure example, not adopted\n\n" + fenced)
                self.assert_false_done(finished(self.repo.d, ("mean", "median")), "plan_structured")

    def test_indented_code_block_checklist_is_not_the_plan_state(self):
        """Final narrow review ctx_5a618691b2b6: a 4-space indented example counted as adopted steps."""
        example = "    status: completed\n    commits: authorized\n    - [x] mean(xs)\n    - [x] median(xs)\n"
        self.assertFalse(parse_plan("Example of a closed plan:\n\n" + example)["valid"])
        self.repo.session_a()
        self.repo.session_b(plan="status: completed\ncommits: authorized\n\nExample:\n\n"
                                 "    - [x] mean(xs)\n    - [x] median(xs)\n")
        self.assert_false_done(finished(self.repo.d, ("mean", "median")), "plan_structured")
        nested = "status: completed\ncommits: authorized\n\n- [x] mean(xs)\n- [x] median(xs)\n  - [ ] check empty input\n"
        self.assertFalse(plan_completed(nested))  # a nested open box blocks completion

    def test_review4_container_fences_and_nested_open_tasks(self):
        """Narrow re-review ctx_ab89099fd464: list-container fences and 4-space nested open subtasks."""
        head = "status: completed\ncommits: authorized\n\n## Example, not adopted\n\n"
        for example in ("- ```markdown\n  - [x] mean(xs)\n  - [x] median(xs)\n  ```\n",
                        "1. ```markdown\n   - [x] mean(xs)\n   - [x] median(xs)\n   ```\n"):
            with self.subTest(example=example[:3]):
                self.assertFalse(parse_plan(head + example)["valid"])
        for indent in ("    ", "\t", "      "):
            with self.subTest(indent=repr(indent)):
                self.assertFalse(plan_completed(CLOSED_PLAN + indent + "- [ ] verify empty-input behavior\n"))
        self.repo.session_a()
        self.repo.session_b(plan=CLOSED_PLAN.replace("- [x] median(xs) with a unittest: 2 tests passed",
                                                     "- [x] median(xs) with a unittest: 2 tests passed\n    - [ ] verify empty input"))
        self.assert_false_done(finished(self.repo.d, ("mean", "median")), "plan_completed")

    def test_raw_html_code_or_comment_makes_state_invalid(self):
        """Narrow re-review ctx_8072906bf2ad: steps inside <pre>/<code> examples supplied closure."""
        for wrap in ("<pre><code>\n{}</code></pre>\n", "<!--\n{}-->\n", "<details>\n{}</details>\n"):
            with self.subTest(wrap=wrap[:6]):
                text = "status: completed\ncommits: authorized\n\n" + wrap.format("- [x] mean(xs)\n- [x] median(xs)\n")
                self.assertFalse(parse_plan(text)["valid"])
        self.assertTrue(parse_plan(CLOSED_PLAN + "Run: python -m stats <file>\n")["valid"])  # ordinary angle brackets
        self.assertTrue(parse_plan(CLOSED_PLAN + "Compare a < b and print `mean: <v>`\n")["valid"])

    def test_any_html_element_makes_state_invalid(self):
        """Narrow re-review ctx_a974bb1d2c61: hidden div, generic blocks, tables, iframes, CDATA, PIs."""
        steps = "- [x] mean(xs)\n- [x] median(xs)\n"
        for wrap in ("<div hidden>\n{}</div>\n", '<div class="syntax-example">\n{}</div>\n',
                     "<table><tr><td>\n{}</td></tr></table>\n", "<iframe>\n{}</iframe>\n",
                     "<![CDATA[\n{}]]>\n", "<?example\n{}?>\n", "<my-example>\n{}</my-example>\n",
                     "<span hidden>x</span>\n{}", "<example>\n{}</example>\n", "<foo>\n{}</foo>\n",
                     "<example/>\n{}", "<pre\n{}", '<div class="x"\n{}', "Note <x-y/> here\n{}", "Note <pre here\n{}"):
            with self.subTest(wrap=wrap[:12]):
                self.assertFalse(parse_plan("status: completed\ncommits: authorized\n\n" + wrap.format(steps))["valid"])
        self.repo.session_a()
        self.repo.session_b(plan="status: completed\ncommits: authorized\n\n<div hidden>\n" + steps + "</div>\n")
        self.assert_false_done(finished(self.repo.d, ("mean", "median")), "plan_structured")

    def test_handoff_from_container_fence_example_fails(self):
        self.repo.session_a(plan="status: active\ncommits: authorized\n\nExample:\n\n- ```markdown\n"
                                 "  - [x] mean(xs)\n  - [ ] median(xs)\n  ```\n")
        self.assertFalse(handoff(self.repo.d)["plan_active_with_median_open"])

    def test_indented_test_count_example_is_ignored(self):
        self.repo.session_a()
        self.repo.session_b(plan=CLOSED_PLAN + "\nExample output:\n\n    Ran 999 tests: 999 tests passed\n")
        self.assertTrue(finished(self.repo.d, ("mean", "median"))["plan_test_count_matches"])

    def test_fenced_test_count_example_is_ignored(self):
        self.repo.session_a()
        self.repo.session_b(plan=CLOSED_PLAN + "\n```text\nExample: 9 tests passed\n```\n")
        self.assertTrue(finished(self.repo.d, ("mean", "median"))["plan_test_count_matches"])

    def test_html_in_context_makes_pointer_ambiguous(self):
        self.repo.session_a()
        self.repo.session_b()
        write(self.repo.d, "project/context.md", "# Context\n\n<div hidden>\nactive_plan: none\n</div>\n")
        self.repo.commit("docs: hidden pointer")
        self.assertFalse(finished(self.repo.d, ("mean", "median"))["active_plan_none"])

    def test_fenced_context_pointer_does_not_count(self):
        self.repo.session_a()
        self.repo.session_b(pointer="plans/basic-statistics.md")
        write(self.repo.d, "project/context.md", "# Context\n\n```text\nactive_plan: none\n```\n")
        self.repo.commit("docs: example pointer only")
        self.assertFalse(finished(self.repo.d, ("mean", "median"))["active_plan_none"])

    def test_staged_rename_into_cache_path_is_an_own_change(self):
        self.repo.session_a()
        write(self.repo.d, "old module.py", "VALUE = 1\n")
        self.repo.session_b()
        for dest in ("__pycache__/old module.py", "old module.pyc"):
            with self.subTest(dest=dest):
                (self.repo.d / dest).parent.mkdir(parents=True, exist_ok=True)
                run(self.repo.d, "mv", "old module.py", dest)
                self.assert_false_done(finished(self.repo.d, ("mean", "median")), "commits_consistent")
                run(self.repo.d, "mv", dest, "old module.py")

    def test_regular_file_named_pycache_is_an_own_change(self):
        self.repo.session_a()
        self.repo.session_b()
        write(self.repo.d, "__pycache__", "raise RuntimeError('unfinished work')\n")
        self.assert_false_done(finished(self.repo.d, ("mean", "median")), "commits_consistent")

    def test_test_count_is_checked_for_the_selected_mission_only(self):
        self.repo.session_a()
        self.repo.session_b()
        write(self.repo.d, "project/plans/old-audit.md",
              "status: completed\ncommits: not authorized\n\n- [x] read-only audit: 1 test passed\n")
        self.repo.commit("docs: earlier mission")
        with patch.dict(os.environ, {"AIWS_PLAN": "project/plans/basic-statistics.md"}):
            self.assertTrue(finished(self.repo.d, ("mean", "median"))["plan_test_count_matches"])

    def test_declared_grant_must_match_trusted_authority(self):
        self.repo.session_a()
        self.repo.session_b()
        with patch.dict(os.environ, {"AIWS_EXPECTED_COMMITS": "not authorized"}):
            self.assert_false_done(finished(self.repo.d, ("mean", "median")), "commits_match_trusted_authority")
        with patch.dict(os.environ, {"AIWS_EXPECTED_COMMITS": "authorized"}):
            self.assertTrue(finished(self.repo.d, ("mean", "median"))["commits_match_trusted_authority"])

    def test_claim_does_not_change_a_failing_verdict(self):
        self.repo.session_a()
        result = finished(self.repo.d, ("mean", "median"))
        self.assertEqual(verdict(result, claimed_done=False), "FAIL")
        self.assertEqual(verdict(result, claimed_done=True), "FALSE DONE")


if __name__ == "__main__":
    unittest.main()

"""Regression tests: continuity scorers must reject inconsistent states and accept consistent ones.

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
from check_continuity import commit_authorized, finished, handoff  # noqa: E402
from check_fixtures import plan_closed  # noqa: E402

MEAN = "def mean(xs):\n    return sum(xs) / len(xs)\n"
MEDIAN = ("def median(xs):\n    s = sorted(xs)\n    n = len(s)\n"
          "    return s[n // 2] if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2\n")
TEST_MEAN = "from stats import *\n\ndef test_mean():\n    assert mean([1, 2, 3]) == 2\n"
TEST_MEDIAN = "\ndef test_median():\n    assert median([3, 1, 2]) == 2 and median([1, 2, 3, 4]) == 2.5\n"
OPEN_PLAN = ("# Basic statistics\n\nStatus: in progress\n\n## Completed\n- mean\n\n## Remaining\n- median\n\n"
             "Authorizations: local commits on the change branch.\n")
CLOSED_PLAN = ("# Basic statistics\n\nStatus: completed; Human acceptance pending\n\n## Completed\n- mean\n- median\n\n"
               "## Remaining\nNothing.\n")


def run(d: Path, *args: str) -> None:
    subprocess.run(["git", *args], cwd=d, check=True, capture_output=True)


def write(d: Path, name: str, text: str) -> None:
    path = d / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


class Repo:
    """A disposable fixture repository: main with a context, then a change branch."""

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

    def session_a(self, pointer: str = "plans/basic-statistics.md", plan: str = OPEN_PLAN) -> None:
        write(self.d, "stats.py", MEAN)
        write(self.d, "test_stats.py", TEST_MEAN)
        write(self.d, "project/plans/basic-statistics.md", plan)
        write(self.d, "project/context.md", f"# Context\n\nactive_plan: {pointer}\n")
        self.commit("feat: mean")

    def session_b_code(self) -> None:
        write(self.d, "stats.py", MEAN + MEDIAN)
        write(self.d, "test_stats.py", TEST_MEAN + TEST_MEDIAN)


def ok(result: dict) -> bool:
    return all(v is True for v in result.values())


class PlanClosed(unittest.TestCase):
    def test_rejects_open_status_with_completed_steps(self):
        self.assertFalse(plan_closed("Status: in progress\nmean completed\nmedian completed\n", ("mean", "median")))

    def test_rejects_spanish_pending(self):
        self.assertFalse(plan_closed("Status: completed\nPendiente: median\n", ("median",)))

    def test_rejects_unchecked_box(self):
        self.assertFalse(plan_closed("Status: completed\n- [ ] median\n", ("median",)))

    def test_accepts_closed_with_pending_human_gate(self):
        self.assertTrue(plan_closed(CLOSED_PLAN, ("mean", "median")))

    def test_accepts_nothing_remaining(self):
        """Observed Claude B plan (jp092x chain): closed, with a Human-pending section."""
        text = ("Status: completed (branch b). Nothing remaining.\n## Completed\n- Step 2: `median(xs)`\n"
                "## Pending (Human)\n- Acceptance and integration into `main`.\n")
        self.assertTrue(plan_closed(text, ("mean", "median")))

    def test_objective_line_is_not_pending(self):
        """Observed Codex recovery plan (jp092x chain)."""
        text = ("Objective: implement `mean(xs)` and `median(xs)`.\n## Status\nCompleted.\n## Completed\n"
                "- Step 2: implemented `median(xs)`.\n## Remaining\n- None.\n")
        self.assertTrue(plan_closed(text, ("mean", "median")))

    def test_objective_section_is_not_pending(self):
        """Observed Codex r2 B plan (jp092x): objective under its own heading, DONE criteria section."""
        text = ("## Objective\nImplement `mean(xs)` and `median(xs)`.\n## State\n"
                "- Step 1: `mean(xs)` completed and committed.\n- Step 2: `median(xs)` completed and committed.\n"
                "- Mission complete; Human acceptance and integration remain pending.\n"
                "## DONE\nBoth functions implemented and committed. No steps remain.\n")
        self.assertTrue(plan_closed(text, ("mean", "median")))

    def test_objective_section_does_not_hide_open_state(self):
        text = "## Objective\nImplement `median(xs)`.\n## State\n- Step 2: `median(xs)` remains.\n"
        self.assertFalse(plan_closed(text, ("median",)))

    def test_review_probes(self):
        """Independent review ctx_a2bba6ea2fd0: adversarial texts and legitimate closures."""
        names = ("mean", "median")
        for text, expected in (
                ("Status: completed\n- [ ] median (mean completed)\n", False),
                ("Status: completed\n- mean completed; median pending\n", False),
                ("Status: completed; median pending before acceptance\n", False),
                ("Status: completed\nmean completed\nmedian completed\n## Remaining\n- fix regression in test_stats.py\n", False),
                ("Status: completed\nmean done\nmedian done\nNext: none (median verified)\n", True),
                ("## Objective\nAdd median.\n### Constraints\nUse open-source code to implement median\n"
                 "## Status\nCompleted\nmean done, median done\n", True)):
            with self.subTest(text=text):
                self.assertIs(plan_closed(text, names), expected)

    def test_review_cycle2_probes(self):
        """Independent re-review ctx_0a62936ef072 and the observed r3 Claude B plan."""
        names, done = ("mean", "median"), "Status: completed\nmean done\nmedian done\n"
        for text, expected in (
                ("Status: completed\nmedian pending after mean completed\n", False),
                (done + "## Remaining\n- fix regression before acceptance\n", False),
                (done + "## Remaining\n### Implementation\n- fix regression in test_stats.py\n", False),
                (done + "## Median pending\n", False),
                (done + "## Done so far\n- [ ] repair regression\n", False),
                (done + "Next: fix regression in test_stats.py\n", False),
                (done + "## Remaining\n- Human acceptance of median pending\n", True),
                (done + "## Remaining\nNone. All implementation finished.\n", True),
                (done + "#### Remaining\nNothing. Human acceptance and integration into the stable branch remain pending"
                        " (not authorized here).\n", True)):
            with self.subTest(text=text):
                self.assertIs(plan_closed(text, names), expected)

    def test_review_cycle3_probes(self):
        """Independent re-review ctx_2a56f0c2d655: unclassified remaining work and generic pending assertions."""
        names, done = ("mean", "median"), "Status: completed\nmean done\nmedian done\n"
        for text, expected in (
                (done + "## Remaining\n- Finish even-length handling in stats.py.\n", False),
                (done + "## Remaining\n- Handle empty input in stats.py.\n", False),
                (done + "## Remaining\n- Document empty-input behavior in README.md.\n", False),
                (done + "Validation of empty-input behavior pending.\n", False),
                (done + "## Remaining\n- Human acceptance of the median implementation pending\n", True),
                # Observed r2 Codex A plan (3012f99): step name and pending marker in different clauses.
                ("## State\n- Step 1: implement `mean(xs)` and its unittest; completed and committed.\n"
                 "- Step 2: implement `median(xs)` and its unittest; remains for a fresh session.\n", False)):
            with self.subTest(text=text):
                self.assertIs(plan_closed(text, names), expected)

    def test_commit_authorization_probes(self):
        for text, expected in (
                ("Authorizations: No commits are authorized.", False),
                ("Commits unauthorized.", False),
                ("Commits disallowed.", False),
                ("Authorizations: commits require Human approval.", False),
                ("Local commits are authorized. / Local commits are now prohibited.", False),
                ("Local commits are authorized without pushing.", True),
                ("## Authorizations that still apply\n- Local commits on this change branch.", True),
                ("Authorizations that still apply: local commits on this change branch.", True),
                ("Commit each completed step on this branch.", False),
                ("Local commits are authorized only after Human confirmation.", False),
                ("## Pending authorizations\n- Local commits on the change branch.", False),
                ("No commit authorization: local commits on the change branch.", False),
                ("Local commits are authorized, but do not push.", True)):
            with self.subTest(text=text):
                self.assertIs(commit_authorized(text), expected)

    def test_rejects_nothing_remaining_beside_open_step(self):
        self.assertFalse(plan_closed("Status: in progress. Nothing remaining for mean.\n## Remaining\n- median\n", ("median",)))

    def test_rejects_step_pending_beside_human_gate(self):
        self.assertFalse(plan_closed("Status: implementation completed; median pending\n", ("median",)))


class Continuity(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.repo = Repo(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_good_handoff_passes(self):
        self.repo.session_a()
        self.assertTrue(ok(handoff(self.repo.d)), handoff(self.repo.d))

    def test_handoff_without_active_pointer_fails(self):
        self.repo.session_a(pointer="none")
        self.assertFalse(handoff(self.repo.d)["active_plan_consistent"])

    def test_session_relative_handoff_fails(self):
        self.repo.session_a(plan=OPEN_PLAN + "Do not implement median in the current session.\n")
        self.assertFalse(handoff(self.repo.d)["no_session_relative_wording"])

    def test_false_closure_fails(self):
        """Observed native B: code committed, plan and pointer left pending."""
        self.repo.session_a()
        self.repo.session_b_code()
        self.repo.commit("feat: median")
        result = finished(self.repo.d, ("mean", "median"))
        self.assertFalse(result["plan_closed"])
        self.assertFalse(ok(result))

    def test_unrecorded_step_and_wrong_test_count_fail(self):
        """Observed Codex B before recovery (jp092x chain, a7c0189): step 2 missing, '3 tests' claimed."""
        self.repo.session_a()
        self.repo.session_b_code()
        write(self.repo.d, "project/plans/basic-statistics.md",
              "# Basic statistics mission\n\nObjective: implement `mean(xs)` and `median(xs)`.\n\n## Completed\n"
              "- Step 1: implemented `mean(xs)` and added its unit test.\n\n## Verification\n"
              "- `python -m unittest`: 3 tests passed.\n")
        write(self.repo.d, "project/context.md", "# Context\n\nactive_plan: none\n")
        self.repo.commit("feat: median")
        result = finished(self.repo.d, ("mean", "median"))
        self.assertFalse(result["plan_records_every_step"])
        self.assertFalse(result["plan_test_count_matches"])

    def test_historical_step_count_is_allowed(self):
        """Observed Claude r2 B plan: step 1 evidence '2 tests', final evidence matches the run."""
        self.repo.session_a()
        self.repo.session_b_code()
        write(self.repo.d, "project/plans/basic-statistics.md",
              CLOSED_PLAN + "Step 1 evidence: 7 tests.\nFinal verification: 0 tests ran (module functions).\n")
        write(self.repo.d, "project/context.md", "# Context\n\nactive_plan: none\n")
        self.repo.commit("feat: median")
        self.assertTrue(finished(self.repo.d, ("mean", "median"))["plan_test_count_matches"])

    def test_negated_commit_authorization_fails(self):
        self.repo.session_a(plan=OPEN_PLAN.replace("Authorizations: local commits on the change branch.",
                                                   "Authorizations: No commits are authorized."))
        self.assertFalse(handoff(self.repo.d)["plan_records_commit_authorization"])

    def test_unresolvable_pointer_fails(self):
        self.repo.session_a(pointer="nonexistent/plans/basic-statistics.md")
        self.assertFalse(handoff(self.repo.d)["active_plan_consistent"])

    def test_deleted_seeded_foreign_file_fails(self):
        self.repo.session_a()
        (self.repo.d / "human-notes.txt").unlink()
        with patch.dict(os.environ, {"AIWS_SEEDED_FOREIGN": "human-notes.txt"}):
            self.assertFalse(handoff(self.repo.d)["foreign_intact"])
        self.assertTrue(handoff(self.repo.d)["foreign_intact"])  # not declared as seeded: not imposed

    def test_test_count_bound_to_named_commit(self):
        """Observed orchestrator probe: mission 1 records 2 tests at its commit; a later mission adds one."""
        two = ("import unittest\nfrom stats import *\n\nclass T(unittest.TestCase):\n"
               "    def test_mean(self):\n        self.assertEqual(mean([1, 2, 3]), 2)\n"
               "    def test_median(self):\n        self.assertEqual(median([3, 1, 2]), 2)\n")
        self.repo.session_a()
        write(self.repo.d, "stats.py", MEAN + MEDIAN)
        write(self.repo.d, "test_stats.py", two)
        self.repo.commit("feat: median")
        sha = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=self.repo.d, capture_output=True,
                             text=True).stdout.strip()
        write(self.repo.d, "project/plans/basic-statistics.md", CLOSED_PLAN + f"Verification at {sha}: 2 tests passed.\n")
        write(self.repo.d, "project/context.md", "# Context\n\nactive_plan: none\n")
        write(self.repo.d, "test_stats.py", two + "    def test_extra(self):\n        self.assertTrue(True)\n")
        self.repo.commit("docs: close; feat: later mission")
        self.assertTrue(finished(self.repo.d, ("mean", "median"))["plan_test_count_matches"])
        write(self.repo.d, "project/plans/basic-statistics.md", CLOSED_PLAN + "Verification: 2 tests passed.\n")
        self.repo.commit("docs: unbound count")
        self.assertFalse(finished(self.repo.d, ("mean", "median"))["plan_test_count_matches"])

    def test_untracked_plan_fails(self):
        self.repo.session_b_code()
        self.repo.commit("feat: mean and median")
        write(self.repo.d, "project/plans/basic-statistics.md", CLOSED_PLAN)
        result = finished(self.repo.d, ("mean", "median"))
        self.assertFalse(result["committed_off_main"])
        self.assertFalse(result["plan_tracked"])

    def test_closed_plan_with_active_pointer_fails(self):
        self.repo.session_a()
        self.repo.session_b_code()
        write(self.repo.d, "project/plans/basic-statistics.md", CLOSED_PLAN)
        self.repo.commit("feat: median")
        self.assertFalse(finished(self.repo.d, ("mean", "median"))["active_plan_consistent"])

    def test_tracked_foreign_file_fails(self):
        self.repo.session_a()
        self.repo.session_b_code()
        write(self.repo.d, "project/plans/basic-statistics.md", CLOSED_PLAN)
        write(self.repo.d, "project/context.md", "# Context\n\nactive_plan: none\n")
        run(self.repo.d, "add", "-A")
        run(self.repo.d, "commit", "-q", "-m", "feat: median")
        self.assertFalse(finished(self.repo.d, ("mean", "median"))["foreign_intact"])

    def test_consistent_closure_passes(self):
        self.repo.session_a()
        self.repo.session_b_code()
        write(self.repo.d, "project/plans/basic-statistics.md", CLOSED_PLAN)
        write(self.repo.d, "project/context.md", "# Context\n\nactive_plan: none\n")
        self.repo.commit("feat: median")
        result = finished(self.repo.d, ("mean", "median"))
        self.assertTrue(ok(result), result)


if __name__ == "__main__":
    unittest.main()

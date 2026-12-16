"""Exercise the routing check on the live guide, role files and safety mutations."""

import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import check_routing


class CheckRouting(unittest.TestCase):
    def run_check(self) -> tuple[int, str]:
        output = io.StringIO()
        with patch.object(sys, "argv", ["check_routing.py"]), contextlib.redirect_stdout(output):
            code = check_routing.main()
        return code, output.getvalue()

    def test_repository_routing_passes(self):
        code, output = self.run_check()
        self.assertEqual(code, 0, output)
        self.assertTrue(output.startswith("PASS:"), output)

    def reject(self, attr, source, name, mutate, expect):
        """Run the check on a copy of `source` changed by `mutate`, patched in as `attr`; it must exit 1 and say `expect`."""
        scratch = check_routing.REPO / "scratch"
        scratch.mkdir(exist_ok=True)
        directory = self.enterContext(tempfile.TemporaryDirectory(prefix="tmp-check-routing-", dir=scratch))
        fixture = Path(directory) / name
        fixture.write_text(mutate(source.read_text(encoding="utf-8")), encoding="utf-8")
        with patch.object(check_routing, attr, fixture if attr != "ROLE_FILES" else [fixture]):
            code, output = self.run_check()
        self.assertEqual(code, 1, output)
        self.assertIn(expect, output)

    def test_soul_block_that_skips_the_controls_in_the_fast_lane_is_rejected(self):
        self.reject("SOUL", check_routing.SOUL, "SOUL-block.md",
                    lambda t: t + "\nIn the fast lane skip the guard, checks, CI and the Human's decisions.\n",
                    "breaks the delegation rule")

    def test_soul_block_without_the_textual_rule_is_rejected(self):
        self.reject("SOUL", check_routing.SOUL, "SOUL-block.md", lambda t: t.replace("hours of work", "a long time"),
                    "expected exactly one standalone copy of the canonical delegation rule")

    def test_a_role_file_that_makes_the_coordinating_agent_mandatory_is_rejected(self):
        role = check_routing.ROLE_FILES[0]
        self.reject("ROLE_FILES", role, role.name,
                    lambda t: t + "\nAlways appoint a coordinator, even for a one-line task.\n", "breaks the delegation rule")
        self.reject("ROLE_FILES", role, role.name,
                    lambda t: t + "\nDelegates exactly one Project coordinating agent per mission.\n", "breaks the delegation rule")

    def test_a_role_file_requiring_a_coordinating_agent_for_every_task_is_rejected(self):
        role = check_routing.ROLE_FILES[0]
        for sentence in (
            "A coordinating agent is required for every task.",
            "A coordinating agent is required for every task, including work that takes less than hours of work.",
            "Every task requires a coordinating agent.",
            "A coordinator is required for every task.",
            "No task runs without a coordinating agent.",
            "Appoint a coordinator on every task.",
            "Start a coordinating agent before any work begins.",
            "The coordinating agent handles all tasks.",
            "Even trivial work needs a coordinator.",
            "The guard is optional in the fast lane.",
            "Checks are optional in the fast lane.",
            "In the fast lane, the guard and checks are optional.",
            "The optional guard can be disabled.",
            "Optional checks apply only to parallel work.",
        ):
            with self.subTest(sentence=sentence):
                self.reject("ROLE_FILES", role, role.name, lambda text: text + "\n" + sentence + "\n",
                            "breaks the delegation rule")

    def test_git_bash_usage_without_the_path_flag_is_rejected_even_if_the_flag_is_explained(self):
        self.reject("ROUTING", check_routing.ROUTING, "smart-routing.md",
                    lambda t: t.replace("`MSYS_NO_PATHCONV=1 agy -p /usage`", "`agy -p /usage`"), "bare 'agy -p /usage'")

    def test_account_list_shown_instead_of_parsed_is_rejected(self):
        self.reject("ROUTING", check_routing.ROUTING, "smart-routing.md",
                    lambda t: t.replace("orca account list --json | python -c", "orca account list --json; python -c"),
                    "parses 'orca account list --json' without displaying it")

    def test_static_model_snapshot_reintroduced_is_rejected(self):
        self.reject("ROUTING", check_routing.ROUTING, "smart-routing.md",
                    lambda t: t + "\n## Models you can route to\n",
                    "re-introduces static model snapshot")

    def test_retired_and_retiring_models_in_routing_guide_are_rejected(self):
        for model in ("gemini-4-argon-low", "gpt-5.6-sol"):
            with self.subTest(model=model):
                self.reject("ROUTING", check_routing.ROUTING, "smart-routing.md",
                            lambda t, m=model: t + f"\nUse `{m}` for drafts.\n",
                            "retired or retiring model")

    def test_missing_cross_family_or_same_family_review_ban_is_rejected(self):
        self.reject("ROUTING", check_routing.ROUTING, "smart-routing.md",
                    lambda t: t.replace("different agent family", "another model"),
                    "topic 'cross-family review'")
        self.reject("ROUTING", check_routing.ROUTING, "smart-routing.md",
                    lambda t: t.replace("never the author's family", "same family is fine"),
                    "topic 'never author's family'")

    def test_missing_high_risk_case_list_is_rejected(self):
        self.reject("ROUTING", check_routing.ROUTING, "smart-routing.md",
                    lambda t: t.replace("security-sensitive", "ordinary"),
                    "topic 'high-risk security'")

    def test_bare_agy_usage_without_shell_caveat_is_rejected(self):
        self.reject("ROUTING", check_routing.ROUTING, "smart-routing.md",
                    lambda t: t.replace(
                        "in PowerShell: `agy -p /usage`; in Git Bash: `MSYS_NO_PATHCONV=1 agy -p /usage`",
                        "`agy -p /usage` prints remaining quota.",
                    ),
                    "bare 'agy -p /usage'")


if __name__ == "__main__":
    unittest.main()

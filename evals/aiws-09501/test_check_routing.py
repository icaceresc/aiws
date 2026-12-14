"""Exercise the routing check on the actual table and a copy with an unknown model."""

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
        hoe = check_routing.ROLE_FILES[0]
        self.reject("ROLE_FILES", hoe, "head-of-engineering.md",
                    lambda t: t + "\nAlways appoint a coordinator, even for a one-line task.\n", "breaks the delegation rule")
        self.reject("ROLE_FILES", hoe, "head-of-engineering.md",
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

    def test_model_missing_from_catalog_is_rejected(self):
        scratch = check_routing.REPO / "scratch"
        scratch.mkdir(exist_ok=True)
        directory = self.enterContext(tempfile.TemporaryDirectory(prefix="tmp-check-routing-", dir=scratch))
        fixture = Path(directory) / "smart-routing.md"
        table = check_routing.ROUTING.read_text(encoding="utf-8")
        marker = "| Mechanical edits"
        row = next(line for line in table.splitlines() if line.startswith(marker))
        fixture.write_text(table.replace(row, row.removesuffix("|") + " `gpt-unknown-fixture` |", 1), encoding="utf-8")

        with patch.object(check_routing, "ROUTING", fixture):
            code, output = self.run_check()
        self.assertEqual(code, 1, output)
        self.assertIn("FAIL gpt-unknown-fixture: not in the Codex catalog", output)

    def test_bare_agy_usage_without_shell_caveat_is_rejected(self):
        scratch = check_routing.REPO / "scratch"
        scratch.mkdir(exist_ok=True)
        directory = self.enterContext(tempfile.TemporaryDirectory(prefix="tmp-check-routing-", dir=scratch))
        fixture = Path(directory) / "smart-routing.md"
        table = check_routing.ROUTING.read_text(encoding="utf-8")
        marker = "- **Antigravity:**"
        row = next(line for line in table.splitlines() if line.startswith(marker))
        fixture.write_text(
            table.replace(row, "- **Antigravity:** `agy -p /usage` prints remaining quota.", 1),
            encoding="utf-8",
        )

        with patch.object(check_routing, "ROUTING", fixture):
            code, output = self.run_check()
        self.assertEqual(code, 1, output)
        self.assertIn("bare 'agy -p /usage'", output)


if __name__ == "__main__":
    unittest.main()

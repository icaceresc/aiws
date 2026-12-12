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

    def test_soul_block_without_the_fast_lane_is_rejected(self):
        scratch = check_routing.REPO / "scratch"
        scratch.mkdir(exist_ok=True)
        directory = self.enterContext(tempfile.TemporaryDirectory(prefix="tmp-check-routing-", dir=scratch))
        fixture = Path(directory) / "SOUL-block.md"
        soul = check_routing.SOUL.read_text(encoding="utf-8")
        fixture.write_text(soul.replace("Fast lane", "Mission lane"), encoding="utf-8")
        with patch.object(check_routing, "SOUL", fixture):
            code, output = self.run_check()
        self.assertEqual(code, 1, output)
        self.assertIn("fast lane", output)

    def test_a_role_file_that_makes_the_coordinating_agent_mandatory_is_rejected(self):
        scratch = check_routing.REPO / "scratch"
        scratch.mkdir(exist_ok=True)
        directory = self.enterContext(tempfile.TemporaryDirectory(prefix="tmp-check-routing-", dir=scratch))
        fixture = Path(directory) / "head-of-engineering.md"
        text = check_routing.ROLE_FILES[0].read_text(encoding="utf-8")
        fixture.write_text(text + "\nDelegates exactly one Project coordinating agent per mission.\n", encoding="utf-8")
        with patch.object(check_routing, "ROLE_FILES", [fixture]):
            code, output = self.run_check()
        self.assertEqual(code, 1, output)
        self.assertIn("mandatory", output)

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

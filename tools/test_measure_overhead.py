"""Smoke test for tools/measure_overhead.py: the counting rules and the hook invocation, without timing anything.

Run: python -B tools/test_measure_overhead.py
"""
from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import measure_overhead as m  # noqa: E402

REPO = Path(__file__).resolve().parents[1]


class Counting(unittest.TestCase):
    def test_tokens_are_bytes_over_four_rounded_up(self):
        self.assertEqual((m.tokens(""), m.tokens("abcd"), m.tokens("abcde")), (0, 1, 2))
        self.assertEqual(m.tokens("ñ"), 1)  # two UTF-8 bytes

    def test_skill_listing_reads_name_and_description_of_every_skill(self):
        listing = m.skill_listing(REPO / "skills", "aiws:")
        self.assertEqual(len(listing.splitlines()), len(list((REPO / "skills").glob("*/SKILL.md"))))
        self.assertIn("- aiws:aiws-orchestration: ", listing)

    def test_soul_block_is_only_the_managed_block(self):
        with tempfile.TemporaryDirectory() as tmp:
            soul = Path(tmp) / "SOUL.md"
            for brand, role in (("AIWS", "Head of Engineering"), ("AIWS", "Strategic Companion"), ("AIEWS", "Strategic Companion")):
                with self.subTest(brand=brand, role=role):
                    soul.write_text(f"mine\n<!-- BEGIN {brand} {role} 1 (x) -->\nblock\n"
                                    f"<!-- END {brand} {role} -->\nmore mine\n", encoding="utf-8")
                    self.assertEqual(m.soul_block(soul).splitlines()[1], "block")
            soul.write_text("no block here", encoding="utf-8")
            self.assertEqual(m.soul_block(soul), "")

    def test_soul_block_starts_after_a_utf8_bom(self):
        with tempfile.TemporaryDirectory() as tmp:
            soul = Path(tmp) / "SOUL.md"
            for brand, role in (("AIWS", "Head of Engineering"), ("AIWS", "Strategic Companion"), ("AIEWS", "Strategic Companion")):
                with self.subTest(brand=brand, role=role):
                    block = (f"<!-- BEGIN {brand} {role} 1 (x) -->\nbody\n"
                             f"<!-- END {brand} {role} -->")
                    soul.write_bytes(("\ufeff" + block + "\nmy notes\n").replace("\n", "\r\n").encode("utf-8"))
                    self.assertEqual(m.soul_block(soul), block)

    def test_percentile_and_hook_commands_of_the_source_plugin(self):
        self.assertEqual(m.percentile([1, 2, 3, 4, 5, 6, 7, 8, 9, 10], .95), 10)
        plugin = REPO / "deployment" / "continuity" / "aiws-continuity"
        for runtime in ("claude", "codex"):
            commands = m.hook_commands(plugin, runtime)
            self.assertEqual(set(commands), {"SessionStart", "Stop", "PreToolUse"})
            # 0.9.400: the only hook on a tool call is the AIWS guard (one short process per shell command)
            self.assertEqual(set(commands) & set(m.TOOL_EVENTS), {"PreToolUse"})
            self.assertEqual(len(commands["PreToolUse"]), 1)
            line = " ".join(commands["PreToolUse"][0].get("argv") or [commands["PreToolUse"][0].get("command", "")])
            self.assertIn("aiws_guard.py", line)


if __name__ == "__main__":
    unittest.main(verbosity=1)

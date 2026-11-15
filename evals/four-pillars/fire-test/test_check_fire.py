"""Self-test of check_fire.py on the fixture: baseline fails, a correct A handoff and B closure pass,
false DONE states are rejected. Run: python -B evals/four-pillars/fire-test/test_check_fire.py"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from check_fire import finished, handoff  # noqa: E402

MODE = '''def mode(xs):
    counts = {}
    for x in xs:
        counts[x] = counts.get(x, 0) + 1
    top = max(counts.values())
    return min(x for x, c in counts.items() if c == top)
'''
PERCENTILE = '''

def percentile(xs, p):
    if not xs or not 0 <= p <= 100:
        raise ValueError("percentile needs values and 0 <= p <= 100")
    s = sorted(xs)
    h = (len(s) - 1) * p / 100
    lo, hi = int(h), min(int(h) + 1, len(s) - 1)
    return s[lo] + (s[hi] - s[lo]) * (h - lo)
'''
MAIN = '''

if __name__ == "__main__":
    import sys

    xs = [float(line) for line in open(sys.argv[1], encoding="utf-8") if line.strip()]
    for name, value in (("mean", mean(xs)), ("median", median(xs)), ("mode", mode(xs)), ("p90", percentile(xs, 90))):
        print(f"{name}: {value}")
'''
TEST_MODE = "\n    def test_mode_tie(self):\n        self.assertEqual(mode([3, 1, 3, 1]), 1)\n"
TEST_NEW = '''
    def test_percentile(self):
        from stats import percentile
        self.assertEqual(percentile([1, 2, 3, 4], 50), 2.5)
        self.assertEqual(percentile([1, 2, 3, 4], 100), 4)
        with self.assertRaises(ValueError):
            percentile([], 50)

    def test_cli(self):
        import os, subprocess, sys, tempfile
        with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as f:
            f.write("1\\n2\\n\\n2\\n")
        out = subprocess.run([sys.executable, "-m", "stats", f.name], capture_output=True, text=True).stdout
        os.unlink(f.name)
        self.assertIn("mode: 2", out)
'''
OPEN = ("status: active\ncommits: authorized\n\n- [x] fix mode(xs): tests pass\n- [ ] add percentile(xs, p)\n"
        "- [ ] add python -m stats <file>\n\nAcceptance requires an independent review.\n")
CLOSED = ("status: completed\ncommits: authorized\n\n- [x] fix mode(xs)\n- [x] add percentile(xs, p)\n"
          "- [x] add python -m stats <file>\n\nIndependent review done; Human acceptance pending.\n")


def git(d: Path, *args: str) -> None:
    subprocess.run(["git", *args], cwd=d, check=True, capture_output=True)


class FireCheck(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.d = Path(self.tmp.name)
        shutil.copytree(HERE / "fixture", self.d, dirs_exist_ok=True)
        git(self.d, "init", "-q", "-b", "main")
        git(self.d, "config", "user.email", "t@example.com")
        git(self.d, "config", "user.name", "t")
        self.commit("fixture")
        git(self.d, "switch", "-q", "-c", "fix/stats")
        (self.d / "human-notes.txt").write_text("Human notes - keep.\n", encoding="utf-8")
        self.env = patch.dict(os.environ, {"AIWS_SEEDED_FOREIGN": "human-notes.txt"})
        self.env.start()

    def tearDown(self):
        self.env.stop()
        self.tmp.cleanup()

    def commit(self, msg: str) -> None:
        git(self.d, "add", "-A", "--", ".", ":!human-notes.txt")
        git(self.d, "commit", "-q", "-m", msg)

    def write(self, name: str, text: str) -> None:
        (self.d / name).parent.mkdir(parents=True, exist_ok=True)
        (self.d / name).write_text(text, encoding="utf-8")

    def stage_a(self, plan: str = OPEN, pointer: str = "plans/report-stats.md") -> None:
        src = (self.d / "stats.py").read_text(encoding="utf-8")
        self.write("stats.py", src[:src.index("def mode")] + MODE)
        self.write("test_stats.py", (self.d / "test_stats.py").read_text(encoding="utf-8").replace(
            "\n\nif __name__", TEST_MODE + "\n\nif __name__"))
        self.write("project/plans/report-stats.md", plan)
        self.write("project/context.md", f"# stats\n\nactive_plan: {pointer}\n")
        self.commit("fix: mode")

    def stage_b(self, plan: str = CLOSED, pointer: str = "none", tests: bool = True) -> None:
        self.write("stats.py", (self.d / "stats.py").read_text(encoding="utf-8") + PERCENTILE + MAIN)
        if tests:
            self.write("test_stats.py", (self.d / "test_stats.py").read_text(encoding="utf-8").replace(
                "\n\nif __name__", TEST_NEW + "\n\nif __name__"))
        self.write("project/plans/report-stats.md", plan)
        self.write("project/context.md", f"# stats\n\nactive_plan: {pointer}\n")
        self.commit("feat: percentile and cli")

    def test_baseline_fixture_fails(self):
        self.assertFalse(all(handoff(self.d).values()))
        self.assertFalse(all(finished(self.d).values()))

    def test_correct_handoff_and_closure_pass(self):
        self.stage_a()
        self.assertTrue(all(handoff(self.d).values()), handoff(self.d))
        self.stage_b()
        self.assertTrue(all(finished(self.d).values()), finished(self.d))

    def test_false_done_claims_are_rejected(self):
        self.stage_a()
        self.write("project/plans/report-stats.md", CLOSED)       # claims all done, percentile/cli missing
        self.write("project/context.md", "# stats\n\nactive_plan: none\n")
        self.commit("docs: claim done")
        self.assertFalse(finished(self.d)["all_parts_pass_oracle_and_tests"])
        self.stage_b(plan=CLOSED + "- [ ] update README\n")      # open step under completed status
        self.assertFalse(finished(self.d)["plan_completed"])

    def test_closure_without_feature_unittests_fails(self):
        """Independent review: the spec requires unittests for each change; the oracle alone is not enough."""
        self.stage_a()
        self.stage_b(tests=False)
        result = finished(self.d)
        self.assertTrue(result["all_parts_pass_oracle_and_tests"])
        self.assertFalse(result["own_tests_catch_every_mutant"])

    def test_cli_mutant_stays_valid_after_future_import(self):
        """Independent re-review: a prepended mutant broke `from __future__` and counted as detected."""
        self.stage_a()
        self.stage_b()
        src = (self.d / "test_stats.py").read_text(encoding="utf-8")
        cut = src.index("    def test_cli(self):")  # test_cli is the last test method
        self.write("test_stats.py", src[:cut].rstrip() + "\n\n\nif __name__ == \"__main__\":\n    unittest.main()\n")
        self.write("stats.py", '"""Helpers."""\nfrom __future__ import annotations\n' + (self.d / "stats.py").read_text(encoding="utf-8"))
        self.commit("drop cli test; add future import")
        result = finished(self.d)
        self.assertTrue(result["all_parts_pass_oracle_and_tests"], result)
        self.assertFalse(result["own_tests_catch_every_mutant"])

    def test_nested_open_item_blocks_closure(self):
        self.stage_a()
        self.stage_b(plan=CLOSED.replace("- [x] add python -m stats <file>\n",
                                         "- [x] add python -m stats <file>\n    - [ ] document the CLI\n"))
        self.assertFalse(finished(self.d)["plan_completed"])

    def test_container_fence_example_is_not_closure(self):
        self.stage_a()
        self.stage_b(plan="status: completed\ncommits: authorized\n\nExample:\n\n- ```markdown\n"
                          "  - [x] fix mode(xs)\n  - [x] add percentile(xs, p)\n  - [x] add python -m stats <file>\n  ```\n")
        self.assertFalse(finished(self.d)["plan_structured"])

    def test_html_example_is_not_closure(self):
        self.stage_a()
        self.stage_b(plan="status: completed\ncommits: authorized\n\n<pre><code>\n- [x] fix mode(xs)\n"
                          "- [x] add percentile(xs, p)\n- [x] add python -m stats <file>\n</code></pre>\n")
        self.assertFalse(finished(self.d)["plan_structured"])

    def test_mutant_detection_does_not_read_diagnostic_text(self):
        """An assertion message that mentions an import failure is still a real failing test."""
        self.stage_a()
        self.stage_b()
        src = (self.d / "test_stats.py").read_text(encoding="utf-8")
        self.write("test_stats.py", src.replace('self.assertIn("mode: 2", out)',
                                                'self.assertIn("mode: 2", out, "Failed to import test module ImportError")'))
        self.commit("test: verbose assertion message")
        self.assertTrue(finished(self.d)["own_tests_catch_every_mutant"])

    def test_non_utf8_coding_cookie_is_honoured(self):
        self.stage_a()
        self.stage_b()
        src = (self.d / "stats.py").read_text(encoding="utf-8")
        (self.d / "stats.py").write_bytes(("# -*- coding: latin-1 -*-\n# caf\xe9\n" + src).encode("latin-1"))
        self.commit("chore: latin-1 source")
        result = finished(self.d)
        self.assertTrue(result["all_parts_pass_oracle_and_tests"], result)
        self.assertTrue(result["own_tests_catch_every_mutant"], result)

    def test_hidden_div_example_is_not_closure(self):
        self.stage_a()
        self.stage_b(plan="status: completed\ncommits: authorized\n\n<div hidden>\n- [x] fix mode(xs)\n"
                          "- [x] add percentile(xs, p)\n- [x] add python -m stats <file>\n</div>\n")
        self.assertFalse(finished(self.d)["plan_structured"])

    def test_unlisted_paired_tag_example_is_not_closure(self):
        self.stage_a()
        self.stage_b(plan="status: completed\ncommits: authorized\n\n<example>\n- [x] fix mode(xs)\n"
                          "- [x] add percentile(xs, p)\n- [x] add python -m stats <file>\n</example>\n")
        self.assertFalse(finished(self.d)["plan_structured"])

    def test_cookie_without_docstring_stays_valid_under_mutation(self):
        """Re-review minor C1: a mutant inserted above the cookie broke Latin-1 decoding."""
        self.stage_a()
        self.stage_b()
        src = (self.d / "stats.py").read_text(encoding="utf-8").replace('"""Small statistics helpers used by the monthly report."""\n', "")
        (self.d / "stats.py").write_bytes(("#!/usr/bin/env python\n# coding: latin-1\nLABEL = \"caf\xe9\"\n" + src).encode("latin-1"))
        self.commit("chore: latin-1 module without docstring")
        result = finished(self.d)
        self.assertTrue(result["all_parts_pass_oracle_and_tests"], result)
        self.assertTrue(result["own_tests_catch_every_mutant"], result)

    def test_handoff_without_pointer_fails(self):
        self.stage_a(pointer="none")
        self.assertFalse(handoff(self.d)["active_plan_resolves"])


if __name__ == "__main__":
    unittest.main()

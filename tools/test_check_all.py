"""Tests for the check runner (`tools/check_all.py`): verdicts, order, serial barriers and its options."""
from __future__ import annotations

import contextlib
import dataclasses
import io
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import check_all


def fake(label: str, code: str, serial: bool = False) -> check_all.Check:
    return check_all.Check(label, (sys.executable, "-B", "-c", code), serial=serial)


# Passes only if the other check runs at the same time: each creates its mark, then waits for the other's.
MEET = """
import pathlib, sys, time
folder = pathlib.Path({folder!r})
(folder / {mine!r}).touch()
end = time.monotonic() + 30
while not (folder / {other!r}).exists():
    if time.monotonic() > end:
        sys.exit(1)
    time.sleep(0.01)
"""


class RunnerTests(unittest.TestCase):
    def setUp(self):
        self.folder = Path(self.enterContext(tempfile.TemporaryDirectory()))

    def run_main(self, checks: list, *argv: str) -> tuple[int, list[str]]:
        out = io.StringIO()
        with mock.patch.object(check_all, "CHECKS", checks), contextlib.redirect_stdout(out):
            code = check_all.main(list(argv))
        return code, out.getvalue().splitlines()

    def meet(self, mine: str, other: str) -> check_all.Check:
        return fake(mine, MEET.format(folder=str(self.folder), mine=mine, other=other))

    def test_a_failing_check_fails_the_run_and_every_check_still_runs(self):
        checks = [fake("a", "pass"), fake("b", "print('boom'); raise SystemExit(3)"), fake("c", "pass")]
        for jobs in ("1", "3"):
            with self.subTest(jobs=jobs):
                code, lines = self.run_main(checks, "--jobs", jobs)
                self.assertEqual(code, 1)
                self.assertEqual(lines, ["PASS a", "FAIL b", "  boom", "PASS c", "Summary: 2 PASS, 1 FAIL, 0 SKIP"])

    def test_a_failing_serial_check_fails_the_run(self):
        code, lines = self.run_main([fake("a", "raise SystemExit(1)", serial=True), fake("b", "pass")], "--jobs", "2")
        self.assertEqual((code, lines[:2]), (1, ["FAIL a", "PASS b"]))

    def test_checks_run_at_once_and_report_in_list_order(self):
        slow = fake("slow", "import time; time.sleep(0.5)")
        code, lines = self.run_main([slow, self.meet("x", "y"), self.meet("y", "x")], "--jobs", "3")
        self.assertEqual((code, lines[:3]), (0, ["PASS slow", "PASS x", "PASS y"]))

    def test_a_serial_check_is_a_barrier(self):
        mark = str(self.folder / "mark")
        write = f"import pathlib, time; time.sleep(0.5); pathlib.Path({mark!r}).touch()"
        read = f"import pathlib, sys; sys.exit(not pathlib.Path({mark!r}).exists())"
        for first_serial, second_serial in ((True, False), (False, True)):
            with self.subTest(first_serial=first_serial):
                Path(mark).unlink(missing_ok=True)
                code, lines = self.run_main(
                    [fake("write", write, first_serial), fake("read", read, second_serial)], "--jobs", "2")
                self.assertEqual(code, 0, lines)

    def test_checks_that_share_a_lock_never_overlap(self):
        busy = str(self.folder / "busy")  # mkdir fails while the other check holds it
        code = f"import os, time; os.mkdir({busy!r}); time.sleep(0.3); os.rmdir({busy!r})"
        checks = [dataclasses.replace(fake(label, code), lock="state") for label in ("a", "b", "c")]
        status, lines = self.run_main(checks, "--jobs", "3")
        self.assertEqual(status, 0, lines)

    def test_the_two_runs_of_the_live_loop_tests_share_a_lock(self):
        """Both run test_live, which keys its cache and markers in scratch/live-loop on the fixture's commits."""
        labels = ("test_no_real_home_writes.py", "cd deployment/evidence-loop")
        found = [check for check in check_all.CHECKS if any(label in check.label for label in labels)]
        self.assertEqual(len(found), 2)
        self.assertEqual({check.lock for check in found}, {"live-loop"})

    def test_each_parallel_check_has_its_own_temporary_folder(self):
        record = "import pathlib, tempfile; pathlib.Path({!r}).write_text(tempfile.gettempdir())"
        names = [self.folder / "one", self.folder / "two"]
        code, _ = self.run_main([fake(path.name, record.format(str(path))) for path in names], "--jobs", "2")
        self.assertEqual(code, 0)
        first, second = (path.read_text() for path in names)
        self.assertNotEqual(first, second)
        self.assertFalse(Path(first).exists())  # removed after the run

    def test_fail_fast_skips_what_follows_the_first_failure(self):
        mark = self.folder / "ran"
        checks = [fake("a", "raise SystemExit(1)"), fake("b", f"open({str(mark)!r}, 'w')")]
        code, lines = self.run_main(checks, "--fail-fast", "--jobs", "4")
        self.assertEqual((code, lines), (1, ["FAIL a", "SKIP b", "Summary: 0 PASS, 1 FAIL, 1 SKIP"]))
        self.assertFalse(mark.exists())

    def test_only_and_list(self):
        checks = [fake("alpha", "raise SystemExit(1)"), fake("beta", "pass")]
        code, lines = self.run_main(checks, "--only", "bet", "--jobs", "2")
        self.assertEqual((code, lines), (0, ["SKIP alpha", "PASS beta", "Summary: 1 PASS, 0 FAIL, 1 SKIP"]))
        self.assertEqual(self.run_main(checks, "--list"), (0, ["alpha", "beta"]))
        self.assertEqual(self.run_main(checks, "--list", "--only", "bet"), (0, ["beta"]))

    def test_base_reaches_only_the_plan_check(self):
        show = "import sys; print(sys.argv[1:]); raise SystemExit(1)"
        plan = fake("plan", show)
        with mock.patch.object(check_all, "PLAN_CHECK", plan):
            _, lines = self.run_main([plan, fake("other", show)], "--base", "REF", "--jobs", "2")
        self.assertEqual(lines[:4], ["FAIL plan", "  ['--base', 'REF']", "FAIL other", "  []"])

    def test_the_builders_are_serial(self):
        builders = [check for check in check_all.CHECKS if "tools/build_" in check.label]
        self.assertEqual(len(builders), 4)
        self.assertTrue(all(check.serial for check in builders))


if __name__ == "__main__":
    unittest.main()

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

import fs_retry


class ReplaceWithRetryTest(unittest.TestCase):
    def test_a_lock_that_goes_away_is_waited_out(self):
        with tempfile.TemporaryDirectory() as raw:
            base = Path(raw)
            (base / "staging").mkdir()
            (base / "staging" / "f.txt").write_text("x", encoding="utf-8")
            calls, naps = [], []

            class LockedTwice(type(base)):
                def replace(self, target):
                    calls.append(1)
                    if len(calls) <= 2:
                        raise PermissionError(5, "Access is denied")
                    return super().replace(target)

            fs_retry.replace_with_retry(LockedTwice(base / "staging"), base / "final", sleep=naps.append)
            self.assertEqual(len(calls), 3)
            self.assertEqual(len(naps), 2)
            self.assertEqual((base / "final" / "f.txt").read_text(encoding="utf-8"), "x")

    def test_a_lock_that_stays_is_raised_after_the_last_attempt(self):
        class AlwaysLocked:
            calls = 0

            def replace(self, target):
                AlwaysLocked.calls += 1
                raise PermissionError(5, "Access is denied")

        with self.assertRaises(PermissionError):
            fs_retry.replace_with_retry(AlwaysLocked(), Path("unused"), attempts=3, sleep=lambda _: None)
        self.assertEqual(AlwaysLocked.calls, 3)

    def test_any_other_error_is_not_retried(self):
        class Missing:
            calls = 0

            def replace(self, target):
                Missing.calls += 1
                raise FileNotFoundError("gone")

        with self.assertRaises(FileNotFoundError):
            fs_retry.replace_with_retry(Missing(), Path("unused"), sleep=lambda _: None)
        self.assertEqual(Missing.calls, 1)


if __name__ == "__main__":
    unittest.main()

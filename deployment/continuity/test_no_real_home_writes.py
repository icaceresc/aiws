"""Regression test: the test suites of the AIEWS hooks never write outside their isolated roots (0.9.500 step 5).

Run: python -B deployment/continuity/test_no_real_home_writes.py

Each suite runs in a subprocess whose user home (HOME, USERPROFILE) is a fake folder holding an AIEWS home (`.aiews/`),
with AIEWS_HOME unset. A test that loses its isolated AIEWS_HOME then falls back to that fake home, exactly as it would
fall back to the real one; this test fails if any suite leaves anything new there (the event record, the guard log or
any other file). It found the step-4 size test that dropped the test AIEWS_HOME.
"""
from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
SUITES = [HERE / name for name in ("test_aiews_events.py", "test_aiews_continuity.py", "test_aiews_guard.py",
                                   "test_aiews_report.py")]


def inventory(root: Path) -> list[str]:
    return sorted(p.relative_to(root).as_posix() for p in root.rglob("*"))


class NoRealHomeWrites(unittest.TestCase):
    def test_suites_write_nothing_into_the_default_aiews_home(self):
        with tempfile.TemporaryDirectory() as tmp:
            fake = Path(tmp) / "user"
            (fake / ".aiews").mkdir(parents=True)  # an existing AIEWS home, as on an installed machine
            before = inventory(fake)
            env = {k: v for k, v in os.environ.items() if not k.startswith("AIEWS_")}
            env.update(HOME=str(fake), USERPROFILE=str(fake))
            for suite in SUITES:
                done = subprocess.run([sys.executable, "-B", str(suite)], env=env, capture_output=True, text=True,
                                      timeout=900, cwd=str(HERE.parents[1]))
                self.assertEqual(done.returncode, 0, f"{suite.name}:\n{done.stdout[-2000:]}{done.stderr[-4000:]}")
                self.assertEqual(inventory(fake), before, f"{suite.name} wrote into the default AIEWS home")


if __name__ == "__main__":
    unittest.main(verbosity=1)

"""Test for tools/retain_previous_plugins.py with a fake Codex home and a fake upgrade (no real Codex, no network).

Run: python -B tools/test_retain_previous_plugins.py
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import unittest
from pathlib import Path
from unittest import mock

REPO = Path(__file__).resolve().parents[1]
TOOL = REPO / "tools" / "retain_previous_plugins.py"
UPGRADE = (
    "import shutil, sys, time\n"
    "from pathlib import Path\n"
    "cache = Path(sys.argv[1])\n"
    "for plugin in ('aiews', 'aiews-continuity'):\n"
    "    old = cache / plugin / '0.9.301'\n"
    "    shutil.rmtree(old)  # what Codex does to the previous version\n"
    "    new = cache / plugin / '0.9.302' / 'hooks'\n"
    "    new.mkdir(parents=True)\n"
    "    (new / 'aiews_hook.py').write_text('new', encoding='utf-8')\n"
    "time.sleep(0.4)\n"
)


class Retain(unittest.TestCase):
    def setUp(self):
        scratch = REPO / "scratch"
        scratch.mkdir(exist_ok=True)
        self.tmp = Path(tempfile.mkdtemp(prefix="tmp-retain-test-", dir=scratch))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.home = self.tmp / "codex-home"
        self.cache = self.home / "plugins" / "cache" / "aiews-local"
        for plugin in ("aiews", "aiews-continuity"):
            hooks = self.cache / plugin / "0.9.301" / "hooks"
            hooks.mkdir(parents=True)
            (hooks / "aiews_continuity.py").write_text("old " + plugin, encoding="utf-8")

    def run_tool(self, *command: str) -> subprocess.CompletedProcess:
        return subprocess.run([sys.executable, "-B", str(TOOL), "--codex-home", str(self.home), "--poll-ms", "2",
                               "--", *command], capture_output=True, text=True, timeout=60)

    def test_old_folders_are_back_and_never_missing_for_long(self):
        old = [self.cache / p / "0.9.301" / "hooks" / "aiews_continuity.py" for p in ("aiews", "aiews-continuity")]
        gaps, stop = [], threading.Event()

        def probe():  # how long is an old hook script missing while the upgrade runs
            missing_since = None
            while not stop.is_set():
                missing = not all(f.exists() for f in old)
                now = time.monotonic()
                if missing and missing_since is None:
                    missing_since = now
                if not missing and missing_since is not None:
                    gaps.append(now - missing_since)
                    missing_since = None
                time.sleep(0.001)

        thread = threading.Thread(target=probe)
        thread.start()
        done = self.run_tool(sys.executable, "-c", UPGRADE, str(self.cache))
        stop.set()
        thread.join()
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertTrue(all(f.is_file() for f in old), "old hook scripts must be callable after the upgrade")
        self.assertEqual(old[1].read_text(encoding="utf-8"), "old aiews-continuity")
        self.assertTrue((self.cache / "aiews-continuity" / "0.9.302" / "hooks" / "aiews_hook.py").is_file())
        self.assertIn("restored 2 time(s)", done.stdout)
        self.assertIn("old versions kept for open sessions", done.stdout)
        self.assertIn("0.9.301", done.stdout.split("old versions kept")[1])
        self.assertLess(max(gaps or [0]), 0.1, gaps)  # milliseconds in practice; never a whole install
        self.assertFalse(list((REPO / "scratch").glob("tmp-retain-????????")), "the snapshot folder is removed")

    def test_a_folder_left_half_deleted_is_made_whole(self):
        half = (
            "import sys\n"
            "from pathlib import Path\n"
            "f = Path(sys.argv[1]) / 'aiews-continuity' / '0.9.301' / 'hooks' / 'aiews_continuity.py'\n"
            "f.unlink()  # the directory stays, a hook script is gone\n"
        )
        done = self.run_tool(sys.executable, "-c", half, str(self.cache))
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        script = self.cache / "aiews-continuity" / "0.9.301" / "hooks" / "aiews_continuity.py"
        self.assertEqual(script.read_text(encoding="utf-8"), "old aiews-continuity")
        self.assertFalse(list((self.home / "plugins").glob(".aiews-retain-*")), "the stages are removed")

    def test_a_folder_left_incomplete_is_completed_while_the_command_still_runs(self):
        lingering = (
            "import sys, time\n"
            "from pathlib import Path\n"
            "f = Path(sys.argv[1]) / 'aiews-continuity' / '0.9.301' / 'hooks' / 'aiews_continuity.py'\n"
            "f.unlink()\n"
            "time.sleep(1.5)\n"
            "sys.exit(0 if f.is_file() else 9)  # the watcher completed it long before the command ended\n"
        )
        done = self.run_tool(sys.executable, "-c", lingering, str(self.cache))
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)

    def test_a_rerun_with_the_active_version_present_lists_nothing_for_deletion(self):
        for plugin in ("aiews", "aiews-continuity"):
            (self.cache / plugin / "0.9.302" / "hooks").mkdir(parents=True)  # the active version, from an earlier install
            (self.cache / plugin / "0.9.302" / "hooks" / "aiews_hook.py").write_text("new", encoding="utf-8")
        done = self.run_tool(sys.executable, "-c", "pass")  # the install finds everything current and changes nothing
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertIn("no previous version to keep", done.stdout)
        self.assertNotIn("delete them once", done.stdout)

    def test_repair_never_overwrites_a_file_the_updater_changed(self):
        other = self.cache / "aiews-continuity" / "0.9.301" / "hooks" / "other.py"
        other.write_text("old", encoding="utf-8")
        script = (
            "import sys, time\n"
            "from pathlib import Path\n"
            "hooks = Path(sys.argv[1]) / 'aiews-continuity' / '0.9.301' / 'hooks'\n"
            "(hooks / 'aiews_continuity.py').unlink()\n"
            "(hooks / 'other.py').write_text('changed by the updater', encoding='utf-8')\n"
            "time.sleep(1.0)  # long enough for the watcher to complete the folder\n"
        )
        done = self.run_tool(sys.executable, "-c", script, str(self.cache))
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertEqual(other.read_text(encoding="utf-8"), "changed by the updater")  # kept
        self.assertTrue((other.parent / "aiews_continuity.py").is_file())  # the lost one is back

    def test_homes_are_the_system_home_the_exported_one_and_orcas_each_once(self):
        sys.path.insert(0, str(REPO / "tools"))
        import retain_previous_plugins as tool
        system, managed = self.tmp / "u" / ".codex", self.tmp / "appdata" / "orca" / "codex-accounts" / "abc" / "home"
        system.mkdir(parents=True)
        managed.mkdir(parents=True)
        env = {"USERPROFILE": str(self.tmp / "u"), "HOME": str(self.tmp / "u"), "APPDATA": str(self.tmp / "appdata"),
               "CODEX_HOME": str(managed)}  # a Codex or Orca session exports the managed home as CODEX_HOME
        with mock.patch.dict(os.environ, env):
            homes = [str(h) for h in tool.default_homes()]
        self.assertEqual(sorted(homes), sorted([str(system), str(managed)]))  # both, and the managed one only once

    def test_the_command_exit_code_is_returned_and_nothing_is_written_into_an_existing_folder(self):
        marker = self.cache / "aiews" / "0.9.301" / "hooks" / "aiews_continuity.py"
        done = self.run_tool(sys.executable, "-c", "import sys; sys.exit(7)")
        self.assertEqual(done.returncode, 7)
        self.assertEqual(marker.read_text(encoding="utf-8"), "old aiews")  # untouched
        self.assertIn("restored 0 time(s)", done.stdout)
        self.assertIn("no previous version to keep", done.stdout)  # the active version is never listed for deletion


if __name__ == "__main__":
    unittest.main(verbosity=1)

"""Test for tools/retain_previous_plugins.py with a fake Codex home and a fake upgrade (no real Codex, no network).

Run: python -B tools/test_retain_previous_plugins.py
"""
from __future__ import annotations

import contextlib
import io
import os
import re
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
    "for plugin in ('aiws', 'aiws-continuity'):\n"
    "    old = cache / plugin / '0.9.301'\n"
    "    shutil.rmtree(old)  # what Codex does to the previous version\n"
    "    new = cache / plugin / '0.9.302' / 'hooks'\n"
    "    new.mkdir(parents=True)\n"
    "    (new / 'aiws_hook.py').write_text('new', encoding='utf-8')\n"
    "time.sleep(0.4)\n"
)


class Retain(unittest.TestCase):
    def setUp(self):
        scratch = REPO / "scratch"
        scratch.mkdir(exist_ok=True)
        self.tmp = Path(tempfile.mkdtemp(prefix="tmp-retain-test-", dir=scratch))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.home = self.tmp / "codex-home"
        self.cache = self.home / "plugins" / "cache" / "aiws-local"
        for plugin in ("aiws", "aiws-continuity"):
            hooks = self.cache / plugin / "0.9.301" / "hooks"
            hooks.mkdir(parents=True)
            (hooks / "aiws_continuity.py").write_text("old " + plugin, encoding="utf-8")

    def run_tool(self, *command: str) -> subprocess.CompletedProcess:
        return subprocess.run([sys.executable, "-B", str(TOOL), "--codex-home", str(self.home), "--poll-ms", "2",
                               *getattr(self, "extra", []), "--", *command], capture_output=True, text=True, timeout=60)

    def test_old_folders_are_back_and_never_missing_for_long(self):
        old = [self.cache / p / "0.9.301" / "hooks" / "aiws_continuity.py" for p in ("aiws", "aiws-continuity")]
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

        snapshots_before = set((REPO / "scratch").glob("tmp-retain-????????"))
        thread = threading.Thread(target=probe)
        thread.start()
        done = self.run_tool(sys.executable, "-c", UPGRADE, str(self.cache))
        stop.set()
        thread.join()
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertTrue(all(f.is_file() for f in old), "old hook scripts must be callable after the upgrade")
        self.assertEqual(old[1].read_text(encoding="utf-8"), "old aiws-continuity")
        self.assertTrue((self.cache / "aiws-continuity" / "0.9.302" / "hooks" / "aiws_hook.py").is_file())
        self.assertIn("restored 2 time(s)", done.stdout)
        self.assertIn("old versions kept for open sessions", done.stdout)
        self.assertIn("0.9.301", done.stdout.split("old versions kept")[1])
        self.assertLess(max(gaps or [0]), 0.1, gaps)  # milliseconds in practice; never a whole install
        self.assertEqual(set((REPO / "scratch").glob("tmp-retain-????????")), snapshots_before, "the snapshot is removed")

    def test_a_half_deleted_folder_gets_back_only_what_it_lost_after_the_updater_exits(self):
        other = self.cache / "aiws-continuity" / "0.9.301" / "hooks" / "other.py"
        other.write_text("old", encoding="utf-8")
        script = (
            "import sys\n"
            "from pathlib import Path\n"
            "hooks = Path(sys.argv[1]) / 'aiws-continuity' / '0.9.301' / 'hooks'\n"
            "(hooks / 'aiws_continuity.py').unlink()\n"
            "(hooks / 'other.py').write_text('changed by the updater', encoding='utf-8')\n"
        )
        done = self.run_tool(sys.executable, "-c", script, str(self.cache))
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertEqual(other.read_text(encoding="utf-8"), "changed by the updater")  # the updater's file is kept
        self.assertEqual((other.parent / "aiws_continuity.py").read_text(encoding="utf-8"), "old aiws-continuity")
        self.assertIn("repaired", done.stdout)  # the lost file is back once the updater has exited

    def test_a_whole_entry_replacement_is_not_raced(self):
        script = (
            "import shutil, sys, time\n"
            "from pathlib import Path\n"
            "entry = Path(sys.argv[1]) / 'aiws-continuity'\n"
            "shutil.move(str(entry), str(entry) + '-backup')  # Codex moves the whole entry aside...\n"
            "time.sleep(0.4)  # ...and must find the path free while it works\n"
            "assert not entry.exists(), 'the watcher recreated the plugin entry under the updater'\n"
            "(entry / '0.9.302' / 'hooks').mkdir(parents=True)\n"
            "(entry / '0.9.302' / 'hooks' / 'aiws_hook.py').write_text('new', encoding='utf-8')\n"
        )
        done = self.run_tool(sys.executable, "-c", script, str(self.cache))
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)  # the updater was not blocked by a restore

    def test_a_failed_command_offers_nothing_for_deletion(self):
        script = (
            "import sys\n"
            "from pathlib import Path\n"
            "(Path(sys.argv[1]) / 'aiws-continuity' / '0.9.302').mkdir()\n"
            "(Path(sys.argv[1]) / 'aiws-continuity' / '0.9.302' / 'x').write_text('partial', encoding='utf-8')\n"
            "sys.exit(3)\n"
        )
        done = self.run_tool(sys.executable, "-c", script, str(self.cache))
        self.assertEqual(done.returncode, 3)
        self.assertNotIn("delete them once", done.stdout)
        self.assertIn("nothing is offered for deletion", done.stdout)

    def test_an_empty_new_sibling_is_not_evidence_of_an_upgrade(self):
        script = (
            "import sys\n"
            "from pathlib import Path\n"
            "(Path(sys.argv[1]) / 'aiws-continuity' / '0.9.302').mkdir()\n"
        )
        done = self.run_tool(sys.executable, "-c", script, str(self.cache))
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertIn("no previous version to keep", done.stdout)

    @unittest.skipUnless(os.name == "nt", "directory junctions are a Windows feature")
    def test_a_junction_version_folder_is_never_watched_or_restored_through(self):
        outside = self.tmp / "outside"
        (outside / "hooks").mkdir(parents=True)
        (outside / "hooks" / "keep.py").write_text("outside", encoding="utf-8")
        junction = self.cache / "aiws-continuity" / "0.9.300"
        subprocess.run(["cmd", "/c", "mklink", "/J", str(junction), str(outside)], check=True, capture_output=True)
        self.extra = ["--allow-unprotected"]  # the junction is reported as a gap by default; here we test not following it
        done = self.run_tool(sys.executable, "-c",
                             "import sys; from pathlib import Path; Path(sys.argv[1], 'hooks', 'keep.py').unlink()",
                             str(outside))
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertFalse((outside / "hooks" / "keep.py").exists())  # nothing was restored outside the cache
        subprocess.run(["cmd", "/c", "rmdir", str(junction)], check=False, capture_output=True)  # the link only

    def test_a_new_sibling_holding_only_an_empty_folder_is_not_evidence(self):
        script = (
            "import sys\n"
            "from pathlib import Path\n"
            "(Path(sys.argv[1]) / 'aiws-continuity' / '0.9.302' / 'hooks').mkdir(parents=True)\n"
        )
        done = self.run_tool(sys.executable, "-c", script, str(self.cache))
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertIn("no previous version to keep", done.stdout)

    @unittest.skipUnless(os.name == "nt", "directory junctions are a Windows feature")
    def test_a_junction_anywhere_above_the_version_folder_is_not_followed(self):
        elsewhere = self.tmp / "elsewhere-home"
        (elsewhere / "plugins").mkdir(parents=True)
        subprocess.run(["cmd", "/c", "mklink", "/J", str(elsewhere / "plugins" / "cache"),
                        str(self.home / "plugins" / "cache")], check=True, capture_output=True)
        done = subprocess.run([sys.executable, "-B", str(TOOL), "--codex-home", str(elsewhere), "--allow-unprotected", "--",
                               sys.executable, "-c", "pass"], capture_output=True, text=True, timeout=60)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertIn("watching 0 AIWS plugin folder(s)", done.stdout)
        subprocess.run(["cmd", "/c", "rmdir", str(elsewhere / "plugins" / "cache")], check=False, capture_output=True)

    @unittest.skipUnless(os.name == "nt", "directory junctions are a Windows feature")
    def test_a_junction_inside_an_old_version_is_never_copied(self):
        outside = self.tmp / "marker-dir"
        outside.mkdir()
        (outside / "marker.txt").write_text("outside", encoding="utf-8")
        old = self.cache / "aiws-continuity" / "0.9.301"
        subprocess.run(["cmd", "/c", "mklink", "/J", str(old / "linked"), str(outside)], check=True, capture_output=True)
        self.extra = ["--allow-unprotected"]
        done = self.run_tool(sys.executable, "-c", "pass")
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertIn("watching 1 AIWS plugin folder(s)", done.stdout)  # the version with the junction is skipped
        subprocess.run(["cmd", "/c", "rmdir", str(old / "linked")], check=False, capture_output=True)

    @unittest.skipUnless(os.name == "nt", "directory junctions are a Windows feature")
    def test_a_relocated_cache_nobody_covers_stops_before_the_command_runs(self):
        elsewhere = self.tmp / "relocated-home"
        (elsewhere / "plugins").mkdir(parents=True)
        subprocess.run(["cmd", "/c", "mklink", "/J", str(elsewhere / "plugins" / "cache"),
                        str(self.home / "plugins" / "cache")], check=True, capture_output=True)
        marker = self.tmp / "ran.txt"
        done = subprocess.run([sys.executable, "-B", str(TOOL), "--codex-home", str(elsewhere), "--", sys.executable,
                               "-c", f"open({str(marker)!r}, 'w').write('ran')"], capture_output=True, text=True, timeout=60)
        self.assertEqual(done.returncode, 5, done.stdout + done.stderr)
        self.assertIn("NOT PROTECTED", done.stderr)
        self.assertFalse(marker.exists())  # nothing was run: the update would have left open sessions without hooks
        subprocess.run(["cmd", "/c", "rmdir", str(elsewhere / "plugins" / "cache")], check=False, capture_output=True)

    @unittest.skipUnless(os.name == "nt", "directory junctions are a Windows feature")
    def test_a_home_whose_cache_is_a_link_to_a_watched_home_is_covered(self):
        other = self.tmp / "orca-like-home"
        other.mkdir()
        subprocess.run(["cmd", "/c", "mklink", "/J", str(other / "plugins"), str(self.home / "plugins")], check=True,
                       capture_output=True)
        done = subprocess.run([sys.executable, "-B", str(TOOL), "--codex-home", str(self.home), "--codex-home", str(other),
                               "--", sys.executable, "-c", "pass"], capture_output=True, text=True, timeout=60)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)  # shared cache: the first home protects it
        self.assertIn("watching 2 AIWS plugin folder(s)", done.stdout)
        subprocess.run(["cmd", "/c", "rmdir", str(other / "plugins")], check=False, capture_output=True)

    def test_a_redirected_install_is_watched_where_setup_redirects_its_codex_home(self):
        root = self.tmp / "profile"
        home = root / "home" / ".codex" / "plugins" / "cache" / "aiws-local" / "aiws-continuity" / "0.9.301"
        (home / "hooks").mkdir(parents=True)
        (home / "hooks" / "aiws_continuity.py").write_text("old", encoding="utf-8")
        done = subprocess.run([sys.executable, "-B", str(TOOL), "--", sys.executable, "-c", "pass", "--root", str(root)],
                              capture_output=True, text=True, timeout=60)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertIn(str(root / "home" / ".codex"), done.stdout)  # the redirected home, not the machine's own
        self.assertIn("watching 1 AIWS plugin folder(s) in 1 Codex home(s)", done.stdout)

    def test_a_0_9_install_stops_the_wrapper_before_its_scratch_or_staging(self):
        """Review finding: setup stops on a 0.9 install before writing anything; the wrapper around it must too. Its
        scratch and staging folders are normally removed at the end, so removal is held back here to see them."""
        sys.path.insert(0, str(REPO / "tools"))
        import retain_previous_plugins as tool
        root = self.tmp / "profile"
        old = root / "home" / ".codex" / "plugins" / "cache" / "aiws-local" / "aiws" / "0.9.301"
        (old / "hooks").mkdir(parents=True)
        (old / "hooks" / "aiws_continuity.py").write_text("old", encoding="utf-8")
        setup_script = str(REPO / "deployment" / "setup" / "aiws_setup.py")

        def snapshot():
            return sorted(p.relative_to(root).as_posix() for p in root.rglob("*")), \
                sorted(p.name for p in (REPO / "scratch").glob("tmp-retain-*"))
        for kind in ("AIEWS home", "AIWS 0.9.2 home"):
            for verb in (["install", "--orca-bot", "none"], ["apply", "--yes"]):
                with self.subTest(home=kind, command=verb[0]):
                    old_home = root / "home" / (".aiews" if kind == "AIEWS home" else ".aiws")
                    old_home.mkdir(parents=True)
                    if kind != "AIEWS home":
                        (old_home / "state.json").write_text('{"version": "0.9.203", "files": {}}', encoding="utf-8")
                    before, removed, ran = snapshot(), [], []
                    run = lambda command, **kw: ran.append(command) or subprocess.CompletedProcess(command, 0)
                    err = io.StringIO()
                    try:
                        with mock.patch.object(tool.shutil, "rmtree", lambda path, **kw: removed.append(Path(path))), \
                                mock.patch.object(tool.subprocess, "run", run), contextlib.redirect_stderr(err), \
                                contextlib.redirect_stdout(io.StringIO()):
                            code = tool.main(["--", sys.executable, "-B", setup_script, *verb, "--root", str(root)])
                    finally:
                        for path in removed:  # what the wrapper would have removed itself
                            shutil.rmtree(path, ignore_errors=True)
                    after = snapshot()
                    shutil.rmtree(old_home)
                    self.assertEqual(code, 1)
                    self.assertIn("docs/upgrade-from-0.9.md", err.getvalue())
                    self.assertEqual(ran, [])  # the wrapped command was not run
                    self.assertEqual(removed, [])  # no scratch and no staging folder was ever made
                    self.assertEqual(after, before)

    def test_the_wrapper_reads_the_command_the_way_setup_does(self):
        """Review finding: an option value that looks like a verb, or a repeated --root, must not change what is guarded."""
        sys.path.insert(0, str(REPO / "tools"))
        import retain_previous_plugins as tool
        setup_script = str(REPO / "deployment" / "setup" / "aiws_setup.py")
        old, clean = self.tmp / "old-root", self.tmp / "clean-root"
        (old / "home" / ".aiews").mkdir(parents=True)
        (clean / "home").mkdir(parents=True)
        base = [sys.executable, "-B", setup_script]
        refused = [
            [*base, "--orca-bot", "rollback", "install", "--root", str(old)],   # `rollback` is the value of --orca-bot
            [*base, "install", "--root", str(clean), "--root", str(old)],       # setup uses the last --root
        ]
        allowed = [
            [*base, "--orca-bot", "install", "rollback", "--root", str(old)],   # the verb is rollback: never guarded
            [*base, "install", "--root", str(old), "--root", str(clean)],       # the last --root is the clean one
        ]
        for command in refused:
            with self.subTest(refused=command[3:]):
                self.assertIn("docs/upgrade-from-0.9.md", tool.setup_refusal(command))
        for command in allowed:
            with self.subTest(allowed=command[3:]):
                self.assertEqual(tool.setup_refusal(command), "")
        self.assertEqual(tool.redirected_root(["x", "--root", "a", "--root=b"]), "b")
        # `init` and `check` work on a repository, not on a home: setup runs them with a 0.9 home present, so does the wrapper
        before = list(sys.path)
        for verb in ("init", "check", "rollback"):
            self.assertEqual(tool.setup_refusal([*base, verb, "--root", str(old)]), "")
        self.assertEqual(sys.path, before)  # the lookup leaves sys.path as it found it

    BARE = re.compile(r"aiws_setup\.py\s+(install|apply)(?![A-Za-z0-9_-])")

    def bare_commands(self, text: str) -> list[str]:
        found = []
        for number, line in enumerate(text.splitlines(), 1):
            for match in self.BARE.finditer(line):
                if "retain_previous_plugins.py" in line[: match.start()] or "bare engine command" in line:
                    continue  # wrapped, or the one sentence that restricts the bare command to closed sessions
                found.append(f"{number}: {line.strip()[:100]}")
        return found

    def test_the_bare_install_guard_really_matches(self):
        self.assertEqual(len(self.bare_commands("run python -B deployment/setup/aiws_setup.py install --orca-bot none")), 1)
        self.assertEqual(len(self.bare_commands("python -B deployment/setup/aiws_setup.py apply --yes")), 1)
        self.assertEqual(self.bare_commands("python -B tools/retain_previous_plugins.py -- python -B deployment/setup/aiws_setup.py install"), [])

    def test_no_document_tells_the_reader_to_run_a_bare_install_or_apply(self):
        files = [REPO / "INSTALL.md", REPO / "AGENTS.md", REPO / "distribution" / "RELEASE-0.9.302.md",
                 *REPO.glob("README*.md"), *(REPO / "deployment").rglob("*.md")]
        bare = [f"{path.relative_to(REPO)}:{hit}" for path in files for hit in self.bare_commands(path.read_text(encoding="utf-8"))]
        self.assertEqual(bare, [], "every install/apply command must run through tools/retain_previous_plugins.py")

    def test_the_install_trigger_names_the_former_spelling_as_the_former_names(self):
        text = (REPO / "AGENTS.md").read_text(encoding="utf-8")
        self.assertIn('former names: "install AIEWS", "instalá aiews"', text)

    def test_both_spellings_of_the_redirected_root_are_recognized(self):
        sys.path.insert(0, str(REPO / "tools"))
        import retain_previous_plugins as tool
        self.assertEqual(tool.redirected_root(["python", "x.py", "install", "--root", "C:/p"]), "C:/p")
        self.assertEqual(tool.redirected_root(["python", "x.py", "install", "--root=C:/p"]), "C:/p")
        self.assertEqual(tool.redirected_root(["python", "x.py", "install"]), "")

    def test_a_rerun_with_the_active_version_present_lists_nothing_for_deletion(self):
        for plugin in ("aiws", "aiws-continuity"):
            (self.cache / plugin / "0.9.302" / "hooks").mkdir(parents=True)  # the active version, from an earlier install
            (self.cache / plugin / "0.9.302" / "hooks" / "aiws_hook.py").write_text("new", encoding="utf-8")
        done = self.run_tool(sys.executable, "-c", "pass")  # the install finds everything current and changes nothing
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertIn("no previous version to keep", done.stdout)
        self.assertNotIn("delete them once", done.stdout)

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
        marker = self.cache / "aiws" / "0.9.301" / "hooks" / "aiws_continuity.py"
        done = self.run_tool(sys.executable, "-c", "import sys; sys.exit(7)")
        self.assertEqual(done.returncode, 7)
        self.assertEqual(marker.read_text(encoding="utf-8"), "old aiws")  # untouched
        self.assertIn("restored 0 time(s)", done.stdout)
        self.assertIn("nothing is offered for deletion", done.stdout)  # a failed command lists nothing for deletion


if __name__ == "__main__":
    unittest.main(verbosity=1)

"""Exercise the plan checker with small Git repositories under scratch/."""

import contextlib
import io
import subprocess
import tempfile
import unittest
from pathlib import Path

import check_plans

SCRATCH = Path(__file__).resolve().parents[1] / "scratch"
PLAN = "project/plans/current.md"
ACTIVE = "status: active\ncommits: authorized\n- [ ] Finish the work\n"
COMPLETED = "status: completed\ncommits: authorized\n- [x] Finish the work\n"


class CheckPlans(unittest.TestCase):
    def setUp(self):
        SCRATCH.mkdir(exist_ok=True)
        self.repo = Path(self.enterContext(tempfile.TemporaryDirectory(prefix="tmp-check-plans-", dir=SCRATCH)))
        self.git("init", "-q")
        self.pointer("none")
        self.write("project/plans/historical.md", "A historical plan with an earlier layout.\n")
        self.commit()
        self.git("update-ref", "refs/remotes/origin/main", "HEAD")

    def git(self, *args: str) -> None:
        subprocess.run(["git", *args], cwd=self.repo, check=True, capture_output=True)

    def commit(self) -> None:
        self.git("add", ".")
        self.git("-c", "user.name=Fixture", "-c", "user.email=fixture", "commit", "-qm", "Plan fixture")

    def write(self, relative: str, content: str) -> None:
        path = self.repo / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")

    def pointer(self, value: str, extra: str = "") -> None:
        self.write("project/context.md", f"active_plan: {value}\n{extra}")

    def run_check(self, *args: str) -> tuple[int, str]:
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = check_plans.main(list(args), root=self.repo)
        return code, out.getvalue()

    def assert_rejected(self, diagnostic: str, *args: str) -> None:
        code, output = self.run_check(*args)
        self.assertEqual(code, 1, output)
        self.assertIn(f"FAIL: {diagnostic}", output)

    def test_idle_pointer(self):
        self.assertEqual(self.run_check()[0], 0)

    def test_active_plan_with_an_open_step(self):
        self.write(PLAN, ACTIVE)
        self.pointer(PLAN)
        self.commit()
        self.assertEqual(self.run_check()[0], 0)

    def test_untouched_historical_plan(self):
        self.write(PLAN, COMPLETED)
        self.commit()
        self.assertEqual(self.run_check()[0], 0)

    def test_completed_pointer(self):
        self.write(PLAN, COMPLETED)
        self.pointer(PLAN)
        self.assert_rejected(f"active_plan points to {PLAN}; expected status: active")

    def test_missing_pointer_target(self):
        self.pointer(PLAN)
        self.assert_rejected(f"{PLAN} is missing or not a regular file")

    def test_duplicate_pointer(self):
        self.pointer("none", "active_plan: none\n")
        self.assert_rejected("project/context.md has 2 active_plan lines")

    def test_escaping_pointer(self):
        self.write("project/other.md", ACTIVE)
        for pointer in ("project/plans/../other.md", r"project\plans\..\other.md"):
            with self.subTest(pointer=pointer):
                self.pointer(pointer)
                self.assert_rejected("active_plan must name a file inside project/plans/")

    def test_absolute_pointer(self):
        for pointer in (f"/{PLAN}", r"\\server\share\project\plans\current.md"):
            with self.subTest(pointer=pointer):
                self.pointer(pointer)
                self.assert_rejected("active_plan must name a file inside project/plans/")

    def test_pointer_target_cannot_be_a_directory(self):
        (self.repo / PLAN).mkdir()
        self.pointer(PLAN)
        self.assert_rejected(f"{PLAN} is missing or not a regular file")

    def test_changed_completed_plan_with_an_open_step(self):
        self.write(PLAN, COMPLETED.replace("[x]", "[ ]"))
        self.commit()
        self.assert_rejected(f"{PLAN} is completed and still has an open - [ ] step", "--base", "HEAD~1")

    def test_changed_plan_without_status(self):
        self.write(PLAN, "commits: authorized\n- [ ] Finish the work\n")
        self.commit()
        self.assert_rejected(f"{PLAN} needs one status:")

    def test_changed_plan_without_commits(self):
        self.write(PLAN, "status: active\n- [ ] Finish the work\n")
        self.commit()
        self.assert_rejected(f"{PLAN} needs one commits:")

    def test_archived_and_deleted_plans_are_ignored(self):
        self.write("project/plans/archive/old.md", "An older layout.\n")
        (self.repo / "project/plans/historical.md").unlink()
        self.commit()
        self.assertEqual(self.run_check()[0], 0)

    def test_missing_or_equal_base_uses_only_pointer(self):
        self.write(PLAN, "An older layout.\n")
        self.commit()
        for base in ("missing-ref", "HEAD"):
            with self.subTest(base=base):
                self.assertEqual(self.run_check("--base", base)[0], 0)
                self.pointer(PLAN)
                self.assert_rejected(f"active_plan points to {PLAN}", "--base", base)
                self.pointer("none")

    def test_fenced_examples_do_not_count(self):
        self.pointer("none", "```text\nactive_plan: example\n```\n")
        self.write(PLAN, COMPLETED + "~~~text\nstatus: active\n- [ ] Example\n~~~\n")
        self.commit()
        self.assertEqual(self.run_check()[0], 0)


if __name__ == "__main__":
    unittest.main()

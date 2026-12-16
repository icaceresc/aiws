"""Tests for the merge-class gate (`tools/check_merge_class.py`) and the workflow that runs it."""
from __future__ import annotations

import contextlib
import io
import json
import os
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

import check_merge_class as gate

REPO = Path(__file__).resolve().parents[1]
SHA = "a" * 40
OTHER = "b" * 40


class ClassifyTests(unittest.TestCase):
    def test_human_only(self):
        for path in (".github/workflows/aiws-checks.yml", ".github/dependabot.yml", "docs/auto-merge-policy.md",
                     "deployment/setup/aiws_setup.py", "deployment/windows/bootstrap.ps1", "tools/check_all.py",
                     "tools/test_check_links.py", "tools/build_claude_plugin.py", "worker/aiws-worker.md",
                     "skills/aiws-orchestration/SKILL.md", "distribution/plugin.json", "AGENTS.md", "INSTALL.md",
                     "evals/aiws-orchestration/validate.py", "evals/aiws-orchestration/cases.json",
                     "evals/aiws-09501/check_routing.py", "evals/four-pillars/check_trace.py",
                     "evals/aiws-09500/regressions/run.py",  # code anywhere
                     "docs/helper.py", "README.yml", "integrations/orca/data.json", "LICENSE", ".gitignore",
                     "brand-new-top-level-file.txt", "new_folder/notes.md",
                     "integrations/orca/companion/SOUL-block.md",       # the installer writes it into a bot's instructions
                     "docs/AUTO-MERGE-POLICY.md", "docs/evil.PY", "docs/evil.YML", "evals/AIWS-ORCHESTRATION/cases.json",  # case variants
                     "docs/evil.bat", "docs/evil.js", "docs/evil.exe", "docs/evil.psm1", "project/run.cmd",  # not an allowed type
                     "docs/AGENTS.md", "project/CLAUDE.md", "evals/x/GEMINI.md", "docs/x/SKILL.md",  # instructions anywhere
                     "docs/.claude/rules/a.md", "project/.agents/a.md", "docs/upgrade-from-0.9.md",
                     "integrations/README.md", "integrations/orca/smart-routing.md",
                     "docs/AGENTS.override.md", "evals/CLAUDE.local.md", "docs/x/GEMINI.local.md",  # override files
                     "docs/_agents/rules/a.md", "evals/_agent/rules/a.md", "evals/hooks.json", "evals/x/mcp_config.json",
                     "evals/skills.json", "evals/plugins.json", "evals/rules.json",
                     "project/context.md", "project/plans/jp-aiws-half.md",  # agents get them at start and run them
                     "evals/.mcp.json", "docs/.x.md", "assets/.hidden.svg"):  # hidden files, in any folder
            with self.subTest(path=path):
                self.assertEqual(gate.classify_path(path)[0], "human-only")

    def test_safe(self):
        for path in ("README.md", "README.es.md", "CHANGELOG.md", "docs/hero-dark.svg", "docs/antigravity-hooks.md",
                     "assets/logo.png", "evals/README.md", "evals/aiws-09400/s2-cost/baseline.json"):
            with self.subTest(path=path):
                self.assertEqual(gate.classify_path(path), ("safe", gate.classify_path(path)[1], True))

    def test_invalid_paths_fail_closed(self):
        for path in ("", "/etc/passwd", "../x", "a/../b", "a//b", "docs\\evil.txt", "docs/auto-merge-policy.md.",
                     "docs/evil.py.", " docs/x.md", "docs/x.md ", "docs/ x.md", "docs/a\x01b.md", "docs/\ufffd.md"):
            with self.subTest(path=path):
                self.assertEqual(gate.classify_path(path)[0], "human-only")

    def test_names_windows_cannot_hold_or_a_reader_cannot_see_fail_closed(self):
        for path in ("docs/a.md:stream.md", "docs/CON.md", "docs/aux.md", "docs/NUL.txt", "docs/com1.md",
                     "docs/LPT9/a.md", "docs/a\x7fb.md", "docs/a\u202eb.md", "docs/a?.md", 'docs/a"b.md', "docs/a*b.md",
                     "docs/a<b.md", "docs/a>b.md", "docs/a|b.md"):
            with self.subTest(path=path):
                self.assertEqual(gate.classify_path(path)[0], "human-only")
        for path in ("docs/console.md", "docs/auxiliary.md", "docs/com10.md", "docs/gu\u00eda.md"):
            with self.subTest(path=path):
                self.assertEqual(gate.classify_path(path)[0], "safe")

    def test_glob_depths(self):
        self.assertTrue(gate.glob_match("a.py", "**/*.py"))
        self.assertTrue(gate.glob_match("a/b/c.py", "**/*.py"))
        self.assertFalse(gate.glob_match("a/b/c.pyc", "**/*.py"))
        self.assertTrue(gate.glob_match("docs/a/b.svg", "docs/**"))
        self.assertFalse(gate.glob_match("docsx/a.svg", "docs/**"))
        self.assertFalse(gate.glob_match("README.a/b.md", "README.*.md"))

    def test_every_script_ci_runs_is_human_only(self):
        """The validators check_all.py runs, and the folders they read, can never be classified safe by drift."""
        text = (REPO / "tools" / "check_all.py").read_text(encoding="utf-8")
        scripts = re.findall(r'python_check\("([^"]+\.py)"', text)
        self.assertGreater(len(scripts), 20)
        for script in scripts:
            with self.subTest(script=script):
                self.assertEqual(gate.classify_path(script)[0], "human-only")

    def test_every_tracked_file_has_an_explicit_rule(self):
        tracked = subprocess.run(["git", "-C", str(REPO), "ls-files", "-z"], check=True, capture_output=True, text=True)
        unlisted = [p for p in tracked.stdout.split("\0") if p and not gate.classify_path(p)[2]]
        self.assertEqual(unlisted, [])


def runs(sha=SHA, **conclusions):
    """The push runs of one commit of main, as the Actions API returns them."""
    conclusions = {"aiws-checks": "success", "codeql": "success", **conclusions}
    listed = [{"path": f".github/workflows/{name}.yml", "head_sha": sha, "conclusion": value}
              for name, value in conclusions.items()]
    return {"total_count": len(listed), "workflow_runs": listed}


class ApprovalTests(unittest.TestCase):
    def test_author_must_be_stated_exactly_once(self):
        self.assertEqual(gate.author_family("text\nAIWS-AUTHOR family=claude\n"), "claude")
        self.assertEqual(gate.author_family("AIWS-AUTHOR family=claude\r\n"), "claude")  # web UI line ends
        self.assertEqual(gate.author_family("AIWS-AUTHOR family=claude\nAIWS-AUTHOR family=claude"), "claude")
        for body in ("", "no marker", "AIWS-AUTHOR family=gpt",
                     "AIWS-AUTHOR family=claude\nAIWS-AUTHOR family=codex",
                     "<!--\nAIWS-AUTHOR family=codex\n-->\nAIWS-AUTHOR family=claude"):  # two claims, one hidden
            with self.subTest(body=body):
                self.assertIsNone(gate.author_family(body))

    def test_main_is_green_only_when_every_push_run_of_its_tip_passed(self):
        self.assertTrue(gate.main_is_green(runs(), SHA))
        self.assertTrue(gate.main_is_green(runs(codeql="skipped"), SHA))
        red = {"a check failed": runs(**{"aiws-checks": "failure"}), "another workflow failed": runs(codeql="failure"),
               "still running": runs(**{"aiws-checks": None}), "cancelled": runs(codeql="cancelled"),
               "the required checks were skipped": runs(**{"aiws-checks": "skipped"}),
               "no run at all": {"total_count": 0, "workflow_runs": []},
               "runs of another commit": runs(sha=OTHER),
               "a partial page": {**runs(), "total_count": 101}}
        for name, data in red.items():
            with self.subTest(name=name):
                self.assertFalse(gate.main_is_green(data, SHA))

    def decide(self, **change):
        facts = {"paths": ["README.md", "docs/a.md"], "author": "claude", "approval": "codex", "main_green": True,
                 "removed_lines": 0, "deleted_files": 0, "irregular": frozenset(), **change}
        code, summary, _ = gate.evaluate(facts.pop("paths"), **facts)
        self.assertLessEqual(len(summary), 140)  # it becomes the commit status description
        return code, summary.split(":")[0]

    def test_evaluate_passes(self):
        self.assertEqual(self.decide(), (gate.PASS, "PASS"))
        self.assertEqual(self.decide(removed_lines=gate.MAX_REMOVED_LINES, deleted_files=gate.MAX_DELETED_FILES),
                         (gate.PASS, "PASS"))
        self.assertEqual(gate.PASS, 0)

    def test_evaluate_waits(self):
        cases = {"reserved path": {"paths": ["README.md", "tools/check_all.py"]},
                 "unlisted path": {"paths": ["new_folder/x"]},
                 "not a plain file": {"irregular": frozenset({"README.md"})},
                 "no approval of this head": {"approval": None},
                 "approval by the author's family": {"approval": "claude"},
                 "main is red": {"main_green": False},
                 "many removed lines": {"removed_lines": gate.MAX_REMOVED_LINES + 1},
                 "many deleted files": {"deleted_files": gate.MAX_DELETED_FILES + 1},
                 "reserved path without an author line, as Dependabot opens it":
                     {"author": None, "approval": None, "paths": [".github/workflows/aiws-checks.yml"]}}
        for name, change in cases.items():
            with self.subTest(name=name):
                self.assertEqual(self.decide(**change), (gate.WAITING, "WAITING"))
        self.assertNotIn(gate.WAITING, (0, 1, 2))  # never success, never what a crash or a usage error returns

    def test_evaluate_errors(self):
        for change in ({"author": None}, {"paths": []}):
            with self.subTest(change=change):
                self.assertEqual(self.decide(**change), (gate.ERROR, "FAIL"))


class CommandLineTests(unittest.TestCase):
    """The whole gate on a throwaway repository: a base commit on main and one commit on top of it."""

    def setUp(self):
        scratch = REPO / "scratch"
        scratch.mkdir(exist_ok=True)
        folder = tempfile.TemporaryDirectory(dir=scratch, prefix="tmp-mergeclass-")
        self.addCleanup(folder.cleanup)
        self.raw, self.repo = folder.name, Path(folder.name)
        self.git("init", "-q", "-b", "main")
        (self.repo / "docs").mkdir()
        (self.repo / "README.md").write_text("one\n", encoding="utf-8")
        (self.repo / "docs" / "long.md").write_text("line\n" * (gate.MAX_REMOVED_LINES + 1), encoding="utf-8")
        for number in range(gate.MAX_DELETED_FILES + 1):
            (self.repo / "docs" / f"{number}.md").write_text("x\n", encoding="utf-8")
        self.base = self.commit("base")

    def git(self, *args, text=None):
        return subprocess.run(["git", "-C", self.raw, "-c", "user.name=t", "-c", "user.email=t@t", *args],
                              check=True, capture_output=True, text=True, input=text).stdout.strip()

    def commit(self, message):
        self.git("add", "-A")
        self.git("commit", "-q", "--allow-empty", "-m", message)
        return self.git("rev-parse", "HEAD")

    def gate_on(self, head, *, body="AIWS-AUTHOR family=claude\n", approval="codex", main=None):
        folder = tempfile.TemporaryDirectory(dir=REPO / "scratch", prefix="tmp-mergeclass-")
        self.addCleanup(folder.cleanup)
        files = Path(folder.name)
        (files / "body.txt").write_text(body, encoding="utf-8")
        (files / "main.json").write_text(json.dumps(runs(sha=self.base) if main is None else main), encoding="utf-8")
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = gate.main(["--repo", self.raw, "--base", self.base, "--head", head, "--approval", approval,
                              "--pr-body-file", str(files / "body.txt"), "--main-runs-file", str(files / "main.json")])
        return code, out.getvalue()

    def test_a_documentation_change_approved_by_another_family_merges(self):
        (self.repo / "README.md").write_text("two\n", encoding="utf-8")
        head = self.commit("edit")
        self.assertEqual(self.gate_on(head)[0], gate.PASS)
        cases = {"not approved, or withdrawn": {"approval": "none"},
                 "same family": {"approval": "claude"},
                 "main is red": {"main": runs(sha=self.base, **{"aiws-checks": "failure"})}}
        for name, change in cases.items():
            with self.subTest(name=name):
                self.assertEqual(self.gate_on(head, **change)[0], gate.WAITING)
        self.assertEqual(self.gate_on(head, body="no marker\n")[0], gate.ERROR)

    def test_a_reserved_path_waits(self):
        (self.repo / "AGENTS.md").write_text("obey\n", encoding="utf-8")
        code, text = self.gate_on(self.commit("instructions"))
        self.assertEqual(code, gate.WAITING, text)
        self.assertIn("[human-only] AGENTS.md", text)
        self.assertEqual(self.gate_on(self.git("rev-parse", "HEAD"), body="Bumps a dependency.\n")[0], gate.WAITING)

    def test_an_existing_binary_cannot_be_replaced_or_removed(self):
        image = self.repo / "docs" / "image.png"
        image.write_bytes(b"\0first")
        added = self.commit("a new image")
        self.assertEqual(self.gate_on(added)[0], gate.PASS)
        self.base = added
        for name, change in (("replaced", lambda: image.write_bytes(b"\0second")), ("removed", image.unlink),
                             ("text hidden behind a NUL byte", lambda: (self.repo / "docs" / "long.md").write_bytes(b"\0"))):
            with self.subTest(name=name):
                change()
                code, text = self.gate_on(self.commit(name))
                self.assertEqual(code, gate.WAITING, text)
                self.assertIn("binary", text)
                self.git("reset", "-q", "--hard", self.base)

    def test_a_change_to_the_context_or_a_plan_waits(self):
        (self.repo / "project" / "plans").mkdir(parents=True)
        (self.repo / "project" / "plans" / "next.md").write_text("status: active\n", encoding="utf-8")
        code, text = self.gate_on(self.commit("a plan agents would run"))
        self.assertEqual(code, gate.WAITING, text)

    def test_a_new_binary_that_is_not_an_image_is_human_only(self):
        (self.repo / "docs" / "payload.md").write_bytes(b"\0payload")
        code, text = self.gate_on(self.commit("binary"))
        self.assertEqual(code, gate.WAITING, text)
        self.assertIn("binary", text)

    def test_paths_that_differ_only_in_case_or_form_are_human_only(self):
        (self.repo / "docs" / "Sub").mkdir()
        (self.repo / "docs" / "Sub" / "a.md").write_text("a\n", encoding="utf-8")
        (self.repo / "docs" / "caf\u00e9.md").write_text("a\n", encoding="utf-8")
        self.base = self.commit("existing")
        for name, path in (("a file", "docs/readme.MD"), ("a folder", "docs/sub/b.md"), ("unicode form", "docs/cafe\u0301.md")):
            with self.subTest(name=name):
                if name == "a file":
                    (self.repo / "docs" / "README.md").write_text("one\n", encoding="utf-8")
                    self.base = self.commit("first spelling")
                target = self.repo / path
                target.parent.mkdir(exist_ok=True)
                target.write_text("b\n", encoding="utf-8")
                code, text = self.gate_on(self.commit(name))
                self.assertEqual(code, gate.WAITING, text)
                self.assertIn("collides", text)
                self.git("reset", "-q", "--hard", self.base)

    def test_large_deletions_wait(self):
        def shorten():
            (self.repo / "docs" / "long.md").write_text("", encoding="utf-8")

        def remove_files():
            for number in range(gate.MAX_DELETED_FILES + 1):
                (self.repo / "docs" / f"{number}.md").unlink()

        for change in (shorten, remove_files):
            with self.subTest(change=change.__name__):
                change()
                code, text = self.gate_on(self.commit(change.__name__))
                self.assertEqual(code, gate.WAITING, text)
                self.assertIn("large deletion", text)
                self.git("reset", "-q", "--hard", self.base)

    def test_a_symlink_or_an_executable_under_a_safe_folder_is_human_only(self):
        blob = self.git("hash-object", "-w", "--stdin", text="target")
        for name, mode in (("project/link.md", "120000"), ("project/run.md", "100755"), ("project/sub.md", "160000")):
            with self.subTest(name=name):
                self.git("update-index", "--add", "--cacheinfo", f"{mode},{blob if mode != '160000' else self.base},{name}")
                self.git("commit", "-q", "-m", name)
                code, text = self.gate_on(self.git("rev-parse", "HEAD"))
                self.assertEqual(code, gate.WAITING, text)
                self.assertIn("not a plain file", text)
                self.git("reset", "-q", "--hard", self.base)

    def test_an_error_never_passes(self):
        head = self.commit("empty")
        self.assertEqual(self.gate_on(head)[0], gate.ERROR)  # no changed files
        (self.repo / "README.md").write_text("two\n", encoding="utf-8")
        head = self.commit("edit")
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(gate.main(["--repo", self.raw, "--base", "nope", "--head", head]), 2)
            self.assertEqual(gate.main(["--repo", self.raw, "--base", self.base, "--head", head,
                                        "--main-runs-file", str(self.repo / "missing.json")]), 2)
            # without the facts (no body, no approval, no main runs) the gate cannot pass
            self.assertNotEqual(gate.main(["--repo", self.raw, "--base", self.base, "--head", head]), 0)


class WorkflowTests(unittest.TestCase):
    PATH = REPO / ".github" / "workflows" / "merge-class.yml"

    def setUp(self):
        if not self.PATH.is_file():
            self.skipTest("the workflow is not in this tree")
        self.text = self.PATH.read_text(encoding="utf-8")

    def test_runs_trusted_code_from_the_base_branch_only(self):
        self.assertIn("pull_request_target:", self.text)
        self.assertNotIn("pull_request:\n", self.text)
        self.assertNotRegex(self.text, r"ref:\s*\$\{\{\s*github\.(event\.pull_request\.head|head_ref)")  # never check out the PR
        self.assertNotIn("persist-credentials: true", self.text)
        self.assertIn("persist-credentials: false", self.text)

    def test_untrusted_text_reaches_the_script_only_through_environment_variables(self):
        for line in self.text.splitlines():
            if "github.event.pull_request.body" in line or "github.event.pull_request.title" in line:
                self.assertRegex(line, r"^\s+[A-Z_]+:\s*\$\{\{", line)  # an env: entry, never inside a run: command

    def test_only_the_app_can_publish_the_status(self):
        """A workflow on another branch has the Actions token, never the App's: its key needs a run of main."""
        self.assertIn("\n    environment: aiws-approver\n", self.text)
        self.assertNotRegex(self.text, r"(?m)^\s+statuses:")  # the workflow's own token cannot publish it
        self.assertEqual(re.findall(r"permission-([a-z-]+): (\w+)", self.text), [("statuses", "write")])
        self.assertEqual(self.text.count("secrets."), 1)
        self.assertIn("private-key: ${{ secrets.AIWS_APPROVER_KEY }}", self.text)
        for name in ("Mark the head as not decided", "Publish the verdict"):
            with self.subTest(step=name):
                block = self.text.split(f"- name: {name}\n", 1)[1].split("\n      - name: ")[0]
                self.assertIn("GH_TOKEN: ${{ steps.app.outputs.token }}", block)
        publish = self.text.split("- name: Publish the verdict")[1]
        self.assertIn("if: ${{ !cancelled() && steps.app.outputs.token != '' }}", publish)

    def test_a_fork_pull_request_never_reaches_the_environment(self):
        self.assertIn("    if: ${{ github.event_name == 'workflow_dispatch' || "
                      "github.event.pull_request.head.repo.full_name == github.repository }}\n", self.text)

    def test_the_approval_is_one_signal_from_a_dispatch(self):
        """No review to submit, read or dismiss: the status the App publishes on the SHA is the approval."""
        self.assertEqual(re.findall(r"(?m)^  ([a-z-]+):\n    name:", self.text), ["gate"])
        self.assertNotIn("/reviews", self.text)
        self.assertNotIn("pull_request_review", self.text)
        self.assertIn("FAMILY: ${{ inputs.family || 'none' }}", self.text)  # a pull request event approves nothing

    @unittest.skipIf(os.name == "nt" or not shutil.which("bash"), "runs a step of an Ubuntu job")
    def test_the_dispatched_family_reaches_the_gate(self):
        scratch = REPO / "scratch"
        scratch.mkdir(exist_ok=True)
        for family in ("none", "codex"):
            with self.subTest(family=family), tempfile.TemporaryDirectory(dir=scratch, prefix="tmp-mergeclass-") as raw:
                folder = Path(raw)
                (folder / "output").write_text("", encoding="utf-8")
                stubs = {"python": 'printf "%s\\n" "$@" > "${STUB_DIR}/python.args"'}
                self.assertEqual(self.run_step("Classify the change and look for the approval", folder, stubs, FAMILY=family), 0)
                args = (folder / "python.args").read_text(encoding="utf-8").splitlines()
                self.assertEqual(args[args.index("--approval") + 1], family)

    @unittest.skipIf(os.name == "nt" or not shutil.which("bash"), "runs a step of an Ubuntu job")
    def test_the_inputs_are_checked_before_anything_uses_them(self):
        names = re.findall(r"^      - name: (.+)$", self.text, re.M)
        self.assertEqual(names[0], "Refuse malformed inputs")
        scratch = REPO / "scratch"
        scratch.mkdir(exist_ok=True)
        cases = (("7", OTHER, 0), ("7/../1", OTHER, 1), ("7", "main", 1), ("7", OTHER[:39], 1), ("7", "../../pulls/29", 1),
                 ("7", OTHER + "\nx", 1), ("", OTHER, 1))
        for number, sha, step_code in cases:
            with self.subTest(number=number, sha=sha), tempfile.TemporaryDirectory(dir=scratch, prefix="tmp-mergeclass-") as raw:
                self.assertEqual(self.run_step(names[0], Path(raw), PR_NUMBER=number, HEAD_SHA=sha), step_code)

    def test_the_only_write_permission_is_the_app_token_for_statuses(self):
        granted = re.findall(r"^\s+([a-z-]+):\s*write\b", self.text, re.M)
        self.assertEqual(granted, ["permission-statuses"])  # only the App's token writes anything
        self.assertNotIn("write-all", self.text)

    def test_no_job_is_named_like_the_required_status(self):
        """A check run and a commit status with one name must both pass: the job would keep `merge-class` red or green."""
        for path in sorted(self.PATH.parent.glob("*.yml")):
            text = path.read_text(encoding="utf-8")
            jobs = text[text.index("\njobs:\n"):]
            with self.subTest(workflow=path.name):
                self.assertNotRegex(jobs, r"(?m)^  merge-class:|^    name:\s*['\"]?merge-class['\"]?\s*$")
        self.assertIn("name: merge-class-gate", self.text)

    def test_the_status_is_pending_before_anything_can_fail_and_published_whatever_fails(self):
        names = re.findall(r"^      - name: (.+)$", self.text, re.M)
        self.assertEqual(names[2], "Mark the head as not decided")  # after the input check and the App token
        self.assertEqual(names[-1], "Publish the verdict")
        self.assertIn("state=pending", self.step(names[2]))
        self.assertNotIn("state=success", self.text)
        self.assertNotIn("continue-on-error", self.text)
        self.assertRegex(self.text, r"group: merge-class-\$\{\{ github\.event\.pull_request\.head\.sha \|\| inputs\.sha \}\}")

    def step(self, name):
        """The shell script of one workflow step."""
        block = self.text.split(f"- name: {name}\n", 1)[1].split("\n      - name: ")[0].split("\n\n  ")[0]
        lines = block.split("        run: |\n", 1)[1].split("\n")
        return "\n".join(line[10:] for line in lines if not line or line.startswith(" " * 10))

    def run_step(self, name, folder: Path, stubs=None, **env):
        """Run one step as Actions does (`bash -eo pipefail`), with `gh` and `python` replaced by stubs on PATH."""
        defaults = {"gh": 'printf "%s\\n" "$@" > "${STUB_DIR}/gh.args"', "python": 'echo "${STUB_SUMMARY}"; exit "${STUB_EXIT}"'}
        for tool, script in {**defaults, **(stubs or {})}.items():
            (folder / tool).write_text(f"#!/bin/sh\n{script}\n", encoding="utf-8")
            (folder / tool).chmod(0o755)
        (folder / "main-sha.txt").write_text(SHA + "\n", encoding="utf-8")
        environment = {**os.environ, "PATH": f"{folder}{os.pathsep}{os.environ['PATH']}", "STUB_DIR": str(folder),
                       "RUNNER_TEMP": str(folder), "GITHUB_OUTPUT": str(folder / "output"), "HEAD_SHA": OTHER,
                       "REPO": "owner/repo", "GH_TOKEN": "stub", "RUN_URL": "https://example.invalid/run",
                       "PR_NUMBER": "1", "FAMILY": "none", **env}
        return subprocess.run(["bash", "--noprofile", "--norc", "-eo", "pipefail", "-c", self.step(name)],
                              env=environment, capture_output=True, text=True).returncode

    def published(self, folder: Path):
        args = (folder / "gh.args").read_text(encoding="utf-8").splitlines()
        self.assertEqual(args[:2], ["api", f"repos/owner/repo/statuses/{OTHER}"])
        fields = dict(value.split("=", 1) for value in args if "=" in value)
        self.assertEqual(fields["context"], "merge-class")
        return fields["state"], fields["description"]

    @unittest.skipIf(os.name == "nt" or not shutil.which("bash"), "runs the steps of an Ubuntu job")
    def test_each_gate_result_publishes_its_status_and_only_a_pass_is_success(self):
        scratch = REPO / "scratch"
        scratch.mkdir(exist_ok=True)
        cases = ((gate.PASS, 0, "success"), (gate.WAITING, 0, "pending"), (gate.ERROR, 1, "failure"), (2, 2, "failure"),
                 (127, 127, "failure"), (137, 137, "failure"))  # script missing, script killed
        for exit_code, step_code, state in cases:
            with self.subTest(exit_code=exit_code), tempfile.TemporaryDirectory(dir=scratch, prefix="tmp-mergeclass-") as raw:
                folder = Path(raw)
                (folder / "output").write_text("", encoding="utf-8")
                summary = "x" * 200
                self.assertEqual(self.run_step("Classify the change and look for the approval", folder,
                                               STUB_EXIT=str(exit_code), STUB_SUMMARY=summary), step_code)
                outputs = dict(line.split("=", 1) for line in (folder / "output").read_text(encoding="utf-8").splitlines())
                self.assertEqual(self.run_step("Publish the verdict", folder, VERDICT=outputs.get("verdict", "")), 0)
                self.assertEqual(self.published(folder), (state, summary[:140]))

    @unittest.skipIf(os.name == "nt" or not shutil.which("bash") or not shutil.which("jq"), "runs a step of an Ubuntu job")
    def test_only_an_open_pull_request_of_this_repository_is_classified(self):
        """Re-running the gate of a closed PR must not publish a success on a head that an open PR shares."""
        scratch = REPO / "scratch"
        scratch.mkdir(exist_ok=True)
        stubs = {"gh": 'case "$*" in *actions/runs*) echo "[]" ;; *) cat "${STUB_DIR}/live.json" ;; esac',
                 "git": f'[ "$1" = rev-parse ] && echo {OTHER}; exit 0'}
        for state, source, step_code in (("open", "owner/repo", 0), ("closed", "owner/repo", 1), (None, "owner/repo", 1),
                                         ("open", "stranger/fork", 1)):
            with self.subTest(state=state, source=source), tempfile.TemporaryDirectory(dir=scratch, prefix="tmp-mergeclass-") as raw:
                folder = Path(raw)
                live = {"state": state, "head": {"sha": OTHER, "repo": {"full_name": source}}, "base": {"ref": "main"}, "body": ""}
                (folder / "live.json").write_text(json.dumps(live), encoding="utf-8")
                self.assertEqual(self.run_step("Read the live PR, and refuse a stale run", folder, stubs), step_code)
                self.assertEqual((folder / "main-runs.json").exists(), step_code == 0)

    @unittest.skipIf(os.name == "nt" or not shutil.which("bash"), "runs the steps of an Ubuntu job")
    def test_a_job_that_dies_before_the_gate_runs_is_a_failure(self):
        """A stale head, a wrong base or a git error stops the job first: no verdict and no gate output exist."""
        scratch = REPO / "scratch"
        scratch.mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(dir=scratch, prefix="tmp-mergeclass-") as raw:
            folder = Path(raw)
            self.assertEqual(self.run_step("Publish the verdict", folder, VERDICT=""), 0)
            self.assertEqual(self.published(folder)[0], "failure")
            self.assertEqual(self.run_step("Mark the head as not decided", folder), 0)
            self.assertEqual(self.published(folder)[0], "pending")

    def test_every_action_is_pinned_by_sha(self):
        for use in re.findall(r"\buses:\s*(\S+)", self.text):
            self.assertRegex(use, r"@[0-9a-f]{40}$")


class ActivationTests(unittest.TestCase):
    REQUIRED = ("aiws-checks", "windows-bootstrap", "evidence-loop-windows", "gitleaks", "Analyze (python)",
                "Analyze (actions)")

    def test_every_check_is_required_before_anything_can_merge_by_itself(self):
        policy = (REPO / "docs" / "auto-merge-policy.md").read_text(encoding="utf-8")
        steps = re.findall(r"(?m)^\d\. .+(?:\n   .+)*", policy.split("## 8. ")[1].split("\n## ")[0])
        require = next(i for i, step in enumerate(steps) if all(f"`{name}`" in step for name in self.REQUIRED))
        enable = next(i for i, step in enumerate(steps) if "*Allow auto-merge* on" in step)
        self.assertLess(require, enable)
        self.assertIn("GitHub Actions", steps[require])  # a fixed source for each, aiws-checks too

    def test_every_required_check_reports_on_every_pull_request(self):
        """A required check that never reports leaves main stuck."""
        produced = set()
        for path in (REPO / ".github" / "workflows").glob("*.yml"):
            text = path.read_text(encoding="utf-8")
            events = text.split("\non:\n")[1].split("\npermissions:")[0]
            if not re.search(r"(?m)^  pull_request:", events):
                continue
            self.assertNotRegex(events, r"(?m)^\s+paths(-ignore)?:", path.name)
            for name in re.findall(r"(?m)^    name: (.+)$", text):
                if "${{ matrix.language }}" in name:
                    languages = re.search(r"language: \[(.+)\]", text).group(1).split(", ")
                    produced.update(name.replace("${{ matrix.language }}", language) for language in languages)
                else:
                    produced.add(name)
        self.assertEqual([name for name in self.REQUIRED if name not in produced], [])


if __name__ == "__main__":
    unittest.main()

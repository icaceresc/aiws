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
                     "docs/evil.bat", "docs/evil.js", "docs/evil.exe", "docs/evil.psm1", "project/run.cmd"):  # not an allowed type
            with self.subTest(path=path):
                self.assertEqual(gate.classify_path(path)[0], "human-only")

    def test_safe(self):
        for path in ("README.md", "README.es.md", "CHANGELOG.md", "docs/hero-dark.svg", "docs/upgrade-from-0.9.md",
                     "assets/logo.png", "evals/README.md", "evals/aiws-09400/s2-cost/baseline.json",
                     "integrations/orca/README.md", "integrations/orca/smart-routing.md",
                     "project/context.md", "project/plans/jp-aiws-half.md"):
            with self.subTest(path=path):
                self.assertEqual(gate.classify_path(path), ("safe", gate.classify_path(path)[1], True))

    def test_invalid_paths_fail_closed(self):
        for path in ("", "/etc/passwd", "../x", "a/../b", "a//b", "docs\\evil.txt", "docs/auto-merge-policy.md.",
                     "docs/evil.py.", " docs/x.md", "docs/x.md ", "docs/ x.md", "docs/a\x01b.md", "docs/\ufffd.md"):
            with self.subTest(path=path):
                self.assertEqual(gate.classify_path(path)[0], "human-only")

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
        unlisted = [p for p in gate.tracked_files(REPO) if not gate.classify_path(p)[2]]
        self.assertEqual(unlisted, [])


class ApprovalTests(unittest.TestCase):
    def test_author_must_be_stated_exactly_once(self):
        self.assertEqual(gate.author_family("text\nAIWS-AUTHOR family=claude\n"), "claude")
        self.assertIsNone(gate.author_family("no marker"))
        self.assertIsNone(gate.author_family("AIWS-AUTHOR family=claude\nAIWS-AUTHOR family=codex"))
        self.assertIsNone(gate.author_family("AIWS-AUTHOR family=gpt"))
        self.assertEqual(gate.author_family("AIWS-AUTHOR family=claude\nAIWS-AUTHOR family=claude"), "claude")

    def test_only_another_family_on_the_exact_sha_counts(self):
        ok = f"looks good\nAIWS-APPROVE family=codex sha={SHA}\n"
        self.assertEqual(gate.approving_families([ok], SHA, "claude"), {"codex"})
        self.assertEqual(gate.approving_families([ok], SHA.upper(), "claude"), {"codex"})
        self.assertEqual(gate.approving_families([ok], OTHER, "claude"), set())            # another commit
        self.assertEqual(gate.approving_families([ok], SHA, "codex"), set())               # the author's own family
        self.assertEqual(gate.approving_families([ok], SHA, None), set())                  # no author stated
        self.assertEqual(gate.approving_families([f"AIWS-APPROVE family=codex sha={SHA[:39]}"], SHA, "claude"), set())
        self.assertEqual(gate.approving_families([f"  AIWS-APPROVE family=codex sha={SHA}"], SHA, "claude"), set())
        self.assertEqual(gate.approving_families([f"> AIWS-APPROVE family=codex sha={SHA}"], SHA, "claude"), set())
        self.assertEqual(gate.approving_families([f"AIWS-APPROVE family=codex sha={SHA} extra"], SHA, "claude"), set())

    def test_markers_a_reader_cannot_see_do_not_count(self):
        marker = f"AIWS-APPROVE family=codex sha={SHA}"
        hidden = [f"```\n{marker}\n```", f"~~~\n{marker}\n~~~", f"<!--\n{marker}\n-->", f"> quoted\n{marker}",
                  f"> {marker}", f"text <!-- {marker} -->"]
        for body in hidden:
            with self.subTest(body=body):
                self.assertEqual(gate.approving_families([body], SHA, "claude"), set())
        self.assertEqual(gate.approving_families([f"fine\r\n{marker}\r\n"], SHA, "claude"), {"codex"})  # web UI line ends
        self.assertEqual(gate.approving_families([f"```\ncode\n```\n\n{marker}"], SHA, "claude"), {"codex"})
        self.assertEqual(gate.author_family("AIWS-AUTHOR family=claude\r\n"), "claude")
        self.assertIsNone(gate.author_family("<!-- AIWS-AUTHOR family=claude -->"))

    def test_hidden_markers_of_the_second_review_stay_hidden_and_real_ones_stay_visible(self):
        marker = f"AIWS-APPROVE family=codex sha={SHA}"
        hidden = [f"```\n{marker}", f"~~~\n{marker}", f"<!--\n{marker}", f"```\n```~\n{marker}\n```",
                  f"````\n```\n{marker}", f"<!--\n{marker}\n-->", f"> q\n{marker}"]
        for body in hidden:
            with self.subTest(hidden=body):
                self.assertEqual(gate.approving_families([body], SHA, "claude"), set())
        shown = [f"```foo```\n\n{marker}", f"```\n<!--\n```\n{marker}\n<!-- note -->", f"{marker}\n> quote",
                 f"> q\n\n{marker}", f"```\nx\n```\n{marker}"]
        for body in shown:
            with self.subTest(shown=body):
                self.assertEqual(gate.approving_families([body], SHA, "claude"), {"codex"})

    def test_hostile_text_is_scanned_in_linear_time(self):
        import time
        for text in (("`" * 1000 + "a\n") * 32 + "x" * 32000, "`" * 30000 + "\n" + "x" * 35000, "<!--" * 20000,
                     ">\n" * 30000):
            started = time.monotonic()
            gate.visible_lines(text)
            self.assertLess(time.monotonic() - started, 1.0)

    def test_evaluate_passes(self):
        code, summary, _ = gate.evaluate(["README.md", "docs/a.md"], author="claude", approvals={"codex"})
        self.assertEqual((code, summary.split(":")[0]), (gate.PASS, "PASS"))
        self.assertEqual(gate.PASS, 0)

    def test_evaluate_waits_for_the_human_or_the_other_family(self):
        safe = ["README.md", "docs/a.md"]
        for paths, approvals, irregular in ((safe, set(), frozenset()), ([*safe, "tools/check_all.py"], {"codex"}, frozenset()),
                                            (["new_folder/x"], {"codex"}, frozenset()), (safe, {"codex"}, frozenset(safe))):
            with self.subTest(paths=paths, approvals=approvals, irregular=irregular):
                code, summary, _ = gate.evaluate(paths, author="claude", approvals=approvals, irregular=irregular)
                self.assertEqual((code, summary.split(":")[0]), (gate.WAITING, "WAITING"))
                self.assertLessEqual(len(summary), 140)  # it becomes the commit status description
        self.assertNotIn(gate.WAITING, (0, 1, 2))  # never success, never what a crash or a usage error returns

    def test_evaluate_errors(self):
        for paths, author in ((["README.md"], None), (["tools/check_all.py"], None), ([], "claude")):
            with self.subTest(paths=paths, author=author):
                code, summary, _ = gate.evaluate(paths, author=author, approvals={"codex"})
                self.assertEqual((code, summary.split(":")[0]), (gate.ERROR, "FAIL"))


class CommandLineTests(unittest.TestCase):
    def run_main(self, *argv):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = gate.main(list(argv))
        return code, out.getvalue()

    def test_files_mode(self):
        self.assertEqual(self.run_main("--files", "README.md", "--author-family", "claude", "--approve", "codex")[0], 0)
        self.assertEqual(self.run_main("--files", "README.md", "--author-family", "claude", "--approve", "claude")[0], gate.WAITING)
        self.assertEqual(self.run_main("--files", "tools/check_all.py", "--author-family", "claude", "--approve", "codex")[0], gate.WAITING)
        self.assertEqual(self.run_main("--files", "README.md", "--approve", "codex")[0], gate.ERROR)  # no author

    def test_git_mode_reads_body_and_comments_of_a_throwaway_repository(self):
        scratch = REPO / "scratch"
        scratch.mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(dir=scratch, prefix="tmp-mergeclass-") as raw:
            repo = Path(raw)
            run = lambda *a: subprocess.run(["git", "-C", raw, "-c", "user.name=t", "-c", "user.email=t@t", *a],
                                            check=True, capture_output=True, text=True)
            run("init", "-q", "-b", "main")
            (repo / "README.md").write_text("one\n", encoding="utf-8")
            run("add", "."); run("commit", "-q", "-m", "base")
            base = run("rev-parse", "HEAD").stdout.strip()
            (repo / "README.md").write_text("two\n", encoding="utf-8")
            run("commit", "-qam", "edit")
            head = run("rev-parse", "HEAD").stdout.strip()
            body, comments = repo / "body.txt", repo / "comments.json"
            body.write_text("AIWS-AUTHOR family=claude\n", encoding="utf-8")
            comments.write_text(json.dumps([[{"body": f"AIWS-APPROVE family=codex sha={head}", "author_association": "OWNER"}]]), encoding="utf-8")
            args = ("--repo", raw, "--base", base, "--head", head, "--pr-body-file", str(body), "--comments-file", str(comments))
            self.assertEqual(self.run_main(*args)[0], 0)
            comments.write_text(json.dumps([{"body": f"AIWS-APPROVE family=codex sha={base}", "author_association": "OWNER"}]), encoding="utf-8")
            self.assertEqual(self.run_main(*args)[0], gate.WAITING)  # approval of another commit
            self.assertEqual(self.run_main("--repo", raw, "--base", "nope", "--head", head)[0], 2)
            # a stranger's approval does not count, however well formed
            comments.write_text(json.dumps([[{"body": f"AIWS-APPROVE family=codex sha={head}", "author_association": "NONE"}]]),
                                encoding="utf-8")
            self.assertEqual(self.run_main(*args)[0], gate.WAITING)
            body.write_text("no marker\n", encoding="utf-8")
            self.assertEqual(self.run_main(*args)[0], gate.ERROR)
            body.write_text("AIWS-AUTHOR family=claude\n", encoding="utf-8")
            comments.write_text("not json", encoding="utf-8")
            self.assertEqual(self.run_main(*args)[0], 2)

    def test_a_symlink_or_an_executable_under_a_safe_folder_is_human_only(self):
        scratch = REPO / "scratch"
        scratch.mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(dir=scratch, prefix="tmp-mergeclass-") as raw:
            repo = Path(raw)
            run = lambda *a: subprocess.run(["git", "-C", raw, "-c", "user.name=t", "-c", "user.email=t@t", *a],
                                            check=True, capture_output=True, text=True)
            run("init", "-q", "-b", "main")
            (repo / "README.md").write_text("one\n", encoding="utf-8")
            run("add", "."); run("commit", "-q", "-m", "base")
            base = run("rev-parse", "HEAD").stdout.strip()
            blob = subprocess.run(["git", "-C", raw, "hash-object", "-w", "--stdin"], input="target", check=True,
                                  capture_output=True, text=True).stdout.strip()
            for name, mode in (("project/link.md", "120000"), ("project/run.md", "100755"), ("project/sub.md", "160000")):
                run("update-index", "--add", "--cacheinfo", f"{mode},{blob if mode != '160000' else base},{name}")
                run("commit", "-q", "-m", name)
                head = run("rev-parse", "HEAD").stdout.strip()
                body, comments = repo / "body.txt", repo / "comments.json"
                body.write_text("AIWS-AUTHOR family=claude\n", encoding="utf-8")
                comments.write_text(json.dumps([{"body": f"AIWS-APPROVE family=codex sha={head}", "author_association": "OWNER"}]),
                                    encoding="utf-8")
                code, text = self.run_main("--repo", raw, "--base", base, "--head", head, "--pr-body-file", str(body),
                                           "--comments-file", str(comments))
                with self.subTest(name=name):
                    self.assertEqual(code, gate.WAITING, text)
                    self.assertIn("not a plain file", text)
                run("reset", "-q", "--hard", base)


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

    def test_the_only_write_permission_is_the_commit_status(self):
        self.assertEqual(re.findall(r"^\s+([a-z-]+):\s*write\b", self.text, re.M), ["statuses"])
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
        self.assertEqual(names[0], "Mark the head as not decided")
        self.assertEqual(names[-1], "Publish the verdict")
        self.assertIn("state=pending", self.step(names[0]))
        self.assertNotIn("state=success", self.text)
        self.assertIn("if: ${{ !cancelled() }}", self.text.split("- name: Publish the verdict")[1])
        self.assertNotIn("continue-on-error", self.text)
        self.assertRegex(self.text, r"concurrency:\n  group: merge-class-\$\{\{ github\.event\.pull_request\.head\.sha \}\}")

    def step(self, name):
        """The shell script of one workflow step."""
        block = self.text.split(f"- name: {name}\n", 1)[1].split("\n      - name: ")[0]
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
                       "REPO": "owner/repo", "GH_TOKEN": "stub", "RUN_URL": "https://example.invalid/run", **env}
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
    def test_only_an_open_pull_request_is_classified(self):
        """Re-running the gate of a closed PR must not publish a success on a head that an open PR shares."""
        scratch = REPO / "scratch"
        scratch.mkdir(exist_ok=True)
        stubs = {"gh": 'case "$*" in *comments*) echo "[]" ;; *) cat "${STUB_DIR}/live.json" ;; esac',
                 "git": f'[ "$1" = rev-parse ] && echo {OTHER}; exit 0'}
        for state, step_code in (("open", 0), ("closed", 1), (None, 1)):
            with self.subTest(state=state), tempfile.TemporaryDirectory(dir=scratch, prefix="tmp-mergeclass-") as raw:
                folder = Path(raw)
                live = {"state": state, "head": {"sha": OTHER}, "base": {"ref": "main"}, "body": ""}
                (folder / "live.json").write_text(json.dumps(live), encoding="utf-8")
                self.assertEqual(self.run_step("Read the live PR, and refuse a stale run", folder, stubs, PR_NUMBER="1"), step_code)
                self.assertEqual((folder / "comments.json").exists(), state == "open")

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


if __name__ == "__main__":
    unittest.main()

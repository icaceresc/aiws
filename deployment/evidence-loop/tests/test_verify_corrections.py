"""Regression checks for the verifier's trust inputs and integration policy."""

import importlib.util
import json
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

import test_verify
from test_verify import CONTROL, CONTROL_PATH, PATCH, PROBE_PATH, Fixture

from aiews_verify.runner import run_tests
from aiews_verify.verify import check


class RunnerIntegrityTests(unittest.TestCase):
    def test_rejects_unittest_result_and_runner_mutation(self):
        tree = Path.cwd()
        relative = "tests/test_fixture.py"
        spec = importlib.util.spec_from_file_location("tests.test_fixture", tree / relative)
        surfaces = (
            (unittest.TestResult, "stopTest"),
            (unittest.TextTestResult, "stopTest"),
            (unittest.runner.TextTestRunner, "run"),
            (unittest.result, "TestResult"),
        )
        for owner, name in surfaces:
            with self.subTest(owner=owner, name=name):
                original = getattr(owner, name)

                def run(result):
                    result.startTest(self)
                    patcher = patch.object(owner, name, object())
                    patcher.start()
                    self.addCleanup(patcher.stop)

                fake_suite = type("FixtureSuite", (), {"run": staticmethod(run)})()
                with (
                    patch.object(sys, "path", sys.path.copy()),
                    patch("importlib.util.find_spec", return_value=spec),
                    patch.object(unittest.TestLoader, "loadTestsFromName", return_value=fake_suite),
                ):
                    try:
                        with self.assertRaisesRegex(ValueError, "unittest implementation changed"):
                            run_tests(tree, relative)
                    finally:
                        setattr(owner, name, original)
                        self.doCleanups()


class VerifierPolicyTests(Fixture):
    def test_refuses_undeclared_support_even_when_it_is_unchanged(self):
        fix = self.git_repo.resolve(f"{self.base}^")
        self.candidate("Add an assertion helper to the fixture", {
            "fixture_support.py": "EXPECTED_STATUS = 200\n",
            CONTROL_PATH: "from fixture_support import EXPECTED_STATUS\n"
                          + CONTROL.replace('send(request), 200', 'send(request), EXPECTED_STATUS'),
        })
        self.register("refund", fix, probe=True)
        trusted = self.commit("Register control that requires fixture support")
        code, result = check(self.git_repo, trusted, trusted)
        self.assertEqual((1, "FAIL"), (code, result["verdict"]), result)
        self.assertEqual("FAIL", result["stages"][1]["verdict"])

    def test_declared_support_restored_and_changed_or_deleted_support_refused(self):
        fix = self.git_repo.resolve(f"{self.base}^")
        support = "fixture_tools/constants.py"
        self.candidate("Add a declared support module", {
            support: "EXPECTED_STATUS = 200\n",
            CONTROL_PATH: "from fixture_tools.constants import EXPECTED_STATUS\n"
                          + CONTROL.replace('send(request), 200', 'send(request), EXPECTED_STATUS'),
        })
        self.register("refund", fix, probe=True, support=(support,))
        self.base = self.commit("Pin the support file bytes")
        self.verify("unchanged trusted support", {"notes.txt": "Fixture note"}, "PASS")
        for name, content in (("changed", "EXPECTED_STATUS = 201\n"), ("deleted", None)):
            with self.subTest(name=name):
                result = self.verify(name, {support: content}, "FAIL")
                self.assertIn("trusted support file missing or changed", str(result["findings"]))
                self.assertEqual("PASS", result["stages"][1]["verdict"])
        result = self.verify("colliding production namespace", {"src/fixture_tools.py": "version = 1\n"}, "FAIL")
        self.assertIn("shadows the trusted support namespace", str(result["findings"]))

    def test_control_check_refuses_incomplete_reverse_fix(self):
        self.run_git("switch", "-q", "--detach", self.base)
        self.write("src/catalog.py", "currency = 'GBP'\n")
        self.write("src/shipping.py", "destination = 'old zone'\n")
        previous = self.commit("Initial catalog and destination")
        self.write("src/catalog.py", "currency = 'EUR'\n")
        self.write("src/shipping.py", "destination = 'new zone'\n")
        self.write(CONTROL_PATH, "import unittest\nfrom src.catalog import currency\n"
                                  "class Currency(unittest.TestCase):\n"
                                  "    def test_currency(self):\n"
                                  "        self.assertEqual(currency, 'EUR')\n")
        fix = self.commit("Update catalog and shipping in one recorded fix")
        self.write(PATCH, self.run_git("diff", "--binary", fix, previous, "--", "src/catalog.py").stdout)
        self.register("refund", fix)
        commit = self.commit("Register a partial inverse of the complete change")
        run = self.cli("control-check", "--repo", self.repo, "--commit", commit, "--control", "refund")
        result = json.loads(run.stdout)
        self.assertEqual((1, "FAIL", False),
                         (run.returncode, result["verdict"], result["replay_fails_on_defect"]), result)
        self.assertIn("patch does not restore the complete recorded defect sources", str(result["findings"]))

    def test_control_check_requires_a_declared_contract_to_distinguish_defect(self):
        fix = self.git_repo.resolve(f"{self.base}^")
        self.candidate("Define a contract for the stable endpoint only", {
            PROBE_PATH: """def collect():
    from refund import build_request
    return build_request('Oak-Corner', 'INV-29', 1250, '123456789012')['path']

def judge(path):
    return [] if path == '/v2/refunds' else ['wrong endpoint']
""",
        })
        self.register("refund", fix, probe=True)
        commit = self.commit("Pin endpoint contract")
        run = self.cli("control-check", "--repo", self.repo, "--commit", commit, "--control", "refund")
        result = json.loads(run.stdout)
        self.assertEqual((1, "FAIL", True, False), (run.returncode, result["verdict"],
                         result["passes_on_commit"], result["replay_fails_on_defect"]), result)
        self.assertIn("declared contract did not independently reject", str(result["findings"]))

    def test_control_check_requires_fix_ancestry(self):
        unrelated = self.candidate("Alternate documentation revision", {"guide.txt": "Other fixture"},
                                   start=self.defect_commit)
        self.run_git("switch", "-q", "--detach", self.base)
        self.register("refund", unrelated, probe=True)
        commit = self.commit("Reference the alternate documentation revision")
        run = self.cli("control-check", "--repo", self.repo, "--commit", commit, "--control", "refund")
        result = json.loads(run.stdout)
        self.assertEqual((1, "FAIL", False), (run.returncode, result["verdict"],
                                             result["replay_fails_on_defect"]), result)
        self.assertIn("ancestors of the checked commit", str(result["findings"]))


class LinearHistoryTests(Fixture):
    integrate_cli = test_verify.IntegrationTests.integrate_cli
    target = test_verify.IntegrationTests.target
    clone_lab = test_verify.IntegrationTests.clone_lab
    push = test_verify.IntegrationTests.push

    def merge_documentation(self, repo):
        self.run_git("switch", "-qc", "documentation", repo=repo)
        (repo / "guide.txt").write_bytes(b"Fixture guide\n")
        self.run_git("add", "guide.txt", repo=repo)
        self.run_git("commit", "-qm", "Write guide", repo=repo)
        self.run_git("switch", "-q", "protected", repo=repo)
        self.run_git("merge", "--no-ff", "-qm", "Merge guide", "documentation", repo=repo)
        return self.git_repo.resolve("HEAD") if repo == self.repo else None

    def test_integrate_requires_linear_history(self):
        merged = self.merge_documentation(self.repo)
        self.git_repo.git("update-ref", "refs/heads/proposed", merged)
        self.run_git("switch", "-q", "--detach", self.base)
        self.git_repo.git("update-ref", "refs/heads/protected", self.base, merged)
        code, result = self.integrate_cli("proposed")
        self.assertEqual((3, "REVIEW", self.base), (code, result["verdict"], self.target()), result)

    def test_hook_requires_linear_history(self):
        bare, clone = self.clone_lab()
        self.merge_documentation(clone)
        result = self.push(clone, "HEAD:refs/heads/protected")
        self.assertNotEqual(0, result.returncode, result.stderr)
        self.assertIn(b"Evidence Loop REVIEW", result.stderr)
        self.assertEqual(self.base, bare.resolve("protected"))

    def test_integrate_reviews_merge_behind_linear_tip_with_explicit_base(self):
        merged = self.merge_documentation(self.repo)
        tip = self.candidate("Amend a fixture guide", {"guide.txt": "Updated guide"}, start=merged)
        self.git_repo.git("update-ref", "refs/heads/protected", self.base, merged)
        code, result = self.integrate_cli(tip, "--base", merged)
        self.assertEqual((3, "REVIEW", self.base), (code, result["verdict"], self.target()), result)

    def test_hook_reviews_merge_behind_linear_tip(self):
        bare, clone = self.clone_lab()
        self.merge_documentation(clone)
        (clone / "guide.txt").write_bytes(b"Updated guide\n")
        self.run_git("commit", "-qam", "Amend a fixture guide", repo=clone)
        result = self.push(clone, "HEAD:refs/heads/protected")
        self.assertNotEqual(0, result.returncode, result.stderr)
        self.assertIn(b"Evidence Loop REVIEW", result.stderr)
        self.assertEqual(self.base, bare.resolve("protected"))

    def test_integrate_accepts_multiple_linear_commits(self):
        first = self.candidate("Write a fixture guide", {"guide.txt": "Initial guide"})
        tip = self.candidate("Amend a fixture guide", {"guide.txt": "Updated guide"}, start=first)
        code, result = self.integrate_cli(tip)
        self.assertEqual((0, "PASS", tip), (code, result["verdict"], self.target()), result)

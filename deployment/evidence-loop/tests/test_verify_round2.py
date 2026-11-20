"""Defensive regression tests for runner, namespace, ref, and replay invariants."""

import importlib.util
import json
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

import test_verify
from test_verify import CONTROL, CONTROL_PATH, PATCH, Fixture

from aiews_verify.runner import run_tests


class RecorderTests(unittest.TestCase):
    def test_refuses_recorder_class_or_instance_changes(self):
        tree = Path.cwd()
        relative = "tests/test_fixture.py"
        spec = importlib.util.spec_from_file_location("tests.test_fixture", tree / relative)

        def replace_class_callback(result):
            return patch.object(type(result), "addFailure", object())

        def replace_static_callback(result):
            return patch.object(type(result), "record_exception", staticmethod(str))

        def add_instance_callback(result):
            return patch.object(result, "addSkip", object())

        for fixture in (replace_class_callback, replace_static_callback, add_instance_callback):
            with self.subTest(fixture=fixture.__name__):
                changes = []

                def run(result):
                    result.startTest(self)
                    change = fixture(result)
                    change.start()
                    changes.append(change)

                fake_suite = type("FixtureSuite", (), {"run": staticmethod(run)})()
                with (
                    patch.object(sys, "path", sys.path.copy()),
                    patch("importlib.util.find_spec", return_value=spec),
                    patch.object(unittest.TestLoader, "loadTestsFromName", return_value=fake_suite),
                ):
                    try:
                        with self.assertRaisesRegex(ValueError, "implementation changed"):
                            run_tests(tree, relative)
                    finally:
                        for change in reversed(changes):
                            change.stop()


class SupportTests(Fixture):
    def test_refuses_nested_support_namespace_overlap(self):
        fix = self.git_repo.resolve(f"{self.base}^")
        support = "fixture_bundle/auxiliary/stats.py"
        self.candidate("Add a nested trusted support module", {
            support: "EXPECTED_STATUS = 200\n",
            CONTROL_PATH: "from fixture_bundle.auxiliary.stats import EXPECTED_STATUS\n"
                          + CONTROL.replace("send(request), 200", "send(request), EXPECTED_STATUS"),
        })
        self.register("refund", fix, probe=True, support=(support,))
        self.base = self.commit("Pin nested trusted support")
        for rel in ("src/stats.py", "src/auxiliary/addon.py", "src/extra/stats/__init__.py", "src/STATS.PY"):
            with self.subTest(path=rel):
                result = self.verify("Overlapping production namespace", {rel: "VERSION = 1\n"}, "FAIL")
                self.assertIn("trusted support namespace", str(result["findings"]))


class RefIdentityTests(Fixture):
    clone_lab = test_verify.IntegrationTests.clone_lab
    push = test_verify.IntegrationTests.push

    def test_hook_refuses_noncanonical_spellings(self):
        bare, clone = self.clone_lab()
        (clone / "notes.txt").write_bytes(b"Notes from the fixture\n")
        self.run_git("add", "notes.txt", repo=clone)
        self.run_git("commit", "-qm", "Clean documentation change", repo=clone)
        for ref in ("Protected", "PROTECTED", "pRoTeCtEd"):
            with self.subTest(ref=ref):
                pushed = self.push(clone, f"HEAD:refs/heads/{ref}")
                self.assertNotEqual(0, pushed.returncode, pushed.stderr)
                self.assertIn(b"noncanonical ref", pushed.stderr)
                self.assertEqual(self.base, bare.resolve("refs/heads/protected"))

    def test_integrate_refuses_noncanonical_target(self):
        candidate = self.candidate("Clean documentation change", {"notes.txt": "Fixture notes"})
        result = self.cli("integrate", "--repo", self.repo, "--target", "PROTECTED", "--candidate", candidate)
        self.assertNotEqual(0, result.returncode)
        self.assertIn("noncanonical ref", str(json.loads(result.stdout)["findings"]))
        self.assertEqual(self.base, self.git_repo.resolve("refs/heads/protected"))

    def test_hook_refuses_folded_alias_of_packed_ref(self):
        bare, clone = self.clone_lab()
        self.run_git("pack-refs", "--all", repo=bare.root)
        pushed = self.push(clone, "HEAD:refs/heads/PROTECTED")
        self.assertNotEqual(0, pushed.returncode, pushed.stderr)
        self.assertIn(b"noncanonical ref", pushed.stderr)
        self.assertEqual(self.base, bare.resolve("refs/heads/protected"))

    def test_integrate_refuses_symbolic_target(self):
        candidate = self.candidate("Clean documentation change", {"notes.txt": "Fixture notes"})
        self.run_git("symbolic-ref", "refs/heads/alias", "refs/heads/protected")
        result = self.cli("integrate", "--repo", self.repo, "--target", "alias", "--candidate", candidate)
        self.assertNotEqual(0, result.returncode)
        self.assertIn("noncanonical ref", str(json.loads(result.stdout)["findings"]))
        self.assertEqual(self.base, self.git_repo.resolve("refs/heads/protected"))


class ReplaySpecificityTests(Fixture):
    def multifile(self, paths, control):
        for path in paths:
            self.write(path, "VALUE = 1\n")
        defect = self.commit("Record fixture defect inputs")
        for path in paths:
            self.write(path, "VALUE = 2\n")
        self.write(CONTROL_PATH, control)
        fix = self.commit("Fix fixture inputs")
        self.write(PATCH, self.run_git("diff", "--binary", fix, defect, "--", "src/").stdout)
        self.register("refund", fix)
        return self.commit("Register multi-file replay")

    def test_refuses_control_that_detects_only_one_changed_file(self):
        control = """import unittest
from pricing import VALUE

class PricingControl(unittest.TestCase):
    def test_pricing(self):
        self.assertEqual(VALUE, 2)
"""
        for paths in (
            ("src/pricing.py", "src/region.py"),
            ("src/pricing.py", "src/region.py", "src/packing.py"),
            ("src/pricing.py", "src/limits/defaults.py"),
        ):
            with self.subTest(paths=paths):
                self.run_git("switch", "-q", "--detach", self.base)
                commit = self.multifile(paths, control)
                run = self.cli("control-check", "--repo", self.repo, "--commit", commit, "--control", "refund")
                result = json.loads(run.stdout)
                self.assertNotEqual(0, run.returncode, result)
                self.assertTrue(result["passes_on_commit"], result)
                self.assertFalse(result["replay_fails_on_defect"], result)
                self.assertIn("isolated replay", str(result["findings"]))

    def test_control_detects_each_file_independently(self):
        commit = self.multifile(("src/pricing.py", "src/region.py"), """import unittest
from pricing import VALUE as PRICE
from region import VALUE as REGION

class ProductControl(unittest.TestCase):
    def test_price_and_region(self):
        self.assertEqual((PRICE, REGION), (2, 2))
""")
        run = self.cli("control-check", "--repo", self.repo, "--commit", commit, "--control", "refund")
        result = json.loads(run.stdout)
        self.assertEqual(0, run.returncode, result)
        self.assertTrue(result["replay_fails_on_defect"], result)
        self.assertEqual(["src/pricing.py", "src/region.py"],
                         [item["path"] for item in result["replay"]["isolated_replays"]])


class ContractCoverageTests(Fixture):
    def test_receipt_identifies_contract_coverage(self):
        candidate = self.candidate("Clean documentation change", {"notes.txt": "Fixture notes"})
        run = self.cli("integrate", "--repo", self.repo, "--target", "protected", "--candidate", candidate,
                       "--receipts", self.root / "receipts")
        result = json.loads(run.stdout)
        self.assertEqual(0, run.returncode, result)
        receipt = json.loads(Path(result["receipt"]).read_bytes())
        self.assertEqual({
            "in_process_stages": "tamper-evident, not tamper-proof",
            "contract_stage": True,
        }, receipt["independence"])
        self.assertEqual([{"id": "refund", "probe": "evidence/contracts/refund.py", "verdict": "PASS"}],
                         receipt["contract_coverage"])

    def test_check_reports_when_there_is_no_independent_probe(self):
        fix = self.git_repo.resolve(f"{self.base}^")
        self.register("refund", fix)
        self.base = self.commit("Register control without a probe")
        result = self.verify("Clean documentation change", {"notes.txt": "Fixture notes"}, "PASS")
        self.assertEqual({
            "in_process_stages": "tamper-evident, not tamper-proof",
            "contract_stage": False,
        }, result["independence"])
        self.assertEqual([], result["contract_coverage"])

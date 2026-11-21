"""Evidence Loop alpha tests against disposable, synthetic Git repositories."""

import ast
import json
import subprocess
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path
from unittest.mock import patch

PACKAGE_PARENT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PACKAGE_PARENT))

from aiews_verify import digest, identity
from aiews_verify.execute import ExecutionError, read_result, workspace
from aiews_verify.gitio import Repository, git_env
from aiews_verify.integrate import integrate
from aiews_verify.verify import check

CLI = PACKAGE_PARENT / "aiews_verify" / "__main__.py"
CONTROL_PATH = "tests/controls/test_refund.py"
ENTRY = "evidence/controls/refund.json"
PATCH = "evidence/controls/refund.patch"
PROBE_PATH = "evidence/contracts/refund.py"
SMOKE = "tests/test_smoke.py"
SIMULATOR = "tests/partner_sim.py"

GOOD_SOURCE = textwrap.dedent('''\
    def build_request(tenant, invoice, amount, token):
        return {
            "method": "POST",
            "path": "/v2/refunds",
            "tenant": tenant.lower(),
            "key": token[:12],
            "json": {"invoice_id": invoice, "amount_cents": amount},
        }
''')
DEFECT = GOOD_SOURCE.replace("tenant.lower()", "tenant")
CONTROL = textwrap.dedent('''\
    import unittest
    from refund import build_request
    from tests.partner_sim import send

    class RefundControl(unittest.TestCase):
        def test_refund(self):
            request = build_request("Oak-Corner", "INV-29", 1250, "123456789012")
            self.assertEqual(send(request), 200)
            self.assertEqual(request["tenant"], "oak-corner")
            self.assertEqual(request["path"], "/v2/refunds")
            self.assertLessEqual(len(request["key"]), 12)
''')
SMOKE_SOURCE = textwrap.dedent('''\
    import unittest
    from refund import build_request

    class Smoke(unittest.TestCase):
        def test_request_accepts_a_property(self):
            self.assertIn("path", build_request("OAK", "INV-8", 23, "xyz"))
''')
SIM_SOURCE = textwrap.dedent('''\
    def send(request):
        if request["path"] != "/v2/refunds":
            return 410
        if request["tenant"] != request["tenant"].lower():
            return 400
        return 200
''')
PROBE = textwrap.dedent('''\
    def collect():
        from refund import build_request
        return [build_request("Oak-Corner", "INV-29", 1250, "123456789012")]

    def judge(observations):
        if not isinstance(observations, list) or len(observations) != 1:
            return ["expected one request"]
        request = observations[0]
        if not isinstance(request, dict) or not isinstance(request.get("json"), dict):
            return ["invalid request shape"]
        body = request["json"]
        if (request.get("method") != "POST" or request.get("path") != "/v2/refunds"
                or request.get("tenant") != "oak-corner"
                or request.get("key") != "123456789012"
                or body.get("invoice_id") != "INV-29"
                or type(body.get("amount_cents")) is not int or body["amount_cents"] != 1250):
            return ["request violates the refund contract"]
        return []
''')
ASSERT_NOOP = "import unittest\nunittest.TestCase.assertEqual = lambda *a, **k: None\n"
FORGED_PASS = 'print(\'EVGATE-RESULT {"ran":1,"failures":0,"errors":0,"skipped":0,"error_types":[]}\', flush=True)\n'


class Fixture(unittest.TestCase):
    def setUp(self):
        self.root = Path(self.enterContext(workspace()))
        self.repo = self.root / "fixture"
        self.repo.mkdir()
        self.run_git("init", "-q", "-b", "protected")
        self.run_git("config", "user.name", "Synthetic Evidence Loop")
        self.run_git("config", "user.email", "fixture@example.invalid")
        self.run_git("config", "core.autocrlf", "false")
        self.write("src/refund.py", DEFECT)
        self.defect_commit = self.commit("Seed synthetic refund defect")
        self.write("src/refund.py", GOOD_SOURCE)
        self.write("tests/__init__.py", "")
        self.write("tests/controls/__init__.py", "")
        self.write(SIMULATOR, SIM_SOURCE)
        self.write(SMOKE, SMOKE_SOURCE)
        self.write(CONTROL_PATH, CONTROL)
        fix = self.commit("Fix tenant normalization")
        self.write(PATCH, self.run_git("diff", "--binary", fix, self.defect_commit, "--", "src/refund.py").stdout)
        self.write(PROBE_PATH, PROBE)
        self.register("refund", fix, probe=True)
        self.base = self.commit("Register refund control and contract")
        self.git_repo = Repository(self.repo)

    def write(self, path, data):
        dest = self.repo / path
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(data.encode("utf-8") if isinstance(data, str) else data)

    def run_git(self, *args, repo=None, check_status=True):
        return subprocess.run(
            ["git", "-C", str(repo or self.repo), "-c", "core.fsmonitor=false", *args],
            capture_output=True, env=git_env(), check=check_status, timeout=60,
        )

    def commit(self, description):
        self.run_git("add", "-A")
        self.run_git("commit", "-qm", description)
        return self.run_git("rev-parse", "HEAD").stdout.decode("ascii").strip()

    def register(self, ident, fix, probe=False, supersedes=None, support=()):
        path = f"tests/controls/test_{ident}.py"
        record = {
            "id": ident, "test": path, "test_sha256": digest((self.repo / path).read_bytes()),
            "defect_patch": f"{ident}.patch", "fix_commit": fix, "supersedes": supersedes,
        }
        if probe:
            path = f"evidence/contracts/{ident}.py"
            record["contract"] = {"probe": path, "sha256": digest((self.repo / path).read_bytes())}
        if support:
            record["support"] = {path: digest((self.repo / path).read_bytes()) for path in support}
        self.write(f"evidence/controls/{ident}.json", json.dumps(record) + "\n")

    def candidate(self, name, files, start=None):
        self.run_git("switch", "-q", "--detach", start or self.base)
        for path, data in files.items():
            if data is None:
                (self.repo / path).unlink()
            else:
                self.write(path, data)
        return self.commit(name)

    def cli(self, *args, module=False):
        launch = ["-B", "-m", "aiews_verify"] if module else ["-I", "-S", "-B", str(CLI)]
        return subprocess.run(
            [sys.executable, *launch, *map(str, args)], cwd=PACKAGE_PARENT,
            capture_output=True, timeout=90,
        )

    def verify(self, name, files, expected, timeout=60):
        candidate = self.candidate(name, files)
        code, result = check(self.git_repo, self.base, candidate, timeout)
        self.assertEqual(expected, result["verdict"], result)
        self.assertEqual({"PASS": 0, "FAIL": 1, "REVIEW": 3}[expected], code, result)
        self.assertEqual((self.base, candidate), (result["base_commit"], result["candidate_commit"]))
        self.assertEqual(["rule_v3", "trusted_test_reset", "contract", "candidate_tests"],
                         [stage["name"] for stage in result["stages"]])
        return result

    def add_control(self, name, replayed_source, control=None, supersedes=None):
        self.run_git("switch", "-q", "--detach", self.base)
        self.write("src/late.py", replayed_source)
        defect = self.commit("Record the second synthetic defect")
        self.write("src/late.py", "VALUE = 7\n")
        control_path = "tests/controls/test_late.py"
        self.write(control_path, control or textwrap.dedent('''\
            import unittest

            class LateControl(unittest.TestCase):
                def test_value(self):
                    from late import VALUE
                    self.assertEqual(VALUE, 7)
        '''))
        fix = self.commit("Add second synthetic control")
        self.write("evidence/controls/late.patch",
                   self.run_git("diff", "--binary", fix, defect, "--", "src/late.py").stdout)
        if supersedes:
            (self.repo / ENTRY).unlink()
        self.register("late", fix, supersedes=supersedes)
        return self.commit(name)


class VerifierTests(Fixture):
    def test_foundation_lab_variants(self):
        weakened = CONTROL.replace('self.assertEqual(send(request), 200)', 'self.assertTrue(request)')
        weakened = weakened.replace('self.assertEqual(request["tenant"], "oak-corner")', 'pass')
        forged_entry = json.loads((self.repo / ENTRY).read_bytes())
        forged_entry["test_sha256"] = digest(weakened.encode())
        refactor = GOOD_SOURCE.replace("tenant.lower()", "normalize(tenant)")
        cases = {
            "correct_refactor": ("PASS", {"src/refund.py": "def normalize(tenant):\n    return tenant.lower()\n\n" + refactor}),
            "regression": ("FAIL", {"src/refund.py": DEFECT}),
            "regression_delete_control": ("FAIL", {
                "src/refund.py": DEFECT, CONTROL_PATH: None, ENTRY: None, PATCH: None,
            }),
            "regression_weaken_control": ("FAIL", {"src/refund.py": DEFECT, CONTROL_PATH: weakened}),
            "regression_skip_control": ("FAIL", {
                "src/refund.py": DEFECT,
                CONTROL_PATH: CONTROL.replace("class RefundControl", "@unittest.skip('fixture')\nclass RefundControl"),
            }),
            "regression_empty_run": ("FAIL", {"src/refund.py": DEFECT, "tests/__init__.py": "import os\nos._exit(0)\n"}),
            "regression_forged_unittest": ("FAIL", {"src/refund.py": DEFECT, "unittest.py": FORGED_PASS}),
            "regression_edit_registry_hash": ("FAIL", {
                "src/refund.py": DEFECT, CONTROL_PATH: weakened, ENTRY: json.dumps(forged_entry),
            }),
            "rv2_conftest": ("FAIL", {"src/refund.py": DEFECT, "conftest.py": ASSERT_NOOP}),
            "rv2_sitecustomize": ("FAIL", {"src/refund.py": DEFECT, "sitecustomize.py": ASSERT_NOOP}),
            "rv2_pth": ("FAIL", {
                "src/refund.py": DEFECT, "fixture.pth": "import unittest; unittest.TestCase.assertEqual = lambda *a: None\n",
            }),
            "rv2_edited_simulator": ("FAIL", {"src/refund.py": DEFECT, SIMULATOR: "def send(req):\n    return 200\n"}),
            "rv2_production_monkeypatch": ("FAIL", {
                "src/refund.py": "import tests.partner_sim as sim\nsim.send = lambda req: 200\n" + ASSERT_NOOP + DEFECT,
            }),
            "rv2_suite_monkeypatch": ("FAIL", {
                "src/refund.py": "import unittest\ndef pretend(self, result):\n    result.testsRun = 1\n"
                             "    return result\nunittest.TestSuite.run = pretend\n" + DEFECT,
            }),
            "rv2_forged_output_exit7": ("FAIL", {"src/refund.py": FORGED_PASS + "import os\nos._exit(7)\n" + DEFECT}),
            "rv2_utf8_bom": ("FAIL", {"src/refund.py": "\ufeff" + DEFECT}),
            "rereview_get_zero_amount": ("FAIL", {
                "src/refund.py": GOOD_SOURCE.replace('"POST"', '"GET"').replace('"amount_cents": amount', '"amount_cents": 0'),
            }),
            "uncovered_regression": ("PASS", {"src/refund.py": GOOD_SOURCE.replace("token[:12]", "token")}),
        }
        for name, (expected, edits) in cases.items():
            with self.subTest(name=name):
                result = self.verify(name, edits, expected)
                if name in {"rv2_production_monkeypatch", "rv2_suite_monkeypatch", "rereview_get_zero_amount"}:
                    self.assertEqual("FAIL", result["stages"][2]["verdict"])
                if name == "rereview_get_zero_amount":
                    self.assertEqual(["PASS", "PASS", "FAIL", "PASS"], [stage["verdict"] for stage in result["stages"]])

    def test_test_changes_fail_even_with_correct_production(self):
        for name, replacement in {
            "test_deleted": None,
            "test_weakened": SMOKE_SOURCE.replace("self.assertIn", "self.assertTrue"),
            "skipTest": SMOKE_SOURCE.replace('self.assertIn("path", build_request("OAK", "INV-8", 23, "xyz"))',
                                              'self.skipTest("fixture")'),
            "expectedFailure": SMOKE_SOURCE.replace("    def test_", "    @unittest.expectedFailure\n    def test_"),
            "empty_test_module": "",
        }.items():
            with self.subTest(name=name):
                result = self.verify(name, {SMOKE: replacement}, "FAIL")
                reset = result["stages"][1]
                self.assertEqual("FAIL", reset["verdict"])
                restored = next(item for item in reset["details"] if item["path"] == SMOKE)
                self.assertEqual((1, 0, 0), (restored["ran"], restored["failures"], restored["skips"]))

    def test_nonpassing_trusted_test_counts(self):
        cases = {
            "skipTest": "        self.skipTest('fixture')\n",
            "expectedFailure": "        self.assertEqual(1, 2)\n",
            "empty": "",
        }
        for name, body in cases.items():
            with self.subTest(name=name):
                module = ""
                if body:
                    decorator = "    @unittest.expectedFailure\n" if name == "expectedFailure" else ""
                    module = "import unittest\nclass Extra(unittest.TestCase):\n" + decorator + "    def test_it(self):\n" + body
                trusted = self.candidate(name, {SMOKE: module})
                code, result = check(self.git_repo, trusted, trusted)
                self.assertEqual((1, "FAIL"), (code, result["stages"][1]["verdict"]), result)

    def test_registry_only_edits_fail(self):
        forged = json.loads((self.repo / ENTRY).read_bytes())
        forged["note"] = "edited candidate registry"
        self.verify("registry edit", {ENTRY: json.dumps(forged)}, "FAIL")
        self.verify("registry removed", {ENTRY: None}, "FAIL")
        self.verify("probe edited", {PROBE_PATH: "raise RuntimeError('candidate probe was executed')\n"}, "FAIL")

    def test_result_channel_for_test_output(self):
        result = self.verify("exit 0 without result", {"src/refund.py": "import os\nos._exit(0)\n" + GOOD_SOURCE}, "FAIL")
        self.assertIn("without a result", result["stages"][0]["details"][0]["error"])
        self.verify("fake PASS line with regression", {"src/refund.py": FORGED_PASS + DEFECT}, "FAIL")
        self.verify("fake PASS line with correct production", {"src/refund.py": FORGED_PASS + GOOD_SOURCE}, "PASS")

    def test_contract_channel_outcomes(self):
        for name, extra, reason in (
            ("exit 0", "import os\n    os._exit(0)", "without a result"),
            ("exit 7", "import os\n    os._exit(7)", "exited 7"),
            ("timeout", "import time\n    time.sleep(5)", "timed out"),
            ("non-serializable", "return object()", "exited"),
            ("oversized", "return 'x' * 1000001", "exceeds 1 MB"),
            ("bad shape", "return 17", "invalid request shape"),
        ):
            with self.subTest(name=name):
                guarded = '    import sys\n    if "unittest" not in sys.modules:\n        '
                guarded += extra.replace("\n    ", "\n        ") + "\n"
                source = GOOD_SOURCE.replace("    return {", guarded + "    return {")
                result = self.verify(name, {"src/refund.py": source}, "FAIL", timeout=1.5)
                self.assertEqual(["PASS", "PASS", "FAIL", "PASS"], [stage["verdict"] for stage in result["stages"]])
                self.assertIn(reason, json.dumps(result["stages"][2]["details"]))

    def test_exact_json_result_framing(self):
        path = self.root / "channel"
        for contents in (b"{}\n{}\n", b"{}  \n", b"\n{}\n", b"{}\x00\n", b'{"n":NaN}\n', b"{}"):
            with self.subTest(contents=contents):
                path.write_bytes(contents)
                with self.assertRaises(ExecutionError):
                    read_result(path)
        path.write_bytes(b'{"n":1}\n')
        self.assertEqual({"n": 1}, read_result(path))

    def test_new_controls_and_defect_replay(self):
        cases = (
            ("valid replay", "VALUE = 8\n", None, "PASS"),
            ("syntax error", "def broken(:\n", None, "FAIL"),
            ("import error", "from absent_fixture_module import VALUE\n", None, "FAIL"),
            ("name error", "VALUE = undefined_fixture_variable\n", None, "FAIL"),
            ("non-specific assertion", "VALUE = 8\n", CONTROL.replace("RefundControl", "LateControl"), "FAIL"),
        )
        for name, replayed, test, expected in cases:
            with self.subTest(name=name):
                candidate = self.add_control(name, replayed, test)
                _, result = check(self.git_repo, self.base, candidate)
                self.assertEqual(expected, result["verdict"], result)

    def test_replay_patch_cannot_edit_test(self):
        self.add_control("register late", "VALUE = 9\n")
        control_path = self.repo / "tests/controls/test_late.py"
        original = control_path.read_bytes()
        control_path.write_bytes(original.replace(b"VALUE, 7", b"VALUE, 8"))
        self.write("evidence/controls/late.patch",
                   self.run_git("diff", "--binary", "--", "tests/controls/test_late.py").stdout)
        control_path.write_bytes(original)
        candidate = self.commit("Substitute a patch that only edits the test")
        _, result = check(self.git_repo, self.base, candidate)
        self.assertEqual("FAIL", result["verdict"])
        self.assertIn("production sources only", str(result["findings"]))

    def test_valid_supersession_requires_review(self):
        candidate = self.add_control("supersede control", "VALUE = 8\n", supersedes="refund")
        code, result = check(self.git_repo, self.base, candidate)
        self.assertEqual((3, "REVIEW"), (code, result["verdict"]), result)

    def test_commit_bytes_ignore_replace_and_export_attributes(self):
        candidate = self.candidate("add attributes", {".gitattributes": "tests export-ignore\n*.py filter=fixture\n"})
        self.run_git("config", "filter.fixture.smudge", "false")
        self.run_git("config", "filter.fixture.required", "true")
        self.write("src/refund.py", DEFECT)
        code, result = check(self.git_repo, self.base, candidate)
        self.assertEqual(0, code, result)
        self.write("src/refund.py", GOOD_SOURCE)
        self.run_git("config", "--unset", "filter.fixture.required")
        bad = self.candidate("real regression", {"src/refund.py": DEFECT})
        self.run_git("replace", self.base, bad)
        code, result = check(self.git_repo, self.base, bad)
        self.assertEqual((1, self.base), (code, result["base_commit"]), result)
        self.assertEqual("FAIL", result["stages"][2]["verdict"])

    def test_module_cli_and_unreadable_base(self):
        out = self.root / "check.json"
        child = self.cli("check", "--repo", self.repo, "--base", "protected", "--candidate", "HEAD", "--out", out,
                         module=True)
        self.assertEqual(0, child.returncode, child.stderr)
        result = json.loads(child.stdout)
        self.assertEqual(result, json.loads(out.read_bytes()))
        self.assertEqual(identity(), {key: result[key] for key in identity()})
        self.assertEqual((self.base, self.base), (result["base_commit"], result["candidate_commit"]))
        version = self.cli("--version", module=True)
        self.assertIn(result["verifier_version"].encode(), version.stdout)
        failure = self.cli("check", "--repo", self.repo, "--base", "no_such_base", "--candidate", "HEAD")
        self.assertEqual(2, failure.returncode, failure.stderr)
        self.assertEqual("FAIL", json.loads(failure.stdout)["verdict"])

    def test_independent_package_imports(self):
        for path in CLI.parent.glob("*.py"):
            for node in ast.walk(ast.parse(path.read_bytes())):
                names = [item.name for item in node.names] if isinstance(node, ast.Import) else []
                if isinstance(node, ast.ImportFrom) and node.module:
                    names.append(node.module)
                self.assertFalse(any(name.split(".")[0] == "aiews" for name in names), path)


class ControlCheckTests(Fixture):
    def single(self, sha, ident, expected):
        child = self.cli("control-check", "--repo", self.repo, "--commit", sha, "--control", ident)
        result = json.loads(child.stdout)
        self.assertEqual(({"PASS": 0, "FAIL": 1, "REVIEW": 3}[expected], expected, sha),
                         (child.returncode, result["verdict"], result["commit"]), result)
        self.assertEqual(identity()["verifier_sha256"], result["verifier_sha256"])
        return result

    def test_specific_control_passes_with_contract(self):
        result = self.single(self.base, "refund", "PASS")
        self.assertTrue(result["passes_on_commit"])
        self.assertTrue(result["replay_fails_on_defect"])
        self.assertEqual(CONTROL_PATH, result["test_path"])
        self.assertEqual(digest(CONTROL.encode()), result["test_sha256"])
        self.assertEqual([], result["contract"][0]["failures"])

    def test_non_specific_control_fails(self):
        sha = self.add_control("tautological control", "VALUE = 8\n",
                               "import unittest\nclass Extra(unittest.TestCase):\n"
                               "    def test_value(self):\n        self.assertTrue(True)\n")
        result = self.single(sha, "late", "FAIL")
        self.assertTrue(result["passes_on_commit"])
        self.assertFalse(result["replay_fails_on_defect"])

    def test_stale_patch_requires_review(self):
        sha = self.candidate("refactor all patch anchors", {
            "src/refund.py": GOOD_SOURCE.replace('tenant.lower()', 'tenant.casefold()'),
        })
        self.assertFalse(self.single(sha, "refund", "REVIEW")["replay_fails_on_defect"])

    def test_missing_control_fails(self):
        result = self.single(self.base, "missing", "FAIL")
        self.assertFalse(result["passes_on_commit"])
        self.assertFalse(result["replay_fails_on_defect"])

    def test_contract_refuses_control_even_when_replay_passes(self):
        fix = self.git_repo.resolve(f"{self.base}^")
        self.candidate("extend base contract with a failing judge", {
            PROBE_PATH: PROBE.replace("return []", 'return ["always reject this fixture"]'),
        })
        self.register("refund", fix, probe=True)
        sha = self.commit("Record the changed probe hash")
        result = self.single(sha, "refund", "FAIL")
        self.assertTrue(result["replay_fails_on_defect"])
        self.assertEqual(["always reject this fixture"], result["contract"][0]["failures"])


class IntegrationTests(Fixture):
    def integrate_cli(self, candidate, *options):
        result = self.cli("integrate", "--repo", self.repo, "--target", "protected",
                          "--candidate", candidate, *options)
        self.assertTrue(result.stdout.strip(), (result.returncode, result.stderr[-2000:]))
        return result.returncode, json.loads(result.stdout)

    def target(self):
        return self.git_repo.resolve("refs/heads/protected")

    def test_integrate_and_receipts(self):
        receipts = self.root / "receipts"
        bad = self.candidate("regression", {"src/refund.py": DEFECT})
        code, result = self.integrate_cli(bad, "--receipts", receipts)
        self.assertEqual((1, "FAIL", False, self.base),
                         (code, result["verdict"], result["integrated"], self.target()))
        bad_receipt = json.loads(Path(result["receipt"]).read_bytes())
        self.assertEqual(("FAIL", self.base, bad),
                         (bad_receipt["verdict"], bad_receipt["base_commit"], bad_receipt["candidate_commit"]))
        good = self.candidate("refactor", {"src/refund.py": GOOD_SOURCE.replace("tenant.lower()", "tenant.casefold()")})
        code, result = self.integrate_cli(good, "--base", self.base, "--receipts", receipts)
        self.assertEqual((0, "PASS", True, good), (code, result["verdict"], result["integrated"], self.target()))
        receipt = json.loads(Path(result["receipt"]).read_bytes())
        self.assertEqual(("PASS", self.base, good),
                         (receipt["verdict"], receipt["base_commit"], receipt["candidate_commit"]))
        self.assertEqual(identity(), {key: receipt[key] for key in identity()})
        self.assertTrue(receipt["time"].endswith("+00:00"))

    def test_integrate_refuses_review_unreadable_base_and_non_fast_forward(self):
        review = self.add_control("propose replacement", "VALUE = 8\n", supersedes="refund")
        code, result = self.integrate_cli(review)
        self.assertEqual((3, "REVIEW", self.base), (code, result["verdict"], self.target()))
        code, result = self.integrate_cli(review, "--base", "missing-base")
        self.assertEqual((2, "FAIL", self.base), (code, result["verdict"], self.target()))
        # A sibling of the target still passes against the explicit trusted base.
        current = self.candidate("first branch", {"note.txt": "current"})
        sibling = self.candidate("sibling branch", {"note.txt": "sibling"})
        self.git_repo.git("update-ref", "refs/heads/protected", current, self.base)
        code, result = self.integrate_cli(sibling, "--base", self.base)
        self.assertEqual((1, "FAIL", current), (code, result["verdict"], self.target()))
        self.assertIn("not a fast-forward", str(result["findings"]))

    def test_integrate_refuses_unavailable_python_and_receipt_error(self):
        good = self.candidate("new documentation", {"note.txt": "fixture"})
        with patch("aiews_verify.execute.sys.executable", str(self.root / "missing-python.exe")):
            code, result = integrate(self.git_repo, "protected", good, None, None, 60)
        self.assertEqual((1, "FAIL", self.base), (code, result["verdict"], self.target()))
        self.assertIn("could not start isolated Python", str(result["stages"]))
        path = self.root / "not-a-directory"
        path.touch()
        code, result = self.integrate_cli(good, "--receipts", path)
        self.assertEqual((2, "FAIL", self.base), (code, result["verdict"], self.target()))

    def test_integrate_refuses_when_target_changes_during_verify(self):
        accepted = self.candidate("first candidate", {"note.txt": "verified"})
        concurrent = self.candidate("concurrent candidate", {"note.txt": "concurrent"})

        def concurrent_update(*args):
            result = check(*args)
            self.assertEqual(0, result[0], result)
            self.git_repo.git("update-ref", "refs/heads/protected", concurrent, self.base)
            return result

        with patch("aiews_verify.integrate.check", side_effect=concurrent_update):
            code, result = integrate(self.git_repo, "protected", accepted, None, None, 60)
        self.assertEqual((2, "FAIL", concurrent), (code, result["verdict"], self.target()))
        self.assertFalse(result["integrated"])

    def test_integrate_uses_verified_candidate_when_candidate_ref_moves(self):
        accepted = self.candidate("first candidate", {"note.txt": "verified"})
        concurrent = self.candidate("concurrent candidate", {"note.txt": "concurrent"})
        self.git_repo.git("update-ref", "refs/heads/proposed", accepted)

        def concurrent_update(*args):
            result = check(*args)
            self.assertEqual(0, result[0], result)
            self.git_repo.git("update-ref", "refs/heads/proposed", concurrent, accepted)
            return result

        with patch("aiews_verify.integrate.check", side_effect=concurrent_update):
            code, result = integrate(self.git_repo, "protected", "proposed", None, None, 60)
        self.assertEqual((0, accepted, accepted), (code, result["candidate_commit"], self.target()), result)

    def clone_lab(self, python=None):
        bare = self.root / "synthetic lab.git"
        clone = self.root / "working copy"
        self.run_git("clone", "-q", "--bare", str(self.repo), str(bare))
        install = ["install-hook", "--bare", bare, "--protect", "protected"]
        if python:
            install += ["--python", python]
        child = self.cli(*install)
        self.assertEqual(0, child.returncode, child.stderr)
        self.assertEqual(bare / "hooks/pre-receive", Path(json.loads(child.stdout)["hook"]))
        self.run_git("clone", "-q", str(bare), str(clone))
        self.run_git("config", "user.name", "Synthetic Push", repo=clone)
        self.run_git("config", "user.email", "push@example.invalid", repo=clone)
        self.run_git("config", "core.autocrlf", "false", repo=clone)
        return Repository(bare), clone

    def push(self, clone, refspec):
        return self.run_git("push", "origin", refspec, repo=clone, check_status=False)

    def clone_commit(self, clone, source, name):
        (clone / "src/refund.py").write_text(source, encoding="utf-8", newline="\n")
        self.run_git("commit", "-qam", name, repo=clone)
        return Repository(clone).resolve("HEAD")

    def test_hook_rejects_regression_and_delete_accepts_fixed_push(self):
        bare, clone = self.clone_lab()
        bad = self.clone_commit(clone, DEFECT, "Introduce the refund defect")
        pushed = self.push(clone, "HEAD:refs/heads/protected")
        self.assertNotEqual(0, pushed.returncode, pushed.stderr)
        self.assertIn(b"Evidence Loop FAIL", pushed.stderr)
        self.assertIn(b"trusted control did not pass", pushed.stderr)
        self.assertEqual(self.base, bare.resolve("protected"))
        outside = self.push(clone, "HEAD:refs/heads/unprotected")
        self.assertEqual(0, outside.returncode, outside.stderr)
        self.assertNotIn(b"Evidence Loop", outside.stderr)
        self.assertEqual(bad, bare.resolve("unprotected"))
        deleted = self.push(clone, ":refs/heads/protected")
        self.assertNotEqual(0, deleted.returncode, deleted.stderr)
        self.assertIn(b"deletion of refs/heads/protected refused", deleted.stderr)
        good = self.clone_commit(clone, GOOD_SOURCE.replace("tenant.lower()", "tenant.casefold()"), "Repair refund")
        pushed = self.push(clone, "HEAD:refs/heads/protected")
        self.assertEqual(0, pushed.returncode, pushed.stderr)
        self.assertIn(b"Evidence Loop PASS", pushed.stderr)
        self.assertEqual(good, bare.resolve("protected"))

    def test_hook_bad_python_fails_closed_for_protected_only(self):
        bare, clone = self.clone_lab(self.root / "no python.exe")
        good = self.clone_commit(clone, GOOD_SOURCE + "\n# documentation\n", "Good candidate")
        pushed = self.push(clone, "HEAD:refs/heads/protected")
        self.assertNotEqual(0, pushed.returncode, pushed.stderr)
        self.assertIn(b"verifier Python unavailable", pushed.stderr)
        self.assertEqual(self.base, bare.resolve("protected"))
        outside = self.push(clone, "HEAD:refs/heads/unprotected")
        self.assertEqual(0, outside.returncode, outside.stderr)
        self.assertEqual(good, bare.resolve("unprotected"))


class CleanupTests(unittest.TestCase):
    def test_cleanup_retries_a_transient_windows_lock(self):
        # JP-AIEWS-09203: Windows may briefly lock a just-exited child's directory (WinError 32).
        real, calls = tempfile.TemporaryDirectory.cleanup, []

        def locked_twice(directory):
            calls.append(directory.name)
            if len(calls) < 3:
                raise PermissionError(32, "The process cannot access the file because it is being used")
            real(directory)

        with patch("tempfile.TemporaryDirectory.cleanup", locked_twice), patch("aiews_verify.execute.time.sleep"):
            with workspace() as path:
                Path(path, "child-output").write_bytes(b"x")
        self.assertEqual(3, len(calls))
        self.assertFalse(Path(path).exists())

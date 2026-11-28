"""Regression set of AIEWS 0.9.500: the failures met in the pilot, as deterministic tests of the existing suites.

Every case is a test that already lives in its owner suite (CI runs those suites in full); this runner only names
them and runs them against a target, so a case is never duplicated:
  python -B evals/aiews-09500/regressions/run.py                    # this checkout (the candidate)
  python -B evals/aiews-09500/regressions/run.py --target v0.9.400  # a Git ref, with this checkout's tests
For a ref, the tree is extracted with `git archive` into a new folder under scratch/ (no worktree, nothing else
written), and this checkout's test files and report fixtures are copied over it: the same tests judge the old code.
Offline: disposable repositories and isolated homes only. Exit 0 when every case passes on the target.
"""
from __future__ import annotations

import argparse
import io
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SETUP = "deployment/setup/test_aiews_setup.py"
GUARD = "deployment/continuity/test_aiews_guard.py"
REPORT = "deployment/continuity/test_aiews_report.py"
OVERLAY = [SETUP, GUARD, REPORT, "evals/aiews-09500/report-check-fixtures"]
CASES = [  # (failure met, suite, test id)
    ("Codex approval with stale plugin content reads as trusted", SETUP,
     "LegacyMigrationTest.test_codex_trust_checks_bundle_approval_and_legacy_baseline"),
    ("Codex trust needs every recorded hash to match", SETUP,
     "LegacyMigrationTest.test_codex_trust_is_manual_until_the_recorded_hashes_match"),
    ("Codex trust read through a home alias or another drive-letter case", SETUP,
     "LegacyMigrationTest.test_codex_legacy_trust_checks_canonical_and_lexical_home"),
    ("Branch only on the remote: report check exits 2", REPORT, "Report.test_remote_only_branch_passes"),
    ("Remote branch moved after the fetch: stale push", REPORT,
     "Report.test_remote_only_branch_moved_after_fetch_fails_pushed"),
    ("Local commit not pushed: the remote branch is behind (stale push)", REPORT, "Report.test_stale_push_fails"),
    ("Decoy remote ref passes --pushed", REPORT, "Report.test_pushed_compares_only_the_exact_remote_ref"),
    ("Non-ASCII branch name fails on Windows", REPORT, "Report.test_non_ascii_branch_names_are_pushed"),
    ("Canary answered in each runtime's deny shape and logged", GUARD,
     "CommandGuard.test_canary_has_the_runtime_deny_shape_and_its_own_log_kind"),
    ("Canary in Codex shell argv", GUARD,
     "CommandGuard.test_canary_in_codex_shell_argv_with_and_without_trailing_arguments"),
    ("Canary as data is not a canary", GUARD, "CommandGuard.test_canary_as_data_runs"),
    ("Free-text hex token gives a false FAIL", REPORT, "Report.test_unknown_hex_in_free_text_never_fails_by_itself"),
    ("Unknown id called a commit: REVIEW with explanation", REPORT,
     "Report.test_unknown_id_called_a_commit_needs_review"),
    ("Explicit false claims keep FAIL", REPORT, "Report.test_explicit_false_claims_keep_fail_beside_clean_prose"),
    ("Pilot reports: no false FAIL", REPORT, "Report.test_pilot_reports_give_no_false_fail"),
]


def tree_for(target: str | None) -> tuple[Path, str]:
    if not target:
        sha = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "HEAD"], capture_output=True, text=True).stdout
        return ROOT, f"this checkout (HEAD {sha.strip()[:7]}, working tree)"
    sha = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "--verify", f"{target}^{{commit}}"],
                         capture_output=True, text=True, check=True).stdout.strip()
    (ROOT / "scratch").mkdir(exist_ok=True)
    tree = Path(tempfile.mkdtemp(prefix="tmp-regress-", dir=ROOT / "scratch")) / "tree"
    archive = subprocess.run(["git", "-C", str(ROOT), "archive", "--format=tar", sha], capture_output=True,
                             check=True).stdout
    with tarfile.open(fileobj=io.BytesIO(archive)) as tar:
        tar.extractall(tree, filter="data")
    for rel in OVERLAY:
        source, dest = ROOT / rel, tree / rel
        if source.is_dir():
            shutil.copytree(source, dest, dirs_exist_ok=True)
        else:
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, dest)
    return tree, f"{target} ({sha[:7]}) with this checkout's tests, in {tree}"


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--target", help="a Git ref to judge (default: this checkout)")
    args = parser.parse_args(argv)
    tree, label = tree_for(args.target)
    print(f"Target: {label}\n\n| # | Failure met | Test | Result |\n|---|---|---|---|")
    counts, start = {}, time.monotonic()
    for number, (failure, suite, test) in enumerate(CASES, 1):
        done = subprocess.run([sys.executable, "-B", str(tree / suite), test], cwd=tree, capture_output=True,
                              text=True, encoding="utf-8", errors="replace", timeout=600)
        result = outcome(done.returncode, done.stderr)
        counts[result.split()[0]] = counts.get(result.split()[0], 0) + 1
        print(f"| {number} | {failure} | `{Path(suite).name}` `{test}` | {result} |")
    summary = ", ".join(f"{counts.get(k, 0)} {k}" for k in ("PASS", "FAIL", "ERROR", "SKIP"))
    print(f"\n{summary} of {len(CASES)} cases in {time.monotonic() - start:.0f} s")
    return 0 if counts.get("PASS", 0) == len(CASES) else 1


def outcome(code: int, stderr: str) -> str:
    """PASS only for a test that ran and passed; SKIP when unittest skipped it (a platform limit, never a pass);
    ERROR when it stopped on an exception, e.g. an API the target lacks (the behavior was not reached); FAIL when an
    assertion about the behavior failed (with errors too, the first failing assertion decides). A run that never
    reached unittest's summary, or ran no test (a missing module, a renamed test), is ERROR: nothing was judged."""
    lines = stderr.strip().splitlines() or ["?"]
    last = lines[-1]
    ran = next((int(m.group(1)) for line in lines if (m := re.match(r"Ran (\d+) tests? in ", line))), 0)
    cause = next((line for line in reversed(lines) if re.match(r"[\w.]+(Error|Exception)\b", line)), last)
    if not ran or not re.match(r"(OK|FAILED)\b", last):
        return f"ERROR (no test ran: {cause[:60]})"
    if code == 0:
        return "SKIP" if "skipped=" in last else "PASS"
    if "failures=" in last:
        return "FAIL"
    return f"ERROR ({cause[:70]})"


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))

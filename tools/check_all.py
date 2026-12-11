"""Run the ordered aiews-checks suite from the repository root with the current Python interpreter.

Use --list to see the sequence, --only to select checks by substring, and --fail-fast to stop on the first failure.
Remove or archive dist/ before a second local run. The Antigravity builder raises FileExistsError if its archive
already exists. CI starts with a clean checkout.
"""

import argparse
import hashlib
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


@dataclass(frozen=True)
class Check:
    label: str
    args: tuple[str, ...] = ()
    cwd: str = "."


def python_check(*args: str, cwd: str = ".") -> Check:
    label = " ".join(("python", "-B", *args))
    if cwd != ".":
        label = f"cd {cwd} && {label}"
    return Check(label, (sys.executable, "-B", *args), cwd)


HASH_ARCHIVES = Check("sha256sum dist/*/aiews.zip dist/continuity/aiews-continuity.zip")
PLAN_CHECK = python_check("tools/check_plans.py")
CHECKS = [
    python_check("evals/aiws-orchestration/validate.py"),
    python_check("evals/data-science/validate.py"),
    python_check("evals/data-dictionary/validate.py"),
    python_check("evals/data-dictionary/test_validator.py"),
    python_check("evals/presentation-design/validate.py"),
    python_check("evals/data-analysis/validate.py"),
    python_check("evals/data-engineering/validate.py"),
    python_check("evals/it-triad/validate.py"),
    python_check("evals/it-triad/test_validate.py"),
    python_check("tools/build_claude_plugin.py"),
    python_check("tools/build_codex_plugin.py"),
    python_check("tools/build_antigravity_distribution.py"),
    python_check("tools/build_continuity_plugin.py"),
    HASH_ARCHIVES,
    python_check("tools/test_plugin_skill_parity.py"),
    python_check("tools/verify_plugin_packages.py"),
    python_check("tools/test_antigravity_distribution.py"),
    python_check("tools/test_measure_overhead.py"),
    python_check("tools/test_token_meter.py"),
    python_check("tools/test_check_private_terms.py"),
    python_check("tools/test_retain_previous_plugins.py"),
    python_check("deployment/setup/test_aiews_setup.py"),
    python_check("deployment/continuity/test_aiews_guard.py"),
    python_check("deployment/continuity/test_aiews_report.py"),
    python_check("deployment/continuity/test_aiews_events.py"),
    python_check("deployment/continuity/test_no_real_home_writes.py"),
    python_check("evals/four-pillars/test_check_trace.py"),
    python_check("deployment/continuity/test_aiews_continuity.py"),
    python_check("deployment/continuity/test_aiews_memory.py"),
    python_check("-m", "unittest", "discover", "-s", "tests", cwd="deployment/evidence-loop"),
    PLAN_CHECK,
    python_check("tools/test_check_plans.py"),
    python_check("evals/aiws-09501/check_routing.py"),
    python_check("evals/aiws-09501/test_check_routing.py"),
    python_check("tools/check_links.py"),
    python_check("tools/test_check_links.py"),
]


def hash_archives() -> tuple[int, str]:
    archives = sorted(path for path in ROOT.glob("dist/*/aiews.zip") if not path.parent.name.startswith("."))
    failed = not archives
    lines = ["No archives matched dist/*/aiews.zip"] if failed else []
    for path in [*archives, ROOT / "dist/continuity/aiews-continuity.zip"]:
        relative = path.relative_to(ROOT).as_posix()
        try:
            with path.open("rb") as stream:
                digest = hashlib.file_digest(stream, "sha256").hexdigest()
            lines.append(f"{digest}  {relative}")
        except OSError as error:
            failed = True
            lines.append(f"{relative}: {error.strerror}")
    return int(failed), "\n".join(lines)


def run_check(check: Check, base: str | None) -> tuple[int, str]:
    if check == HASH_ARCHIVES:
        return hash_archives()
    args = check.args
    if check == PLAN_CHECK and base is not None:
        args += ("--base", base)
    try:
        result = subprocess.run(
            args, cwd=ROOT / check.cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True, errors="replace",
        )
    except OSError as error:
        return 1, error.strerror or "Could not start the check"
    return result.returncode, result.stdout


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--list", action="store_true", help="list checks without running them")
    parser.add_argument("--only", action="append", default=[], metavar="SUBSTRING", help="select matching checks")
    parser.add_argument("--fail-fast", action="store_true", help="stop running checks after the first failure")
    parser.add_argument("--base", metavar="REF", help="pass a base ref to the plan check")
    options = parser.parse_args()

    totals = dict.fromkeys(("PASS", "FAIL", "SKIP"), 0)
    for check in CHECKS:
        selected = not options.only or any(term in check.label for term in options.only)
        if options.list:
            if selected:
                print(check.label)
            continue
        status = "SKIP"
        details = ""
        if selected and not (options.fail_fast and totals["FAIL"]):
            code, output = run_check(check, options.base)
            status = "FAIL" if code else "PASS"
            if code or check == HASH_ARCHIVES:
                details = output
        totals[status] += 1
        print(f"{status} {check.label}", flush=True)
        for line in details.splitlines():
            print(f"  {line}", flush=True)

    if not options.list:
        print("Summary: " + ", ".join(f"{total} {status}" for status, total in totals.items()))
    return int(totals["FAIL"] > 0)


if __name__ == "__main__":
    sys.exit(main())

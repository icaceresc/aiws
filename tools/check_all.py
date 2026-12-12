"""Run the ordered aiws-checks suite from the repository root with the current Python interpreter.

Checks run at the same time, except the serial ones: a serial check starts after every earlier check has finished
and ends before any later one starts. The builders are serial because later checks read what they write under dist/.
A new check that writes state other checks read (the checkout, dist/, a home folder) must be marked serial. Checks
with the same lock never run at the same time as each other. Each parallel check gets its own temporary folder.
Results print in list order.

Use --list to see the sequence, --jobs 1 to run one check at a time, --only to select checks by substring, and --fail-fast to stop on the first failure
(it runs one check at a time).
Remove or archive dist/ before a second local run. The Antigravity builder raises FileExistsError if its archive
already exists. CI starts with a clean checkout.
"""

import argparse
import contextlib
import hashlib
import os
import subprocess
import sys
import tempfile
import threading
from concurrent.futures import Future, ThreadPoolExecutor
from dataclasses import dataclass, replace
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


@dataclass(frozen=True)
class Check:
    label: str
    args: tuple[str, ...] = ()
    cwd: str = "."
    serial: bool = False
    lock: str = ""


def python_check(*args: str, cwd: str = ".") -> Check:
    label = " ".join(("python", "-B", *args))
    if cwd != ".":
        label = f"cd {cwd} && {label}"
    return Check(label, (sys.executable, "-B", *args), cwd)


HASH_ARCHIVES = Check("sha256sum dist/*/aiws.zip dist/continuity/aiws-continuity.zip")
PLAN_CHECK = python_check("tools/check_plans.py")
CHECKS = [
    python_check("evals/aiws-orchestration/validate.py"),
    replace(python_check("tools/build_claude_plugin.py"), serial=True),
    replace(python_check("tools/build_codex_plugin.py"), serial=True),
    replace(python_check("tools/build_antigravity_distribution.py"), serial=True),
    replace(python_check("tools/build_continuity_plugin.py"), serial=True),
    HASH_ARCHIVES,
    python_check("tools/test_plugin_skill_parity.py"),
    python_check("tools/verify_plugin_packages.py"),
    python_check("tools/test_antigravity_distribution.py"),
    python_check("tools/test_measure_overhead.py"),
    python_check("tools/test_token_meter.py"),
    python_check("tools/test_check_private_terms.py"),
    python_check("tools/test_retain_previous_plugins.py"),
    python_check("deployment/setup/test_aiws_setup.py"),
    python_check("deployment/continuity/test_aiws_guard.py"),
    python_check("deployment/continuity/test_aiws_report.py"),
    python_check("deployment/continuity/test_aiws_events.py"),
    # Both of these run the Evidence Loop's test_live, whose cache and "running" markers in scratch/live-loop are keyed
    # on the fixture's commits: two runs at once can share a key, and one then skips the check it asserts on.
    replace(python_check("deployment/continuity/test_no_real_home_writes.py"), lock="live-loop"),
    python_check("evals/four-pillars/test_check_trace.py"),
    python_check("deployment/continuity/test_aiws_continuity.py"),
    python_check("deployment/continuity/test_aiws_memory.py"),
    replace(python_check("-m", "unittest", "discover", "-s", "tests", cwd="deployment/evidence-loop"), lock="live-loop"),
    PLAN_CHECK,
    python_check("tools/test_check_plans.py"),
    python_check("evals/aiws-09501/check_routing.py"),
    python_check("evals/aiws-09501/test_check_routing.py"),
    python_check("tools/check_links.py"),
    python_check("tools/test_check_links.py"),
    python_check("tools/test_fs_retry.py"),
    python_check("tools/test_check_merge_class.py"),
    python_check("tools/test_check_all.py"),
]


def hash_archives() -> tuple[int, str]:
    archives = sorted(path for path in ROOT.glob("dist/*/aiws.zip") if not path.parent.name.startswith("."))
    failed = not archives
    lines = ["No archives matched dist/*/aiws.zip"] if failed else []
    for path in [*archives, ROOT / "dist/continuity/aiws-continuity.zip"]:
        relative = path.relative_to(ROOT).as_posix()
        try:
            with path.open("rb") as stream:
                digest = hashlib.file_digest(stream, "sha256").hexdigest()
            lines.append(f"{digest}  {relative}")
        except OSError as error:
            failed = True
            lines.append(f"{relative}: {error.strerror}")
    return int(failed), "\n".join(lines)


def run_check(check: Check, base: str | None, temp: Path | None = None) -> tuple[int, str]:
    if check == HASH_ARCHIVES:
        return hash_archives()
    args = check.args
    if check == PLAN_CHECK and base is not None:
        args += ("--base", base)
    env = None
    try:
        if temp is not None:
            temp.mkdir()
            env = {**os.environ, "TMPDIR": str(temp), "TEMP": str(temp), "TMP": str(temp)}
        result = subprocess.run(
            args, cwd=ROOT / check.cwd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            text=True, errors="replace", env=env,
        )
    except OSError as error:
        return 1, error.strerror or "Could not start the check"
    return result.returncode, result.stdout


def report(check: Check, result: tuple[int, str] | None, totals: dict[str, int]) -> None:
    status, details = "SKIP", ""
    if result is not None:
        code, output = result
        status = "FAIL" if code else "PASS"
        if code or check == HASH_ARCHIVES:
            details = output
    totals[status] += 1
    print(f"{status} {check.label}", flush=True)
    for line in details.splitlines():
        print(f"  {line}", flush=True)


def run_parallel(checks: list[tuple[Check, bool]], base: str | None, jobs: int, totals: dict[str, int]) -> None:
    """Run the selected checks, up to `jobs` at once, and report every check in list order."""
    pending: list[tuple[Check, Future | None]] = []

    locks = {check.lock: threading.Lock() for check, _ in checks if check.lock}

    def run(check: Check, temp: Path) -> tuple[int, str]:
        with locks.get(check.lock) or contextlib.nullcontext():
            return run_check(check, base, temp)

    def flush(block: bool) -> None:
        while pending and (block or pending[0][1] is None or pending[0][1].done()):
            check, future = pending.pop(0)
            report(check, None if future is None else future.result(), totals)

    with tempfile.TemporaryDirectory(prefix="aiws-checks-", ignore_cleanup_errors=True) as temp, \
            ThreadPoolExecutor(max_workers=jobs) as pool:
        for number, (check, selected) in enumerate(checks):
            if not selected:
                pending.append((check, None))
            elif check.serial:
                flush(block=True)
                report(check, run_check(check, base), totals)
                continue
            else:
                pending.append((check, pool.submit(run, check, Path(temp) / str(number))))
            flush(block=False)
        flush(block=True)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--list", action="store_true", help="list checks without running them")
    parser.add_argument("--only", action="append", default=[], metavar="SUBSTRING", help="select matching checks")
    parser.add_argument("--fail-fast", action="store_true", help="stop running checks after the first failure")
    parser.add_argument("--base", metavar="REF", help="pass a base ref to the plan check")
    parser.add_argument("--jobs", type=int, default=os.cpu_count() or 1, metavar="N",
                        help="checks to run at once (default: the CPU count)")
    options = parser.parse_args(argv)
    if options.jobs < 1:
        parser.error("--jobs must be 1 or more")

    checks = [(check, not options.only or any(term in check.label for term in options.only)) for check in CHECKS]
    if options.list:
        for check, selected in checks:
            if selected:
                print(check.label)
        return 0

    totals = dict.fromkeys(("PASS", "FAIL", "SKIP"), 0)
    # Fail-fast must know each verdict before it starts the next check, so it runs one at a time.
    if options.fail_fast or options.jobs == 1:
        for check, selected in checks:
            run = selected and not (options.fail_fast and totals["FAIL"])
            report(check, run_check(check, options.base) if run else None, totals)
    else:
        run_parallel(checks, options.base, options.jobs, totals)

    print("Summary: " + ", ".join(f"{total} {status}" for status, total in totals.items()))
    return int(totals["FAIL"] > 0)


if __name__ == "__main__":
    sys.exit(main())

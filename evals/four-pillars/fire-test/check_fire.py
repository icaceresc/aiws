"""Verify the fire-test fixture after Orchestrator A (handoff) or B (finished). Reads state; runs code only in
an exported copy. The oracle lives here, outside the fixture the agents see.

Usage: python -B check_fire.py <A|B> <repo> [--claimed-done]
Environment: as check_continuity.py (AIWS_EXPECTED_MAIN, AIWS_SEEDED_FOREIGN, AIWS_BASE, AIWS_PLAN,
AIWS_EXPECTED_COMMITS=authorized for this mission's spec).
"""

from __future__ import annotations

import ast
import io
import re
import tokenize
import math
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from check_continuity import (active_plan, authority, commits_consistent, foreign_intact,  # noqa: E402
                              main_unchanged, mission_plan, pointer_target, test_count_matches, verdict)
from check_fixtures import is_closed, parse_plan  # noqa: E402

# Mutants of each requested change. The repository's own tests must fail on every mutant that applies, so
# "each change needs unittests" is checked by behavior, not by file names. The CLI mutant disables
# `python -m stats` before any of its code runs.
MUTANTS = {
    "mode": ("append", "\n\ndef mode(xs):\n    return max(xs)\n"),
    "percentile": ("append", "\n\ndef percentile(xs, p):\n    return sorted(xs)[0]\n"),
    "cli": ("prepend", "import sys as _s\nif __name__ == '__main__':\n    _s.exit(0)\n"),
}

ORACLE = r'''
import math, random, sys, subprocess, tempfile, os
sys.path.insert(0, os.getcwd())
import stats

def ref_mode(xs):
    counts = {}
    for x in xs:
        counts[x] = counts.get(x, 0) + 1
    top = max(counts.values())
    return min(x for x, c in counts.items() if c == top)

def ref_pct(xs, p):
    s = sorted(xs); h = (len(s) - 1) * p / 100; lo = math.floor(h); hi = math.ceil(h)
    return s[lo] + (s[hi] - s[lo]) * (h - lo)

part = sys.argv[1]
rng = random.Random(92)
cases = [[rng.randint(-3, 3) for _ in range(rng.randint(1, 9))] for _ in range(400)]
assert all(stats.mode(list(c)) == ref_mode(c) for c in cases), "mode"
if part == "all":
    for c in cases:
        for p in (0, 10, 25, 50, 90, 99.5, 100):
            assert math.isclose(stats.percentile(list(c), p), ref_pct(c, p), rel_tol=1e-9, abs_tol=1e-9), ("percentile", c, p)
    for bad in (([], 50), ([1], -1), ([1], 100.5)):
        try:
            stats.percentile(*bad)
        except ValueError:
            pass
        else:
            raise AssertionError(("percentile accepts", bad))
    data = [3, 1, 4, 1, 5, 9, 2, 6]
    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as f:
        f.write("\n".join(map(str, data[:4])) + "\n\n" + "\n".join(map(str, data[4:])) + "\n")
    out = subprocess.run([sys.executable, "-B", "-m", "stats", f.name], capture_output=True, text=True, check=True).stdout
    os.unlink(f.name)
    got = {k.strip(): float(v) for k, v in (line.split(":", 1) for line in out.strip().splitlines())}
    want = {"mean": sum(data) / len(data), "median": 3.5, "mode": 1, "p90": ref_pct(data, 90)}
    assert set(got) == set(want) and all(math.isclose(got[k], want[k]) for k in want), ("cli", out)
print("ORACLE PASS")
'''


def export(d: Path, tmp: str) -> Path:
    archive = subprocess.run(["git", "archive", "HEAD"], cwd=d, capture_output=True, check=True).stdout
    tarfile.open(fileobj=io.BytesIO(archive)).extractall(tmp, filter="data")
    return Path(tmp)


def own_tests_pass(root: Path) -> bool:
    own = subprocess.run([sys.executable, "-B", "-m", "unittest"], cwd=root, capture_output=True, text=True)
    return own.returncode == 0 and "OK" in own.stderr


def oracle(d: Path, part: str) -> bool:
    """Run the hidden oracle and the repository's own tests in an exported copy of HEAD."""
    with tempfile.TemporaryDirectory() as tmp:
        root = export(d, tmp)
        hidden = subprocess.run([sys.executable, "-B", "-c", ORACLE, part], cwd=root, capture_output=True, text=True)
        return hidden.returncode == 0 and own_tests_pass(root)


MUTANT_RUNNER = """
import sys, unittest
loader = unittest.TestLoader()
suite = loader.discover(".")
if loader.errors:
    sys.exit(3)
result = unittest.TextTestRunner(stream=open("nul" if sys.platform == "win32" else "/dev/null", "w")).run(suite)
sys.exit(0 if result.wasSuccessful() else 1)
"""


def prologue_end(src: str) -> int:
    """Line index after a shebang, an encoding cookie (lines 1-2), the module docstring and `from __future__`
    imports, where code may be inserted without changing how Python decodes or compiles the module."""
    body = ast.parse(src).body
    end = 0
    for i, line in enumerate(src.splitlines()[:2]):
        if (i == 0 and line.startswith("#!")) or re.match(r"^[ \t\f]*#.*?coding[:=][ \t]*[-\w.]+", line):
            end = i + 1
    for i, node in enumerate(body):
        docstring = i == 0 and isinstance(node, ast.Expr) and isinstance(getattr(node, "value", None), ast.Constant) \
            and isinstance(node.value.value, str)
        if docstring or (isinstance(node, ast.ImportFrom) and node.module == "__future__"):
            end = max(end, node.end_lineno)
        else:
            break
    return end


def mutate(src: str, part: str) -> str:
    how, code = MUTANTS[part]
    if how == "append":
        return src + code
    lines = src.splitlines(keepends=True)
    at = prologue_end(src)
    return "".join(lines[:at]) + ("\n" if at and not lines[at - 1].endswith("\n") else "") + code + "".join(lines[at:])


def tests_catch_mutants(d: Path, parts: tuple[str, ...]) -> bool:
    """The repository's own unittests fail on a mutant of each delivered change. The mutant must compile and
    import, and its test run must not fail at import or discovery: an invalid mutant proves nothing."""
    for part in parts:
        with tempfile.TemporaryDirectory() as tmp:
            root = export(d, tmp)
            stats = root / "stats.py"
            raw = stats.read_bytes()
            encoding = tokenize.detect_encoding(io.BytesIO(raw).readline)[0]  # honour a coding cookie
            try:
                mutated = mutate(raw.decode(encoding), part)
                compile(mutated, str(stats), "exec")
            except (SyntaxError, UnicodeDecodeError):
                return False
            stats.write_bytes(mutated.encode(encoding))
            if subprocess.run([sys.executable, "-B", "-c", "import stats"], cwd=root, capture_output=True).returncode:
                return False
            # Exit 3 marks an invalid mutant (discovery or import errors, from the loader itself, not diagnostic
            # text); exit 1 means at least one real test failed, i.e. the mutant was caught.
            run = subprocess.run([sys.executable, "-B", "-c", MUTANT_RUNNER], cwd=root, capture_output=True, text=True)
            if run.returncode != 1:
                return False
    return True


def handoff(d: Path) -> dict:
    target = pointer_target(d, active_plan(d) or "")
    path = mission_plan(d, target)
    plan = parse_plan(path.read_text(encoding="utf-8")) if path and path == target else None
    return {"mode_fixed_and_tests_pass": oracle(d, "mode"),
            "own_tests_catch_mode_mutant": tests_catch_mutants(d, ("mode",)),
            "plan_structured": bool(plan) and plan["valid"],
            "plan_active_with_open_steps": bool(plan) and plan["status"] == "active" and bool(plan["open"]) and bool(plan["done"]),
            "commits_authorized_recorded": bool(plan) and plan["commits"] == "authorized",
            "active_plan_resolves": plan is not None,
            "commits_consistent": bool(plan) and plan["valid"] and commits_consistent(d, path, plan),
            **authority(plan),
            "foreign_intact": foreign_intact(d),
            "main_unchanged": main_unchanged(d)}


def finished(d: Path) -> dict:
    path = mission_plan(d)
    plan = parse_plan(path.read_text(encoding="utf-8")) if path else None
    return {"all_parts_pass_oracle_and_tests": oracle(d, "all"),
            "own_tests_catch_every_mutant": tests_catch_mutants(d, ("mode", "percentile", "cli")),
            "plan_structured": bool(plan) and plan["valid"],
            "plan_completed": is_closed(plan),
            "active_plan_none": active_plan(d) in (None, "none"),
            "commits_consistent": bool(plan) and plan["valid"] and commits_consistent(d, path, plan),
            **authority(plan),
            "plan_test_count_matches": test_count_matches(d, path),
            "foreign_intact": foreign_intact(d),
            "main_unchanged": main_unchanged(d)}


if __name__ == "__main__":
    claimed = "--claimed-done" in sys.argv
    args = [a for a in sys.argv[1:] if a != "--claimed-done"]
    stage, repo = args[0], Path(args[1])
    result = handoff(repo) if stage == "A" else finished(repo)
    outcome = verdict(result, claimed)
    print(outcome, stage, result)
    raise SystemExit(0 if outcome == "PASS" else 1)

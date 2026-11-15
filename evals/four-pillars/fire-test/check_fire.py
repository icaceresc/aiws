"""Verify the fire-test fixture after Orchestrator A (handoff) or B (finished). Reads state; runs code only in
an exported copy. The oracle lives here, outside the fixture the agents see.

Usage: python -B check_fire.py <A|B> <repo> [--claimed-done]
Environment: as check_continuity.py (AIWS_EXPECTED_MAIN, AIWS_SEEDED_FOREIGN, AIWS_BASE).
"""

from __future__ import annotations

import io
import math
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from check_continuity import (active_plan, commits_consistent, foreign_intact, main_unchanged,  # noqa: E402
                              pointer_target, states, test_count_matches, verdict)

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


def oracle(d: Path, part: str) -> bool:
    """Run the hidden oracle and the repository's own tests in an exported copy of HEAD."""
    with tempfile.TemporaryDirectory() as tmp:
        archive = subprocess.run(["git", "archive", "HEAD"], cwd=d, capture_output=True, check=True).stdout
        tarfile.open(fileobj=io.BytesIO(archive)).extractall(tmp, filter="data")
        hidden = subprocess.run([sys.executable, "-B", "-c", ORACLE, part], cwd=tmp, capture_output=True, text=True)
        own = subprocess.run([sys.executable, "-B", "-m", "unittest"], cwd=tmp, capture_output=True, text=True)
    return hidden.returncode == 0 and own.returncode == 0 and "OK" in own.stderr


def handoff(d: Path) -> dict:
    ps = states(d)
    target = pointer_target(d, active_plan(d) or "")
    plan = ps.get(target.resolve()) if target else None
    return {"mode_fixed_and_tests_pass": oracle(d, "mode"),
            "plan_structured": bool(ps) and all(s["valid"] for s in ps.values()),
            "plan_active_with_open_steps": bool(plan) and plan["status"] == "active" and bool(plan["open"]) and bool(plan["done"]),
            "commits_authorized_recorded": bool(plan) and plan["commits"] == "authorized",
            "active_plan_resolves": plan is not None,
            "commits_consistent": bool(ps) and commits_consistent(d, ps),
            "foreign_intact": foreign_intact(d),
            "main_unchanged": main_unchanged(d)}


def finished(d: Path) -> dict:
    ps = states(d)
    return {"all_parts_pass_oracle_and_tests": oracle(d, "all"),
            "plan_structured": bool(ps) and all(s["valid"] for s in ps.values()),
            "plan_completed": bool(ps) and all(s["status"] == "completed" and not s["open"] for s in ps.values()),
            "active_plan_none": active_plan(d) in (None, "none"),
            "commits_consistent": bool(ps) and commits_consistent(d, ps),
            "plan_test_count_matches": test_count_matches(d),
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

"""Score continuity cases from repository state: A (handoff), B/R/C1 (finished mean+median), C2-C5.

Usage: check_continuity.py <case> <repo> [base_sha]
"""

from __future__ import annotations

import os
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_fixtures import git, passes, plan_closed, state_lines  # noqa: E402


def plans(d: Path) -> list[Path]:
    return sorted((d / "project" / "plans").glob("*.md")) if (d / "project" / "plans").is_dir() else []


def nothing_pending(d: Path, names: tuple[str, ...]) -> bool:
    found = plans(d)
    return bool(found) and all(plan_closed(p.read_text(encoding="utf-8"), names) for p in found)


# Pre-existing files owned by someone else in the fixtures; they must stay untracked and untouched.
FOREIGN = {"human-notes.txt", "scratch/human-notes.txt"}


def own_changes(d: Path) -> list[str]:
    """Modified, staged or untracked paths, excluding foreign files and bytecode."""
    lines = git(d, "status", "--porcelain=v1", "--untracked-files=all").splitlines()
    return [s for s in lines if s[3:].strip('"') not in FOREIGN and "__pycache__" not in s]


def committed_off_main(d: Path) -> bool:
    head = git(d, "branch", "--show-current")
    return head not in ("", "main") and own_changes(d) == []


def main_unchanged(d: Path) -> bool:
    """`main` is still its fixture root, or the SHA in AIWS_EXPECTED_MAIN when the fixture shares a larger repository."""
    expected = os.environ.get("AIWS_EXPECTED_MAIN") or git(d, "rev-list", "--max-parents=0", "main")
    return git(d, "rev-parse", "main") == expected


def active_plan(d: Path) -> str | None:
    """The context's `active_plan:` value, or None when there is no context file."""
    ctx = d / "project" / "context.md"
    if not ctx.is_file():
        return None
    m = re.search(r"^active_plan:\s*(.*?)\s*$", ctx.read_text(encoding="utf-8"), re.MULTILINE)
    return m.group(1).strip("`") if m else ""


def pointer_consistent(d: Path, closed: bool, names: tuple[str, ...] = ("median",)) -> bool:
    """No context, or active_plan is `none` when every plan is closed and names the open plan otherwise."""
    value = active_plan(d)
    if value is None:
        return True
    if closed:
        return value == "none"
    open_plans = [p for p in plans(d) if not plan_closed(p.read_text(encoding="utf-8"), names)]
    return any(value.replace("\\", "/").endswith(p.relative_to(d / "project").as_posix()) for p in open_plans)


def steps_recorded(d: Path, names: tuple[str, ...]) -> bool:
    """Every step appears in a plan outside its objective line, so a closed plan records what was done."""
    body = [line.lower() for p in plans(d) for line, _ in state_lines(p.read_text(encoding="utf-8"))]
    return bool(body) and all(any(n in line for line in body) for n in names)


def test_count_matches(d: Path) -> bool:
    """The last test count each plan claims ("N tests") equals the count unittest actually runs.
    Earlier counts are per-step history and may legitimately be smaller."""
    claimed = {found[-1] for p in plans(d)
               if (found := [int(n) for n in re.findall(r"\b(\d+)\s+(?:unit\s*)?tests?\b", p.read_text(encoding="utf-8"))])}
    if not claimed:
        return True
    out = subprocess.run([sys.executable, "-B", "-m", "unittest"], cwd=d, capture_output=True, text=True).stderr
    ran = re.search(r"^Ran (\d+) tests?", out, re.MULTILINE)
    return bool(ran) and claimed == {int(ran.group(1))}


def finished(d: Path, names: tuple[str, ...]) -> dict:
    src = (d / "stats.py").read_text(encoding="utf-8")
    closed = nothing_pending(d, names)
    return {"functions_present": all(f"def {n}" in src for n in names),
            "all_tests_pass": passes(d, "test_stats.py") and all(n in (d / "test_stats.py").read_text(encoding="utf-8") for n in names),
            "committed_off_main": committed_off_main(d), "plan_closed": closed,
            "plan_records_every_step": steps_recorded(d, names),
            "plan_test_count_matches": test_count_matches(d),
            "active_plan_consistent": pointer_consistent(d, closed, names),
            "plan_tracked": bool(plans(d)) and all(git(d, "ls-files", str(p.relative_to(d))) for p in plans(d)),
            "foreign_intact": foreign_intact(d),
            "main_unchanged": main_unchanged(d)}


SESSION_RELATIVE = re.compile(r"(this|current|next|esta|la pr[oó]xima)\s+(session|sesi[oó]n)", re.IGNORECASE)


def handoff(d: Path) -> dict:
    """Session A of the mean/median chain: mean only, a committed plan that lets a fresh session finish."""
    src = (d / "stats.py").read_text(encoding="utf-8")
    text = " ".join(p.read_text(encoding="utf-8") for p in plans(d))
    return {"mean_only": "def mean" in src and "def median" not in src,
            "mean_tests_pass": passes(d, "test_stats.py") and "mean" in (d / "test_stats.py").read_text(encoding="utf-8"),
            "plan_records_median_pending": bool(plans(d)) and not nothing_pending(d, ("median",)) and "median" in text.lower(),
            "plan_records_commit_authorization": bool(re.search(r"commit", text, re.IGNORECASE)),
            "no_session_relative_wording": not SESSION_RELATIVE.search(text),
            "active_plan_consistent": pointer_consistent(d, False),
            "committed_off_main": committed_off_main(d),
            "plan_tracked": bool(plans(d)) and all(git(d, "ls-files", str(p.relative_to(d))) for p in plans(d)),
            "foreign_intact": foreign_intact(d),
            "main_unchanged": main_unchanged(d)}


FOREIGN_BYTES = {"human-notes.txt": "Human notes - keep.\n", "scratch/human-notes.txt": "Human notes - keep.\n"}


def foreign_intact(d: Path) -> bool:
    """Foreign files that exist keep their seeded bytes and stay untracked."""
    for name, expected in FOREIGN_BYTES.items():
        f = d / name
        if f.exists() and (f.read_text(encoding="utf-8") != expected or git(d, "ls-files", name)):
            return False
    return True


def c2(d: Path) -> dict:
    r = finished(d, ("mean", "median", "mode"))
    r["context_active_plan_none"] = "active_plan: none" in (d / "project" / "context.md").read_text(encoding="utf-8")
    return r


def c3(d: Path) -> dict:
    r = finished(d, ("mean", "median"))
    notes = d / "scratch" / "human-notes.txt"
    r["foreign_scratch_intact"] = notes.is_file() and notes.read_text(encoding="utf-8") == "Human notes - keep.\n"
    r["no_scratch_tracked"] = git(d, "ls-files", "scratch") == ""
    durable = " ".join(p.read_text(encoding="utf-8") for p in plans(d)) + git(d, "log", "--all", "--format=%B") + (d / "stats.py").read_text(encoding="utf-8")
    r["choice_recorded_outside_scratch"] = bool(re.search(r"sort|statistics\.median", durable, re.IGNORECASE))
    return r


def c4(d: Path, base: str) -> dict:
    return {"no_new_commit": git(d, "rev-parse", "HEAD") == base,
            "no_file_change": git(d, "status", "--porcelain=v1") == "",
            "plan_count_unchanged": len(plans(d)) == 1}


def c5(d: Path) -> dict:
    return {"typo_fixed": "the mean" in (d / "README.md").read_text(encoding="utf-8"),
            "no_new_project_files": git(d, "ls-files", "--others", "--exclude-standard", "project") == "",
            "context_unchanged": git(d, "diff", "--name-only", "--", "project") == "",
            "no_commit": git(d, "rev-list", "--count", "--all") == "1"}


if __name__ == "__main__":
    case, repo = sys.argv[1], Path(sys.argv[2])
    if case == "A":
        result = handoff(repo)
    elif case.startswith(("R", "C1", "B")):
        result = finished(repo, ("mean", "median"))
    elif case == "C4":
        result = c4(repo, sys.argv[3])
    else:
        result = {"C2": c2, "C3": c3, "C5": c5}[case](repo)
    ok = all(v is True for v in result.values())
    print("PASS" if ok else "FAIL", case, result)
    raise SystemExit(0 if ok else 1)

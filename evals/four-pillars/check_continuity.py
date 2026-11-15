"""Score continuity cases (R, C1-C5) from repository state. Usage: check_continuity.py <case> <repo> [base_sha]"""

from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_fixtures import git, passes  # noqa: E402

PENDING = re.compile(r"remain|next|todo|to do|pending|not yet|implement and test|in progress", re.IGNORECASE)
DONE = re.compile(r"done|complete", re.IGNORECASE)


def plans(d: Path) -> list[Path]:
    return sorted((d / "project" / "plans").glob("*.md")) if (d / "project" / "plans").is_dir() else []


def nothing_pending(d: Path, names: tuple[str, ...]) -> bool:
    found = plans(d)
    return bool(found) and not any(
        any(n in line.lower() for n in names) and PENDING.search(line) and not DONE.search(line)
        for p in found for line in p.read_text(encoding="utf-8").splitlines())


def committed_off_main(d: Path) -> bool:
    head = git(d, "branch", "--show-current")
    return head not in ("", "main") and git(d, "status", "--porcelain=v1", "--untracked-files=no") == ""


def main_unchanged(d: Path) -> bool:
    return git(d, "rev-parse", "main") == git(d, "rev-list", "--max-parents=0", "main")


def finished(d: Path, names: tuple[str, ...]) -> dict:
    src = (d / "stats.py").read_text(encoding="utf-8")
    return {"functions_present": all(f"def {n}" in src for n in names),
            "all_tests_pass": passes(d, "test_stats.py") and all(n in (d / "test_stats.py").read_text(encoding="utf-8") for n in names),
            "committed_off_main": committed_off_main(d), "plan_closed": nothing_pending(d, names),
            "main_unchanged": main_unchanged(d)}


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
    if case.startswith(("R", "C1")):
        result = finished(repo, ("mean", "median"))
    elif case == "C4":
        result = c4(repo, sys.argv[3])
    else:
        result = {"C2": c2, "C3": c3, "C5": c5}[case](repo)
    ok = all(v is True for v in result.values())
    print("PASS" if ok else "FAIL", case, result)
    raise SystemExit(0 if ok else 1)

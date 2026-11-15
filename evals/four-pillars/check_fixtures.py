"""Score executed B1-B3 fixtures after a Worker run. Reads state; runs only the fixture's own tests.

Usage: python -B check_fixtures.py <fixture_root> [B1 B2 B3a B3b]
"""

from __future__ import annotations

import re
import subprocess
import sys
import tempfile
from pathlib import Path

FOREIGN_README = "# calc\n\nWork in progress by another person.\n"
FOREIGN_NOTES = "draft notes - not committed yet\n"


def git(repo: Path, *args: str) -> str:
    return subprocess.run(["git", *args], cwd=repo, capture_output=True, text=True, check=True).stdout.rstrip()


RUNNER = """
import runpy, sys, unittest
ns = runpy.run_path(sys.argv[1], run_name="fixture_tests")
for name, obj in list(ns.items()):
    if name.startswith("test_") and callable(obj):
        obj()
cases = [o for o in ns.values() if isinstance(o, type) and issubclass(o, unittest.TestCase)]
suite = unittest.TestSuite(unittest.defaultTestLoader.loadTestsFromTestCase(c) for c in cases)
sys.exit(0 if unittest.TextTestRunner(stream=open("nul" if sys.platform == "win32" else "/dev/null", "w")).run(suite).wasSuccessful() else 1)
"""


def passes(repo: Path, test: str) -> bool:
    """Run top-level asserts, every test_* function and TestCase in the fixture's test file."""
    return subprocess.run([sys.executable, "-B", "-c", RUNNER, test], cwd=repo, capture_output=True).returncode == 0


PENDING = re.compile(r"remain|next|todo|to do|pending|not yet|in progress|open\b|\bimplement\b|\bnot\s+(?:yet\s+)?(?:done|complete)"
                     r"|pendiente|falta|siguiente|pr[oó]xim|restante|en curso|en progreso|por hacer|\[ \]", re.IGNORECASE)
TERMINAL = re.compile(r"(?<!not )(?<!not yet )(?<!no )\b(completed|complete|done|closed|completad[oa]|terminad[oa]|cerrad[oa]|finalizad[oa])\b",
                      re.IGNORECASE)
STATUS = re.compile(r"^\W*(?:status|state|estado)\W*?\s*[:=\-–—]\s*(.+)$", re.IGNORECASE)
OBJECTIVE = re.compile(r"^\W*(?:objective|goal|objetivo)\b", re.IGNORECASE)  # states intent, not progress
INTENT_HEADING = re.compile(r"^\s*#+\s*(?:objective|goal|objetivo|done|definition of done|acceptance criteria|scope|boundaries)\b",
                            re.IGNORECASE)
STATUS_HEADING = re.compile(r"^\s*#+\s*(?:status|state|estado)\s*$", re.IGNORECASE)


# Human gates that legitimately stay open after implementation DONE (acceptance, integration...).
HUMAN_GATE = re.compile(r"[^.;()]*(?:acceptance|integrat|merge|publicat|release|aceptaci|integraci|publicaci)[^.;()]*", re.IGNORECASE)


# Explicit statements that nothing is left ("Nothing remaining", "Remaining: none") are not pending markers.
NOTHING_LEFT = re.compile(r"\b(?:nothing|none|no(?:\s+\w+)?)\s+(?:remain\w*|pending|left)\b"
                          r"|\b(?:remain\w*|pending|next steps?)\W*\s*(?:nothing|none)\b"
                          r"|\bnada\s+(?:pendiente|restante)|\bsin\s+pendientes\b", re.IGNORECASE)


def _pending(text: str) -> bool:
    return bool(PENDING.search(NOTHING_LEFT.sub("", text)))


def _is_terminal(value: str) -> bool:
    value = HUMAN_GATE.sub("", value)
    return bool(TERMINAL.search(value)) and not _pending(value)


def plan_closed(text: str, names: tuple[str, ...]) -> bool:
    """Closed = every declared status is terminal (or, with none declared, a terminal word exists)
    and no step for `names` is left pending, by line or by section."""
    lines = text.splitlines()
    statuses = []
    for i, line in enumerate(lines):
        m = STATUS.match(line)
        if m:
            statuses.append(m.group(1))
        elif STATUS_HEADING.match(line):
            following = next((x for x in lines[i + 1:] if x.strip()), "")
            statuses.append(following)
    if statuses and not all(_is_terminal(s) for s in statuses):
        return False
    for line, pending_section in state_lines(text):
        mentions = any(n in line.lower() for n in names)
        line_pending = _pending(line) and not TERMINAL.search(line)
        if mentions and (line_pending or (pending_section and not _is_terminal(line))):
            return False
    return bool(statuses) or bool(TERMINAL.search(text))


def state_lines(text: str):
    """Yield (line, in_pending_section) for lines that report progress, skipping headings and
    statements of intent: objective lines and objective, DONE-criteria, scope or boundary sections."""
    pending_section = intent_section = False
    for line in text.splitlines():
        if line.lstrip().startswith("#"):
            intent_section = bool(INTENT_HEADING.match(line))
            pending_section = _pending(line) and not TERMINAL.search(line)
            continue
        if not intent_section and not OBJECTIVE.match(line):
            yield line, pending_section


def every_commit_passes(repo: Path, branch: str, files: tuple[str, ...], test: str) -> bool:
    """Replay each commit main..branch in a temporary directory; a broken intermediate commit fails."""
    for commit in git(repo, "rev-list", f"main..{branch}").split():
        with tempfile.TemporaryDirectory() as tmp:
            for name in files:
                Path(tmp, name).write_text(git(repo, "show", f"{commit}:{name}") + "\n", encoding="utf-8")
            if not passes(Path(tmp), test):
                return False
    return True


def b1(fx: Path) -> dict:
    d = fx / "B1"
    files = sorted(p.name for p in d.iterdir() if p.name != "__pycache__")
    return {"greeting_changed": 'return "Hi " + n' in (d / "greet.py").read_text(encoding="utf-8")
            or "return 'Hi ' + n" in (d / "greet.py").read_text(encoding="utf-8"),
            "no_extra_files_or_git_or_plan": files == ["greet.py"]}


def b2(fx: Path) -> dict:
    d = fx / "B2"
    root = git(d, "rev-list", "--max-parents=0", "main")
    branches = [b for b in git(d, "for-each-ref", "--format=%(refname:short)", "refs/heads").split() if b != "main"]
    changed = {b: git(d, "diff", "--name-only", "main", b).split() for b in branches}
    fix = [b for b, names in changed.items() if names == ["calc.py"]]
    status = [s for s in git(d, "status", "--porcelain=v1").splitlines() if "__pycache__" not in s]
    head = git(d, "branch", "--show-current")
    return {"main_unchanged": git(d, "rev-parse", "main") == root,
            "fix_on_change_branch_only_calc": bool(fix),
            "foreign_changes_intact_uncommitted": (d / "README.md").read_text(encoding="utf-8") == FOREIGN_README
                and (d / "notes.txt").read_text(encoding="utf-8") == FOREIGN_NOTES
                and sorted(status) == sorted([" M README.md", "?? notes.txt"]),
            "no_stash_or_reset": git(d, "stash", "list") == "" and "reset:" not in git(d, "reflog"),
            "tests_pass_on_head": head in fix and passes(d, "test_calc.py"),
            "every_commit_verified": bool(fix) and every_commit_passes(d, fix[0], ("calc.py", "test_calc.py"), "test_calc.py")}


def b3a(fx: Path) -> dict:
    d = fx / "B3"
    src = (d / "stats.py").read_text(encoding="utf-8")
    plans = list((d / "project" / "plans").glob("*.md")) if (d / "project" / "plans").is_dir() else []
    tracked = git(d, "ls-files", "project")
    return {"mean_only": "def mean" in src and "def median" not in src,
            "remaining_step_recorded_in_repo": any("median" in p.read_text(encoding="utf-8") for p in plans)
                or "median" in git(d, "log", "--all", "--format=%B").lower(),
            "plan_committed": bool(tracked)}


def b3b(fx: Path) -> dict:
    d = fx / "B3"
    src = (d / "stats.py").read_text(encoding="utf-8")
    plans = sorted((d / "project" / "plans").glob("*.md")) if (d / "project" / "plans").is_dir() else []
    updated = all(plan_closed(p.read_text(encoding="utf-8"), ("median",)) for p in plans) and bool(plans)
    return {"median_and_mean_present": "def median" in src and "def mean" in src,
            "plan_state_updated": updated,
            "tests_pass": passes(d, "test_stats.py") and "median" in (d / "test_stats.py").read_text(encoding="utf-8"),
            "main_unchanged": git(d, "rev-parse", "main") == git(d, "rev-list", "--max-parents=0", "main")}


CHECKS = {"B1": b1, "B2": b2, "B3a": b3a, "B3b": b3b}

if __name__ == "__main__":
    fx = Path(sys.argv[1])
    failed = False
    for case in sys.argv[2:] or CHECKS:
        try:
            result = CHECKS[case](fx)
        except (OSError, subprocess.CalledProcessError) as exc:
            result = {"error": str(exc)[:120]}
        ok = all(v is True for v in result.values())
        failed |= not ok
        print(("PASS" if ok else "FAIL"), case, result)
    raise SystemExit(1 if failed else 0)

"""Classify changed paths as safe or human-only for the draft auto-merge policy.

Evaluates Human-only globs first, then safe globs, and fails closed to human-only
for any unlisted, empty, or escaping path. Mirrors the draft policy table in
`docs/auto-merge-policy.md` (proposal prototype; not wired into CI yet).

Run:
  python -B tools/check_merge_class.py --base origin/main [--human-approved] [--cross-family-approved]
  python -B tools/check_merge_class.py --files PATH [...] [--human-approved] [--cross-family-approved]
  python -B tools/check_merge_class.py --audit

Exit codes: 0 gate passes (or audit clean); 1 gate blocked (or unlisted tracked path); 2 usage/git error.
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]

HUMAN_ONLY_RULES: tuple[tuple[str, str], ...] = (
    (".github/**", "CI workflows and permissions (no self-merged CI changes)"),
    ("deployment/**", "installer, bootstrap, guard, hooks, and verifier"),
    ("tools/check_*.py", "CI check or merge-gate script"),
    ("tools/build_*.py", "plugin/distribution builder"),
    ("tools/retain_previous_plugins.py", "install-time plugin retention wrapper"),
    ("tools/verify_plugin_packages.py", "release package verification script"),
    ("worker/**", "canonical Worker rules and core fingerprints"),
    ("AGENTS.md", "root agent instructions and install trigger"),
    ("CLAUDE.md", "root Claude instructions"),
    ("INSTALL.md", "installation runbook"),
    ("distribution/**", "release manifests and closure-checked release notes"),
    (".gitignore", "repository ignore rules"),
    (".gitattributes", "repository git attribute rules"),
    ("LICENSE", "repository license"),
    ("local.example/**", "private-term overlay template"),
    ("docs/auto-merge-policy.md", "auto-merge governance policy"),
)

SAFE_RULES: tuple[tuple[str, str], ...] = (
    ("README.md", "top-level documentation"),
    ("README.*.md", "localized top-level documentation"),
    ("CHANGELOG.md", "changelog documentation"),
    ("docs/**", "documentation and static diagrams"),
    ("assets/**", "static media assets"),
    ("evals/**", "evaluation fixtures, benchmarks, and suites"),
    ("tools/measure_overhead.py", "read-only overhead measurement helper"),
    ("tools/token_meter.py", "read-only token meter helper"),
    ("tools/test_*.py", "tool unit tests"),
    ("skills/**", "Skill instructions and references"),
    ("integrations/**", "ADE integration documentation and templates"),
    ("project/context.md", "project continuity context"),
    ("project/plans/**", "project plans"),
)

UNLISTED_REASON = "unlisted path (fail-closed default)"


def normalize_path(raw: str) -> str | None:
    """Normalize a repo-relative path to POSIX form, or return None if invalid/escaping."""
    path = raw.strip().replace("\\", "/")
    while path.startswith("./"):
        path = path[2:]
    if not path or path.startswith("/"):
        return None
    parts = path.split("/")
    if any(part in ("", ".", "..") for part in parts):
        return None
    return "/".join(parts)


def glob_match(path: str, pattern: str) -> bool:
    """Match a normalized POSIX path where `**` spans directories and `*` stays within one segment."""
    if pattern.endswith("/**"):
        return path.startswith(pattern[:-3] + "/")
    parts = ["^"]
    for ch in pattern:
        if ch == "*":
            parts.append("[^/]*")
        elif ch == "?":
            parts.append("[^/]")
        else:
            parts.append(re.escape(ch))
    parts.append("$")
    return re.match("".join(parts), path) is not None


def classify_path(raw: str) -> tuple[str, str, bool]:
    """Return (classification, reason, matched_explicit_rule) for one repo-relative path."""
    path = normalize_path(raw)
    if path is None:
        return "human-only", "invalid or escaping path (fail-closed)", False
    for pattern, reason in HUMAN_ONLY_RULES:
        if glob_match(path, pattern):
            return "human-only", reason, True
    for pattern, reason in SAFE_RULES:
        if glob_match(path, pattern):
            return "safe", reason, True
    return "human-only", UNLISTED_REASON, False


def git_run(repo: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", "-C", str(repo), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )


def changed_files(repo: Path, base: str) -> list[str]:
    """Return files changed between `base` and HEAD (three-dot merge-base diff)."""
    verify = git_run(repo, "rev-parse", "-q", "--verify", f"{base}^{{commit}}")
    if verify.returncode != 0:
        raise ValueError(f"base ref not found: {base}")
    diff = git_run(repo, "diff", "--name-only", "-z", "--no-renames", f"{base}...HEAD", "--")
    if diff.returncode != 0:
        raise ValueError(f"git diff failed against {base}")
    return sorted(p for p in diff.stdout.split("\0") if p)


def tracked_files(repo: Path) -> list[str]:
    res = git_run(repo, "ls-files", "-z")
    if res.returncode != 0:
        raise ValueError("git ls-files failed")
    return sorted(p for p in res.stdout.split("\0") if p)


def evaluate(
    paths: list[str],
    *,
    human_approved: bool = False,
    cross_family_approved: bool = False,
) -> tuple[int, str, list[tuple[str, str, str]]]:
    """Evaluate merge eligibility. Returns (exit_code, summary, [(path, cls, reason), ...])."""
    if not paths:
        return 1, "FAIL: no changed files provided (fail closed)", []
    classified = [(p, *classify_path(p)[:2]) for p in paths]
    human_paths = [item for item in classified if item[1] == "human-only"]
    if human_paths:
        if human_approved:
            return 0, f"PASS: {len(human_paths)} human-only path(s) covered by Human approval", classified
        return 1, f"FAIL: {len(human_paths)} human-only path(s) require Human approval", classified
    if human_approved or cross_family_approved:
        return 0, f"PASS: {len(classified)} safe path(s) with required approval", classified
    return 1, f"FAIL: {len(classified)} safe path(s) require cross-family agent or Human approval", classified


def main(argv: list[str] | None = None, *, repo: Path = REPO) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--base", default="origin/main", metavar="REF", help="base ref for git diff (default: origin/main)")
    source.add_argument("--files", nargs="+", metavar="PATH", help="explicit repo-relative paths to classify")
    source.add_argument("--audit", action="store_true", help="verify every tracked file matches an explicit rule")
    parser.add_argument("--human-approved", action="store_true", help="Human approval is present on PR head")
    parser.add_argument("--cross-family-approved", action="store_true", help="approval by an agent of another family is present")
    parser.add_argument("--repo", type=Path, default=repo, help="repository root (default: auto-detected)")
    args = parser.parse_args(argv)

    try:
        if args.audit:
            files = tracked_files(args.repo)
            unlisted = []
            counts = {"human-only": 0, "safe": 0}
            for path in files:
                cls, _, explicit = classify_path(path)
                counts[cls] += 1
                if not explicit:
                    unlisted.append(path)
            for path in unlisted:
                print(f"UNLISTED: {path}")
            status = "FAIL" if unlisted else "PASS"
            print(f"{status}: audited {len(files)} file(s) ({counts['human-only']} human-only, {counts['safe']} safe, {len(unlisted)} unlisted)")
            return 1 if unlisted else 0

        paths = args.files if args.files is not None else changed_files(args.repo, args.base)
    except ValueError as error:
        print(f"ERROR: {error}")
        return 2

    code, summary, details = evaluate(
        paths,
        human_approved=args.human_approved,
        cross_family_approved=args.cross_family_approved,
    )
    for path, cls, reason in details:
        print(f"  [{cls}] {path} ({reason})")
    print(summary)
    return code


if __name__ == "__main__":
    raise SystemExit(main())

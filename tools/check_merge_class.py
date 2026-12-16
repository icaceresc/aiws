"""Merge-class gate: may this pull request merge without the Human? See docs/auto-merge-policy.md (stage 1).

A PR passes only when main is green, every changed path is `safe`, it deletes little, and a dispatch of
merge-class.yml approved the head SHA for a model family other than the author's. It waits (still blocked) when one of
those is missing; the Human merges what is reserved (the ruleset's admin bypass). It fails on an empty diff, an error,
or a bad or missing author line on a PR with no reserved path. Fail-closed: a path no safe rule lists is Human-only.

The gate reads text, git and API answers only; it never runs code of the PR.

  PR body:    AIWS-AUTHOR family=claude    (family: claude, codex or gemini)

Run:
  python -B tools/check_merge_class.py --base MAIN --head SHA --approval none|FAMILY --pr-body-file F --main-runs-file F

Exit: 0 passes; 3 waiting; 1 error (or a crash); 2 usage or git error.
Only 0 lets the PR merge: the workflow turns 0 into a `success` status, 3 into `pending` and the rest into `failure`.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import unicodedata
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
FAMILIES = ("claude", "codex", "gemini")
PASS, ERROR, WAITING = 0, 1, 3  # WAITING is not 1 (a crash) or 2 (usage), so neither can read as waiting
MAX_REMOVED_LINES, MAX_DELETED_FILES = 200, 3  # more is a large deletion: the Human merges it
MAIN_CI = ".github/workflows/aiws-checks.yml"  # must have passed on the tip of main

# Human-only rules are evaluated first, and case-insensitively (a case-insensitive file system folds two spellings into
# one file).
HUMAN_ONLY_RULES: tuple[tuple[str, str], ...] = (
    (".github/**", "CI workflows and permissions: no agent merges a change to its own CI"),
    ("**/.*/**", "hidden folders hold agent and tool configuration"),
    ("**/.*", "hidden files hold agent and tool configuration"),
    ("**/AGENTS.md", "agent instructions, wherever they are"),
    ("**/CLAUDE.md", "agent instructions, wherever they are"),
    ("**/GEMINI.md", "agent instructions, wherever they are"),
    ("**/SKILL.md", "Skills are instructions the agents obey"),
    ("**/AGENTS.*.md", "override files that win over the instructions"),
    ("**/CLAUDE.*.md", "local instruction files"),
    ("**/GEMINI.*.md", "local instruction files"),
    ("**/_agents/**", "Antigravity workspace configuration"),
    ("**/_agent/**", "Antigravity workspace configuration"),
    ("**/hooks.json", "agent configuration, wherever it is"),
    ("**/mcp_config.json", "agent configuration, wherever it is"),
    ("**/skills.json", "agent configuration, wherever it is"),
    ("**/plugins.json", "agent configuration, wherever it is"),
    ("**/rules.json", "agent configuration, wherever it is"),
    ("project/**", "context and plans: agents receive them at session start and carry them out"),
    ("docs/auto-merge-policy.md", "this policy"),
    ("**/*.py", "code and tests, wherever they are"),
    ("**/*.ps1", "code, wherever it is"),
    ("**/*.sh", "code, wherever it is"),
    ("**/*.yml", "configuration, wherever it is"),
    ("**/*.yaml", "configuration, wherever it is"),
    ("**/*.toml", "configuration, wherever it is"),
    ("deployment/**", "installer, bootstrap, guard, hooks, verifier"),
    ("tools/**", "builders, checks and their tests"),
    ("worker/**", "the AIWS instructions, their fingerprints and the rule-to-control table"),
    ("skills/**", "Skills are instructions the agents obey"),
    ("distribution/**", "versions: release manifests and notes"),
    ("integrations/**", "instructions for agents and bots; the installer writes some of them"),
    ("evals/aiws-orchestration/**", "inputs of a validator that CI runs"),
    ("evals/aiws-09501/**", "inputs of a validator that CI runs"),
    ("evals/four-pillars/**", "inputs of a validator that CI runs"),
    ("INSTALL.md", "installation runbook"),
    ("docs/upgrade-from-0.9.md", "installation runbook"),
    (".gitignore", "repository ignore rules"),
    (".gitattributes", "repository git attribute rules"),
    ("LICENSE", "repository license"),
    ("local.example/**", "private-term overlay template"),
)

# An allowlist of folders AND file types: a script or an executable type in a safe folder is not safe.
SAFE_RULES: tuple[tuple[str, str], ...] = (
    ("README.md", "top-level documentation"),
    ("README.*.md", "localized top-level documentation"),
    ("CHANGELOG.md", "changelog"),
    ("docs/**/*.md", "documentation"),
    ("docs/**/*.svg", "diagrams"),
    ("docs/**/*.png", "images"),
    ("docs/flags/LICENSE", "licence of the flag images"),
    ("assets/**/*.png", "static media"),
    ("assets/**/*.svg", "static media"),
    ("evals/**/*.md", "evaluation notes, not read by CI"),
    ("evals/**/*.txt", "evaluation records, not read by CI"),
    ("evals/**/*.json", "evaluation records, not read by CI"),
    ("evals/**/*.jsonl", "evaluation records, not read by CI"),
)

UNLISTED_REASON = "unlisted path (fail-closed default)"
# What Windows cannot hold as a file name: reserved characters and device names.
WINDOWS = re.compile(r'[<>:"|?*\\]|(?:^|/)(?:CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9])(?:\.[^/]*)?(?:/|$)', re.I)


def normalize_path(raw: str) -> str | None:
    """The path as git reports it (POSIX form), or None when it is empty, escapes the repository, or is one that a
    file system or a reader could take for another: a name Windows cannot hold, a control or invisible character, a
    space or a dot at the end of a name."""
    path = raw[2:] if raw.startswith("./") else raw
    if not path or path.startswith("/") or "\ufffd" in path or WINDOWS.search(path):
        return None
    if any(unicodedata.category(c) in ("Cc", "Cf", "Zl", "Zp") for c in path):
        return None
    for part in path.split("/"):
        if part in ("", ".", "..") or part != part.strip(" ") or part.endswith("."):
            return None
    return path


def glob_match(path: str, pattern: str) -> bool:
    """`**/` matches any depth (also none), `**` anything, `*` stays inside one folder."""
    stars = {r"\*\*/": "(?:.*/)?", r"\*\*": ".*", r"\*": "[^/]*"}
    regex = re.sub(r"\\\*\\\*/|\\\*\\\*|\\\*", lambda found: stars[found.group()], re.escape(pattern))
    return re.fullmatch(regex, path) is not None


def classify_path(raw: str) -> tuple[str, str, bool]:
    """(class, reason, matched an explicit rule) for one path."""
    path = normalize_path(raw)
    if path is None:
        return "human-only", "invalid or escaping path (fail-closed)", False
    folded = path.lower()
    for pattern, reason in HUMAN_ONLY_RULES:
        if glob_match(folded, pattern.lower()):
            return "human-only", reason, True
    for pattern, reason in SAFE_RULES:
        if glob_match(path, pattern):
            return "safe", reason, True
    return "human-only", UNLISTED_REASON, False


AUTHOR = re.compile(r"^AIWS-AUTHOR family=(claude|codex|gemini)[ \t\r]*$", re.M)


def author_family(pr_body: str) -> str | None:
    found = set(AUTHOR.findall(pr_body))  # hidden or quoted claims count too: two different ones mean no author
    return found.pop() if len(found) == 1 else None


def main_is_green(data: dict, main_sha: str) -> bool:
    """Every push run of the tip of main passed, the repository checks among them. `data` is the Actions runs API."""
    runs = data.get("workflow_runs") or []
    return (data.get("total_count") == len(runs)
            and all(r.get("head_sha") == main_sha and r.get("conclusion") in ("success", "skipped", "neutral") for r in runs)
            and any(r.get("path") == MAIN_CI and r.get("conclusion") == "success" for r in runs))


def evaluate(paths: list[str], *, author: str | None, approval: str | None, main_green: bool, removed_lines: int,
             deleted_files: int, irregular: frozenset[str] = frozenset()) -> tuple[int, str, list[tuple[str, str, str]]]:
    """(exit code, one-line summary of at most 140 characters, details). `irregular` paths are always Human-only."""
    if not paths:
        return ERROR, "FAIL: no changed files (fail closed)", []
    details = [(p, "human-only", "not a plain file (link, executable, binary) or collides") if p in irregular
               else (p, *classify_path(p)[:2]) for p in paths]
    human = sum(cls == "human-only" for _, cls, _ in details)
    if human:  # before the author line: such a PR never passes, so Dependabot's waits instead of failing
        return WAITING, f"WAITING: {human} Human-only path(s): the Human merges this PR", details
    if author is None:
        return ERROR, "FAIL: the PR body needs exactly one line `AIWS-AUTHOR family=<claude|codex|gemini>`", details
    if removed_lines > MAX_REMOVED_LINES or deleted_files > MAX_DELETED_FILES:
        size = f"{removed_lines} lines and {deleted_files} files removed"
        return WAITING, f"WAITING: large deletion ({size}): the Human merges this PR", details
    if not main_green:
        return WAITING, "WAITING: main is not green; re-run when its checks pass", details
    if approval is None or approval == author:
        return WAITING, f"WAITING: no approval of this head by a family other than {author}", details
    return PASS, f"PASS: {len(details)} safe path(s), approved by {approval} (author {author})", details


def git(repo: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, encoding="utf-8", errors="replace")


def fold(path: str) -> str:
    """How a case-insensitive file system that normalizes Unicode reads a path."""
    return unicodedata.normalize("NFC", path).casefold()


def changed_files(repo: Path, base: str, head: str) -> tuple[list[str], frozenset[str], int, int]:
    """For BASE...HEAD: (changed paths, the irregular ones, removed lines, deleted files). Irregular: the old or new git
    mode is not a plain 100644 file; a binary that is not a new image (nothing can measure or read it); or a name that
    differs from another in the head only in case or Unicode form, in the file or in one of its folders."""
    for ref in (base, head):
        if git(repo, "rev-parse", "-q", "--verify", f"{ref}^{{commit}}").returncode != 0:
            raise ValueError(f"ref not found: {ref}")
    outputs = []
    for command in (("diff", "--raw"), ("diff", "--numstat"), ("ls-tree", "-r", "--name-only")):
        refs = (head,) if command[0] == "ls-tree" else ("--no-renames", f"{base}...{head}")
        result = git(repo, *command, "-z", *refs, "--")
        if result.returncode != 0:
            raise ValueError(f"git {command[0]} failed for {base}...{head}")
        outputs.append([f for f in result.stdout.split("\0") if f])
    fields, counts, tree = outputs
    if len(fields) % 2 or len(counts) != len(fields) // 2:
        raise ValueError("unreadable git diff output")
    spellings: dict[str, set[str]] = {}
    for entry in tree:
        parts = entry.split("/")
        for end in range(1, len(parts) + 1):
            prefix = "/".join(parts[:end])
            spellings.setdefault(fold(prefix), set()).add(prefix)
    paths, irregular, removed, deleted = [], set(), 0, 0
    for meta, path, count in zip(fields[0::2], fields[1::2], counts):
        old, new, lines = meta.split()[0].lstrip(":"), meta.split()[1], count.split("\t")[1]
        parts = path.split("/")
        paths.append(path)
        deleted += new == "000000"
        removed += 0 if lines == "-" else int(lines)
        if ({old, new} - {"000000", "100644"}
                or (lines == "-" and (old != "000000" or not path.lower().endswith(".png")))
                or any(len(spellings.get(fold("/".join(parts[:end])), ())) > 1 for end in range(1, len(parts) + 1))):
            irregular.add(path)
    return sorted(paths), frozenset(irregular), removed, deleted


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--base", required=True, metavar="REF", help="the tip of main; changed files are BASE...HEAD")
    parser.add_argument("--head", default="HEAD", metavar="REF", help="PR head (default HEAD)")
    parser.add_argument("--approval", choices=("none", *FAMILIES), default="none",
                        help="the family a dispatch approved this head for")
    parser.add_argument("--pr-body-file", type=Path)
    parser.add_argument("--main-runs-file", type=Path, help="JSON of the push runs of BASE (actions/runs?head_sha=...)")
    parser.add_argument("--repo", type=Path, default=REPO)
    args = parser.parse_args(argv)
    try:
        paths, irregular, removed, deleted = changed_files(args.repo, args.base, args.head)
        main_sha = git(args.repo, "rev-parse", args.base).stdout.strip()
        body = args.pr_body_file.read_text(encoding="utf-8") if args.pr_body_file else ""
        main_runs = json.loads(args.main_runs_file.read_text(encoding="utf-8")) if args.main_runs_file else {}
    except (ValueError, OSError) as error:
        print(f"ERROR: {error}")
        return 2
    code, summary, details = evaluate(
        paths, author=author_family(body), approval=None if args.approval == "none" else args.approval,
        main_green=main_is_green(main_runs, main_sha), removed_lines=removed, deleted_files=deleted, irregular=irregular)
    for path, cls, reason in details:
        print(f"  [{cls}] {path} ({reason})")
    print(summary)
    return code


if __name__ == "__main__":
    raise SystemExit(main())

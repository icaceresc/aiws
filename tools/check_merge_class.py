"""Merge-class gate: may this pull request merge without the Human? (strict version decided on 2026-12-11)

A PR passes only when every changed path is `safe` AND an agent of another family than the author approved the exact
head SHA. It waits (still blocked) on a Human-only path, which the Human merges (the ruleset's admin bypass), or on a
missing approval. It fails on a bad or missing author line, an empty diff or an error. Fail-closed: a path that no safe
rule lists is Human-only, so is any code or CI configuration anywhere, and so is everything a CI validator reads.

The gate reads text and git only; it never runs code of the PR. Approval is a marker line in a PR comment, written by
the reviewing agent, because no separate account exists per agent. Author and reviewer agents share one GitHub
account, so a marker proves what an agent claimed, not who it is: that limit is accepted and written in
docs/auto-merge-policy.md.

  PR body:     AIWS-AUTHOR family=claude            (exactly one; family: claude, codex or gemini)
  PR comment:  AIWS-APPROVE family=codex sha=<40 hex of the PR head>   (by the owner, a member or a collaborator)

Run:
  python -B tools/check_merge_class.py --base BASE --head HEAD_SHA --pr-body-file F --comments-file F
  python -B tools/check_merge_class.py --files PATH [...] [--author-family F --approve F:SHA --head-sha SHA]
  python -B tools/check_merge_class.py --audit        (every tracked file matches an explicit rule)

Exit: 0 passes (or audit clean); 3 waiting; 1 error (or an unlisted tracked path, or a crash); 2 usage or git error.
Only 0 lets the PR merge: the workflow turns 0 into a `success` status, 3 into `pending` and the rest into `failure`.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
FAMILIES = ("claude", "codex", "gemini")
PASS, ERROR, WAITING = 0, 1, 3  # WAITING is not 1 (a crash) or 2 (usage), so neither can read as waiting

# Human-only rules are evaluated first, and case-insensitively (a case-insensitive file system folds two spellings into
# one file). `**/` matches any depth (also none); `*` stays inside one folder.
HUMAN_ONLY_RULES: tuple[tuple[str, str], ...] = (
    (".github/**", "CI workflows and permissions: no agent merges a change to its own CI"),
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
    ("distribution/**", "release manifests and closure-checked release notes"),
    ("evals/aiws-orchestration/**", "inputs of a validator that CI runs"),
    ("evals/aiws-09501/**", "inputs of a validator that CI runs"),
    ("evals/four-pillars/**", "inputs of a validator that CI runs"),
    ("integrations/orca/companion/**", "the installer writes SOUL-block.md into a bot's instructions"),
    ("integrations/**/*.json", "integration data, not documentation"),
    ("AGENTS.md", "root agent instructions and install trigger"),
    ("CLAUDE.md", "root agent instructions"),
    ("INSTALL.md", "installation runbook"),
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
    ("integrations/**/*.md", "integration documentation and templates"),
    ("project/**/*.md", "project context and plans"),
)

UNLISTED_REASON = "unlisted path (fail-closed default)"


def normalize_path(raw: str) -> str | None:
    """The path as git reports it (POSIX form), or None when it is empty, escapes the repository, or is one that a
    file system could read as another file (backslash, control character, a space or a dot at the end of a name)."""
    path = raw[2:] if raw.startswith("./") else raw
    if not path or path.startswith("/") or "\\" in path or "\ufffd" in path or any(ord(c) < 32 for c in path):
        return None
    parts = path.split("/")
    for part in parts:
        if part in ("", ".", "..") or part != part.strip(" ") or part.endswith(".") or part.endswith(" "):
            return None
    return path


def glob_match(path: str, pattern: str) -> bool:
    out, i = ["^"], 0
    while i < len(pattern):
        if pattern.startswith("**/", i):
            out.append("(?:.*/)?")
            i += 3
        elif pattern.startswith("**", i):
            out.append(".*")
            i += 2
        elif pattern[i] == "*":
            out.append("[^/]*")
            i += 1
        elif pattern[i] == "?":
            out.append("[^/]")
            i += 1
        else:
            out.append(re.escape(pattern[i]))
            i += 1
    out.append("$")
    return re.match("".join(out), path) is not None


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


AUTHOR = re.compile(r"^AIWS-AUTHOR family=(claude|codex|gemini)[ \t]*$", re.M)
APPROVE = re.compile(r"^AIWS-APPROVE family=(claude|codex|gemini) sha=([0-9a-f]{40})[ \t]*$", re.M)
TRUSTED = ("OWNER", "MEMBER", "COLLABORATOR")  # author_association values whose comments can approve


MAX_TEXT = 200_000  # characters read from one body or comment; the scan is linear, this only bounds the work
FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")
QUOTE = re.compile(r"^ {0,3}>")


def visible_lines(text: str) -> str:
    """The lines a reader sees as ordinary text: no fenced code (an unclosed fence runs to the end), no HTML comment
    (an unclosed one too), no quote or the lines that lazily continue it; LF line ends. One pass, linear in the text."""
    lines = (text or "")[:MAX_TEXT].replace("\r\n", "\n").replace("\r", "\n").split("\n")
    kept, fence, in_comment, in_quote = [], None, False, False
    for line in lines:
        if fence:
            closing = re.match(r"^ {0,3}(" + re.escape(fence[0]) + r"{" + str(len(fence)) + r",})[ \t]*$", line)
            if closing:
                fence = None
            continue
        out = ""
        while line:
            if in_comment:
                end = line.find("-->")
                if end < 0:
                    line = ""
                else:
                    in_comment, line = False, line[end + 3:]
            else:
                start = line.find("<!--")
                if start < 0:
                    out, line = out + line, ""
                else:
                    out, in_comment, line = out + line[:start], True, line[start + 4:]
        if not out.strip():
            in_quote = False  # a blank line ends a quote
            continue
        opening = FENCE.match(out)
        if opening and not (opening.group(1)[0] == "`" and "`" in opening.group(2)):
            fence, in_quote = opening.group(1), False
            continue
        if QUOTE.match(out):
            in_quote = True
            continue
        if in_quote and out.strip():
            continue  # lazy continuation of the quote above
        in_quote = False
        kept.append(out)
    return "\n".join(kept)


def author_family(pr_body: str) -> str | None:
    found = set(AUTHOR.findall(visible_lines(pr_body)))
    return found.pop() if len(found) == 1 else None  # none, or two different claims: no author


def approving_families(comment_bodies: list[str], head_sha: str, author: str | None) -> set[str]:
    """Families other than the author's that approved exactly this head SHA."""
    families = {family for body in comment_bodies for family, sha in APPROVE.findall(visible_lines(body))
                if sha == head_sha.lower()}
    return families - {author} if author else set()


def evaluate(paths: list[str], *, author: str | None, approvals: set[str],
             irregular: frozenset[str] = frozenset()) -> tuple[int, str, list[tuple[str, str, str]]]:
    """(exit code, one-line summary of at most 140 characters, details). `irregular`: paths whose git mode is not a plain
    file (symlink, submodule, executable): always Human-only."""
    if not paths:
        return ERROR, "FAIL: no changed files (fail closed)", []
    details = [(p, "human-only", "not a plain file (symlink, submodule or executable)") if p in irregular
               else (p, *classify_path(p)[:2]) for p in paths]
    if author is None:
        return ERROR, "FAIL: the PR body needs exactly one line `AIWS-AUTHOR family=<claude|codex|gemini>`", details
    human = [d for d in details if d[1] == "human-only"]
    if human:
        return WAITING, f"WAITING: {len(human)} Human-only path(s): the Human merges this PR", details
    if not approvals:
        return WAITING, f"WAITING: {len(details)} safe path(s), no AIWS-APPROVE of this head by a family other than {author}", details
    return PASS, f"PASS: {len(details)} safe path(s), approved by {', '.join(sorted(approvals))} (author {author})", details


def git(repo: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, encoding="utf-8", errors="replace")


def changed_files(repo: Path, base: str, head: str) -> tuple[list[str], frozenset[str]]:
    """(changed paths, those whose old or new git mode is not a plain 100644 file) for BASE...HEAD."""
    for ref in (base, head):
        if git(repo, "rev-parse", "-q", "--verify", f"{ref}^{{commit}}").returncode != 0:
            raise ValueError(f"ref not found: {ref}")
    diff = git(repo, "diff", "--raw", "-z", "--no-renames", f"{base}...{head}", "--")
    if diff.returncode != 0:
        raise ValueError(f"git diff failed for {base}...{head}")
    fields = [f for f in diff.stdout.split("\0") if f]
    if len(fields) % 2:
        raise ValueError("unreadable git diff output")
    paths, irregular = [], set()
    for meta, path in zip(fields[0::2], fields[1::2]):
        old, new = meta.split()[0].lstrip(":"), meta.split()[1]
        paths.append(path)
        if {old, new} - {"000000", "100644"}:
            irregular.add(path)
    return sorted(paths), frozenset(irregular)


def tracked_files(repo: Path) -> list[str]:
    result = git(repo, "ls-files", "-z")
    if result.returncode != 0:
        raise ValueError("git ls-files failed")
    return sorted(p for p in result.stdout.split("\0") if p)


def read_comments(path: Path) -> list[str]:
    """Bodies of the comments written by the owner, a member or a collaborator; anyone else's cannot approve."""
    data = json.loads(path.read_text(encoding="utf-8"))
    pages = data if data and isinstance(data[0], list) else [data]  # `gh api --paginate --slurp` or a flat list
    return [str(item.get("body") or "") for page in pages for item in page if item.get("author_association") in TRUSTED]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--base", metavar="REF", help="merge base ref; changed files are BASE...HEAD")
    source.add_argument("--files", nargs="+", metavar="PATH", help="classify these repo-relative paths")
    source.add_argument("--audit", action="store_true", help="every tracked file must match an explicit rule")
    parser.add_argument("--head", default="HEAD", metavar="REF", help="PR head (default HEAD)")
    parser.add_argument("--head-sha", help="the 40-hex SHA the approvals must name (default: --head resolved)")
    parser.add_argument("--pr-body-file", type=Path)
    parser.add_argument("--comments-file", type=Path, help="JSON of the PR comments (gh api .../issues/N/comments)")
    parser.add_argument("--author-family", choices=FAMILIES, help="with --files: the author's family")
    parser.add_argument("--approve", action="append", default=[], metavar="FAMILY", help="with --files: a family that approved")
    parser.add_argument("--repo", type=Path, default=REPO)
    args = parser.parse_args(argv)
    try:
        if args.audit:
            files = tracked_files(args.repo)
            unlisted = [p for p in files if not classify_path(p)[2]]
            for path in unlisted:
                print(f"UNLISTED: {path}")
            print(f"{'FAIL' if unlisted else 'PASS'}: audited {len(files)} file(s), {len(unlisted)} unlisted")
            return 1 if unlisted else 0
        if args.files is not None:
            paths, author, approvals, irregular = args.files, args.author_family, set(args.approve) - {args.author_family}, frozenset()
        else:
            if not args.base:
                parser.error("give --base, --files or --audit")
            paths, irregular = changed_files(args.repo, args.base, args.head)
            head_sha = (args.head_sha or git(args.repo, "rev-parse", args.head).stdout.strip()).lower()
            body = args.pr_body_file.read_text(encoding="utf-8") if args.pr_body_file else ""
            comments = read_comments(args.comments_file) if args.comments_file else []
            author = author_family(body)
            approvals = approving_families(comments, head_sha, author)
    except (ValueError, OSError) as error:
        print(f"ERROR: {error}")
        return 2
    code, summary, details = evaluate(paths, author=author, approvals=approvals, irregular=irregular)
    for path, cls, reason in details:
        print(f"  [{cls}] {path} ({reason})")
    print(summary)
    return code


if __name__ == "__main__":
    raise SystemExit(main())

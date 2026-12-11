"""Check relative links in Markdown files against the Git tree.

Parses inline `[text](target)` links (supporting `<...>` destinations and balanced
parentheses) and single-line reference definitions `[ref]: target` (the destination must
appear on the definition's line). Skips `http://`, `https://`, `mailto:`, `#anchor`-only
links, fenced code blocks (including inside blockquotes), and inline code spans.

Paths and `--exclude` patterns use POSIX `/` separators with case-sensitive `fnmatchcase`
matching on both Windows and Linux. Default mode checks only Markdown files changed
relative to `--base REF` (default `origin/main`, falling back to all tracked Markdown files
if missing). `--all` checks all tracked Markdown files except `HISTORICAL` exclusions
(`evals/*/*`, `project/plans/*`, `distribution/RELEASE-*.md`).

`KNOWN_MISSING` lists, per file, the exact link targets preserved evidence may keep although they do not exist
(raw artifacts never bundled, frozen snapshot copies not kept); nothing else in those files is ignored, and the summary
counts the ignored links among the files it checked (in `--all` mode the historical files are skipped before that).

Run: python -B tools/check_links.py [--all] [--base REF] [--exclude GLOB ...]
Exit codes: 0 no broken links; 1 one or more broken links found; 2 usage error.
"""
from __future__ import annotations

import argparse
import fnmatch
import posixpath
import re
import subprocess
import sys
import urllib.parse
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]

# Historical evidence paths skipped by --all so past campaigns, closed plans, and release notes
# are not rewritten. Listed explicitly here rather than silently ignored.
HISTORICAL: tuple[str, ...] = (
    "evals/*/*",
    "evals/*/**",
    "project/plans/*",
    "project/plans/**",
    "distribution/RELEASE-*.md",
)

# Links in preserved evidence whose target is known not to exist in the tree. Each entry is explicit: the file, and the
# exact link targets it may keep. Any other broken link in these files still fails, and `--all` prints how many were
# ignored in the files it selects. Reasons: the raw artifacts were never bundled (protected archive), or the frozen policy
# snapshots in the archived adaptive-routing campaign link a sibling `development-and-model-work.md` that was not kept (the
# campaign's version is `skills/aiws-orchestration/references/development-and-model-work.md` at commit 786bcdb). Links
# that could be pinned were not listed: they point to that commit's permalink instead.
KNOWN_MISSING: dict[str, tuple[str, ...]] = {
    "evals/four-pillars/jp092-fire-evidence/REPORT.md": (
        "B-question-state.json", "B-intervention.json", "final-workers.json", "B-final-transcript.json",
        "B-repository.json", "A-repository.json", "B-review-show.json", "A-verify.json", "B-verify.json",
        "final-preservation-checks.json",
    ),
    "evals/aiews-09400/s1-guards/README.md": ("live-events.log",),
    "evals/archive/intelligent-routing/adaptive-routing/baseline-policy.md": ("development-and-model-work.md",),
    "evals/archive/intelligent-routing/adaptive-routing/candidate-policy.md": ("development-and-model-work.md",),
}

EXTERNAL_SCHEMES = ("http://", "https://", "mailto:")

BLOCKQUOTE_PREFIX_RE = re.compile(r"^(?:[ \t]{0,3}>[ \t]?)+")
FENCE_RE = re.compile(r"^[ \t]{0,3}(`{3,}|~{3,})(.*)$")
HEADING_RE = re.compile(r"^[ \t]{0,3}(#{1,6})[ \t]+(.+?)(?:[ \t]+#+[ \t]*)?$")
SETEXT_RE = re.compile(r"^[ \t]{0,3}(=+|-+)[ \t]*$")
REF_DEF_RE = re.compile(r"^[ \t]{0,3}\[([^\]]+)\]:[ \t]*(.+?)[ \t]*$")


def git_run(repo: Path, *args: str, check: bool = True) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["git", "-C", str(repo), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=check,
    )


def tracked_tree(repo: Path) -> tuple[set[str], set[str]]:
    """Return (tracked_files, tracked_dirs) as POSIX paths relative to repo root."""
    res = git_run(repo, "ls-files", "-z")
    files = {p for p in res.stdout.split("\0") if p}
    dirs: set[str] = set()
    for path in files:
        parts = path.split("/")
        for i in range(1, len(parts)):
            dirs.add("/".join(parts[:i]))
    return files, dirs


def changed_markdown_files(repo: Path, base: str) -> tuple[list[str], bool]:
    """Return (changed_md_files, base_exists). Compares base against the working tree."""
    verify = git_run(repo, "rev-parse", "--verify", "--quiet", base, check=False)
    if verify.returncode != 0:
        return [], False
    diff = git_run(repo, "diff", "--name-only", "--diff-filter=d", "-z", base, "--")
    files = [
        p for p in diff.stdout.split("\0")
        if p and p.lower().endswith(".md")
    ]
    return sorted(files), True


def matches_any(path: str, patterns: tuple[str, ...] | list[str]) -> bool:
    norm_path = path.replace("\\", "/")
    return any(fnmatch.fnmatchcase(norm_path, pat.replace("\\", "/")) for pat in patterns)


def update_fence_state(raw_line: str, fence_char: str | None, fence_len: int) -> tuple[bool, str | None, int]:
    """Track fenced code blocks, including fences nested inside blockquotes.

    Returns (is_fence_or_inside, new_fence_char, new_fence_len).
    """
    stripped = BLOCKQUOTE_PREFIX_RE.sub("", raw_line)
    m_fence = FENCE_RE.match(stripped)
    if m_fence:
        marker = m_fence.group(1)
        rest = m_fence.group(2)
        if fence_char is None:
            if not (marker[0] == "`" and "`" in rest):
                return True, marker[0], len(marker)
        elif marker[0] == fence_char and len(marker) >= fence_len and not rest.strip():
            return True, None, 0
    return fence_char is not None, fence_char, fence_len


def strip_inline_code(line: str) -> str:
    """Replace inline code spans with spaces of equal length so links inside code are skipped."""
    out: list[str] = []
    i = 0
    n = len(line)
    while i < n:
        if line[i] == "`":
            j = i
            while j < n and line[j] == "`":
                j += 1
            tick_len = j - i
            close = line.find("`" * tick_len, j)
            if close != -1:
                end = close + tick_len
                while end < n and line[end] == "`":
                    close = line.find("`" * tick_len, end)
                    if close == -1:
                        break
                    end = close + tick_len
                if close != -1:
                    out.append(" " * (end - i))
                    i = end
                    continue
            out.append(line[i:j])
            i = j
        else:
            out.append(line[i])
            i += 1
    return "".join(out)


def extract_target(raw: str) -> str:
    """Extract the URL/path target from an inline (...) or reference definition tail."""
    s = raw.strip()
    if not s:
        return ""
    if s.startswith("<"):
        end = s.find(">")
        if end != -1:
            return s[1:end].strip()
    return s.split(None, 1)[0]


def iter_inline_targets(line: str) -> list[str]:
    """Extract inline `[text](target)` destinations, supporting `<...>` and balanced `(...)`."""
    targets: list[str] = []
    i = 0
    n = len(line)
    while i < n:
        if line[i] == "\\" and i + 1 < n:
            i += 2
            continue
        if line[i] != "[":
            i += 1
            continue
        # Find matching ']' (allowing nested '[...]')
        j = i + 1
        bracket_depth = 1
        while j < n and bracket_depth > 0:
            if line[j] == "\\" and j + 1 < n:
                j += 2
                continue
            if line[j] == "[":
                bracket_depth += 1
            elif line[j] == "]":
                bracket_depth -= 1
            j += 1
        if bracket_depth != 0 or j >= n or line[j] != "(":
            i += 1
            continue
        # Scan '(...)' destination with '<...>' and balanced parentheses
        k = j + 1
        while k < n and line[k].isspace():
            k += 1
        if k < n and line[k] == "<":
            gt = k + 1
            while gt < n and line[gt] != ">":
                if line[gt] == "\\" and gt + 1 < n:
                    gt += 2
                    continue
                gt += 1
            if gt < n:
                close = line.find(")", gt + 1)
                if close != -1:
                    target = extract_target(line[j + 1:close])
                    if target:
                        targets.append(target)
                    i = close + 1
                    continue
        paren_depth = 1
        k = j + 1
        while k < n and paren_depth > 0:
            if line[k] == "\\" and k + 1 < n:
                k += 2
                continue
            if line[k] == "(":
                paren_depth += 1
            elif line[k] == ")":
                paren_depth -= 1
            k += 1
        if paren_depth == 0:
            target = extract_target(line[j + 1:k - 1])
            if target:
                targets.append(target)
            i = k
        else:
            i += 1
    return targets


def iter_markdown_links(text: str) -> list[tuple[int, str]]:
    """Return [(line_number, target), ...] outside fenced code blocks and inline code."""
    links: list[tuple[int, str]] = []
    fence_char: str | None = None
    fence_len = 0

    for lineno, raw_line in enumerate(text.splitlines(), start=1):
        in_fence, fence_char, fence_len = update_fence_state(raw_line, fence_char, fence_len)
        if in_fence:
            continue

        cleaned = strip_inline_code(raw_line)
        m_ref = REF_DEF_RE.match(cleaned)
        if m_ref:
            target = extract_target(m_ref.group(2))
            if target:
                links.append((lineno, target))
            continue

        for target in iter_inline_targets(cleaned):
            links.append((lineno, target))

    return links


def github_slug(heading_text: str) -> str:
    """Compute a GitHub-style heading slug: lowercase, spaces to '-', punctuation dropped."""
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", heading_text)
    text = text.replace("`", "")
    text = text.strip().lower()
    cleaned = []
    for ch in text:
        if ch.isalnum() or ch in (" ", "-", "_"):
            cleaned.append("-" if ch == " " else ch)
    return "".join(cleaned)


def heading_slugs(text: str) -> set[str]:
    """Return the set of GitHub-style heading slugs (ATX and Setext) in a Markdown document."""
    slugs: set[str] = set()
    counts: dict[str, int] = {}
    fence_char: str | None = None
    fence_len = 0
    prev_text: str | None = None

    def add_heading(raw_heading: str) -> None:
        base = github_slug(raw_heading)
        if not base:
            return
        n = counts.get(base, 0)
        counts[base] = n + 1
        slugs.add(base if n == 0 else f"{base}-{n}")

    for raw_line in text.splitlines():
        in_fence, fence_char, fence_len = update_fence_state(raw_line, fence_char, fence_len)
        if in_fence:
            prev_text = None
            continue

        stripped = BLOCKQUOTE_PREFIX_RE.sub("", raw_line)
        m_head = HEADING_RE.match(stripped)
        if m_head:
            add_heading(m_head.group(2))
            prev_text = None
            continue

        if prev_text and SETEXT_RE.match(stripped):
            add_heading(prev_text)
            prev_text = None
            continue

        s = stripped.strip()
        if not s or REF_DEF_RE.match(stripped) or s.startswith(("-", "*", "+")) and len(s) > 1 and s[1] == " ":
            prev_text = None
        else:
            prev_text = s

    return slugs


def is_external_or_anchor_only(target: str) -> bool:
    lower = target.lower()
    return lower.startswith(EXTERNAL_SCHEMES) or target.startswith("#")


def resolve_repo_path(source_rel_posix: str, link_path: str) -> str:
    """Resolve link_path relative to source_rel_posix's directory, returning a POSIX path."""
    unquoted = urllib.parse.unquote(link_path)
    if unquoted.startswith("/"):
        return posixpath.normpath(unquoted.lstrip("/"))
    base_dir = posixpath.dirname(source_rel_posix)
    joined = posixpath.join(base_dir, unquoted) if base_dir else unquoted
    return posixpath.normpath(joined)


def check_repo(
    repo: Path,
    *,
    all_files: bool = False,
    base: str = "origin/main",
    excludes: list[str] | None = None,
    include_historical: bool = False,
) -> tuple[list[tuple[str, int, str, str]], dict[str, int]]:
    """Check links and return (errors, stats).

    Each error is (file, line, target, reason).
    """
    tracked_files, tracked_dirs = tracked_tree(repo)
    excludes = excludes or []

    if all_files:
        candidates = sorted(p for p in tracked_files if p.lower().endswith(".md"))
    else:
        candidates, base_exists = changed_markdown_files(repo, base)
        if not base_exists:
            print(f"NOTE: base '{base}' not found; falling back to checking all tracked Markdown files.")
            candidates = sorted(p for p in tracked_files if p.lower().endswith(".md"))
            all_files = True

    skipped_historical_files = 0
    skipped_historical_links = 0
    known_ignored = 0
    checked_files = 0
    checked_links = 0
    errors: list[tuple[str, int, str, str]] = []
    slug_cache: dict[str, set[str]] = {}

    for rel_path in candidates:
        if matches_any(rel_path, excludes):
            continue
        if all_files and not include_historical and matches_any(rel_path, HISTORICAL):
            skipped_historical_files += 1
            file_path = repo / rel_path
            if file_path.is_file():
                text = file_path.read_text(encoding="utf-8", errors="replace")
                skipped_historical_links += sum(
                    1 for _, t in iter_markdown_links(text) if not is_external_or_anchor_only(t)
                )
            continue

        file_path = repo / rel_path
        if not file_path.is_file():
            continue

        checked_files += 1
        text = file_path.read_text(encoding="utf-8", errors="replace")
        for lineno, target in iter_markdown_links(text):
            if is_external_or_anchor_only(target):
                continue

            checked_links += 1
            path_part, has_hash, anchor_part = target.partition("#")
            path_part = path_part.split("?", 1)[0]
            resolved = resolve_repo_path(rel_path, path_part)

            if resolved == ".." or resolved.startswith("../"):
                errors.append((rel_path, lineno, target, "path escapes repository root"))
                continue

            if resolved == ".":
                continue

            resolved_no_slash = resolved.rstrip("/")
            is_file = resolved_no_slash in tracked_files
            is_dir = resolved_no_slash in tracked_dirs

            if not is_file and not is_dir:
                if target in KNOWN_MISSING.get(rel_path, ()):
                    known_ignored += 1
                    continue
                errors.append((rel_path, lineno, target, f"missing in git tree ({resolved_no_slash})"))
                continue

            if has_hash and anchor_part and is_file and resolved_no_slash.lower().endswith(".md"):
                anchor_unquoted = urllib.parse.unquote(anchor_part).lower()
                if resolved_no_slash not in slug_cache:
                    try:
                        target_text = (repo / resolved_no_slash).read_text(encoding="utf-8", errors="replace")
                    except OSError:
                        errors.append((rel_path, lineno, target, f"missing in working tree ({resolved_no_slash})"))
                        continue
                    slug_cache[resolved_no_slash] = heading_slugs(target_text)
                if anchor_unquoted not in slug_cache[resolved_no_slash]:
                    errors.append((rel_path, lineno, target, f"missing anchor '#{anchor_part}' in {resolved_no_slash}"))

    stats = {
        "checked_files": checked_files,
        "checked_links": checked_links,
        "skipped_historical_files": skipped_historical_files,
        "skipped_historical_links": skipped_historical_links,
        "known_ignored": known_ignored,
    }
    return errors, stats


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--all", action="store_true", help="check all tracked Markdown files")
    parser.add_argument("--base", default="origin/main", help="Git ref to diff against in default mode (default: origin/main)")
    parser.add_argument("--exclude", action="append", default=[], metavar="GLOB", help="exclude files matching GLOB (repeatable)")
    parser.add_argument("--repo", type=Path, default=REPO, help="repository root (default: auto-detected)")
    args = parser.parse_args(argv)

    errors, stats = check_repo(
        args.repo,
        all_files=args.all,
        base=args.base,
        excludes=args.exclude,
    )

    for rel_path, lineno, target, reason in errors:
        print(f"{rel_path}:{lineno}: {target} -> {reason}")

    summary = f"Checked {stats['checked_links']} link(s) in {stats['checked_files']} file(s)"
    if stats["skipped_historical_files"]:
        summary += (
            f"; skipped {stats['skipped_historical_links']} link(s) in "
            f"{stats['skipped_historical_files']} historical file(s)"
        )
    if stats["known_ignored"]:
        summary += f"; ignored {stats['known_ignored']} listed known-missing link(s)"
    print(f"{'FAIL' if errors else 'PASS'}: {summary} ({len(errors)} broken)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())

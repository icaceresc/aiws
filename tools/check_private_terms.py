"""Check that no private term from the local overlay appears in this repository.

The owner's private terms (names of people, companies, user names, hostnames and similar) live in
`local/private-terms.txt`, which Git ignores; see `local.example/README.md`. This check reads them and
reports only where they appear (file paths at HEAD, commit ids in history), never the terms themselves.
`--history` scans what an ordinary push of branches and tags could publish: every commit reachable from `refs/heads/*`,
`refs/remotes/*` or `refs/tags/*`, plus tag messages. Local-only refs (Orca's `refs/orca/checkpoints/*`, the stash, notes) are
not scanned; neither are a special refspec that pushes a detached commit nor `git push --mirror`.

Run: python -B tools/check_private_terms.py [--terms <file>] [--history] [--require]
Exit codes: 0 clean, or no overlay (skipped, unless --require); 1 a term was found, or --require and no
overlay; 2 usage error.
"""
from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
DEFAULT_TERMS = REPO / "local" / "private-terms.txt"


def load_terms(path: Path) -> list[str]:
    terms = []
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        term = line.strip()
        if term and not term.startswith("#"):
            terms.append(term.lower())
    return terms


def head_hits(repo: Path, terms: list[str]) -> list[str]:
    """Committed files at HEAD whose content or path contains a term (the working tree is not read)."""
    args = ["git", "-C", str(repo), "grep", "-z", "-l", "-i", "-I", "-F"]
    for term in terms:
        args += ["-e", term]
    result = subprocess.run([*args, "HEAD", "--"], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if result.returncode not in (0, 1):
        raise RuntimeError("git grep failed")
    hits = {p.removeprefix("HEAD:") for p in result.stdout.split("\0") if p}
    names = subprocess.run(["git", "-C", str(repo), "ls-tree", "-r", "-z", "--name-only", "HEAD"],
                           capture_output=True, text=True, encoding="utf-8", errors="replace").stdout
    hits.update(p for p in names.split("\0") if p and any(t in p.lower() for t in terms))
    return sorted(hits)


def redact(text: str, terms: list[str]) -> str:
    """A reported path may itself contain a term: never print it."""
    for term in sorted(terms, key=len, reverse=True):
        text = re.sub(re.escape(term), "[private]", text, flags=re.IGNORECASE)
    return text


def history_hits(repo: Path, terms: list[str]) -> list[str]:
    log = subprocess.Popen(
        ["git", "-C", str(repo), "log", "--branches", "--remotes", "--tags", "-p", "--no-color", "--format=commit %H%n%an <%ae>%n%cn <%ce>%n%B"],
        stdout=subprocess.PIPE,
    )
    commits, current = [], None
    for raw in log.stdout:
        line = raw.decode("utf-8", "replace").lower()
        if line.startswith("commit ") and len(line.split()) == 2:
            current = line.split()[1]
            continue
        if current and current not in commits and any(t in line for t in terms):  # diffs include file names
            commits.append(current)
    if log.wait() != 0:
        raise RuntimeError("git log failed")
    def git_text(*args: str) -> str:
        return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True,
                              encoding="utf-8", errors="replace").stdout

    for name in git_text("for-each-ref", "refs/tags", "--format=%(refname)").split():
        text = git_text("for-each-ref", name, "--format=%(contents)").lower()
        if any(t in text for t in terms):
            commits.append("tag " + name.removeprefix("refs/tags/"))
    return commits


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--terms", type=Path, default=DEFAULT_TERMS)
    parser.add_argument("--history", action="store_true", help="also scan every commit and tag a push could publish (branches, remote-tracking branches and tags; not local-only refs such as refs/orca/ checkpoints, the stash or notes)")
    parser.add_argument("--require", action="store_true", help="fail when the overlay is missing (use before publishing)")
    parser.add_argument("--repo", type=Path, default=REPO)
    args = parser.parse_args(argv)
    terms = load_terms(args.terms) if args.terms.is_file() else []
    if not terms:
        what = "lists no terms" if args.terms.is_file() else "does not exist"
        print(f"{'FAIL' if args.require else 'SKIP'}: the private-term overlay {args.terms} {what} (see local.example/README.md)")
        return 1 if args.require else 0
    found = False
    files = head_hits(args.repo, terms)
    print(f"HEAD: {len(files)} file(s) contain a private term")
    for path in files:
        print("  " + redact(path, terms))
    found |= bool(files)
    if args.history:
        commits = history_hits(args.repo, terms)
        print(f"history: {len(commits)} commit(s) or tag(s) contain a private term")
        for item in commits[:50]:
            print("  " + item)
        found |= bool(commits)
    print("FAIL" if found else "PASS", f"({len(terms)} term(s) checked)")
    return 1 if found else 0


if __name__ == "__main__":
    sys.exit(main())

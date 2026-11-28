#!/usr/bin/env python3
"""AIEWS report check (0.9.400): what a Worker declares, compared mechanically with Git, the remote and GitHub.

Usage:
  aiews_report.py check --repo R --base REF [--head REF | --branch NAME] [claims...] [--json FILE]
  --branch NAME is a branch name, never a revision (use --head for those): refs/heads/NAME when it exists; otherwise
  the remote-tracking ref refs/remotes/REMOTE/NAME (--remote, default origin) is checked and a NOTE line says so, so a
  reviewer needs no local branch, only a fetch. Neither, or not a valid branch name: exit 2.
Claims (each optional; give what the report declares):
  --files a,b,...     files the report says it changed (worker_done --files-modified)
  --files-file FILE   the same list from a file (commas or one per line): the safe way to pass a Worker's list
  --commits s1,s2     commits the report names
  --pushed            the report says the branch is pushed (needs --branch; remote --remote, default origin)
  --clean             the report says nothing is left uncommitted
  --pr N              the report names a pull request whose head must be the checked head or inside it (a
                      merged PR); needs `gh`
  --test "CMD"        a check the report says passes; the ORCHESTRATOR supplies the command, never the report
                      (repeatable; run in R with a timeout, exit 0 expected)
  --report FILE       the report's prose, saved to a file by the orchestrator: a hex id it calls a commit ("commit
                      X", "merged as X", "**Commit:** X", a list under "Commits:") must exist (else REVIEW), and the AIEWS guard's events in this repository's
                      folder since the work began must be mentioned.
                      Never paste a Worker's text into a command line (`$(...)` would run in your shell); --body is
                      only for text you wrote yourself.
  --since ISO         start of the guard-event window (default: the commit time of the merge base)
  --session ID        narrow the guard events to one agent session id, when known
Exit: 0 PASS, 1 FAIL (a claim is false), 3 REVIEW (claims hold but something is unreported or unverifiable),
2 usage error. Read-only: it runs Git queries, `gh pr view`, and the --test commands it is given.

Findings
  FAIL   a declared file has no change in BASE..HEAD (or the working tree); a named commit does not exist; a declared
         commit is outside BASE..HEAD; the branch is not at HEAD on the remote; the tree is not clean; a test command
         fails; the PR head is not HEAD nor inside it. Free text never gives FAIL by itself.
  REVIEW a changed file is not declared (attribution); the prose calls a hex id a commit and no such commit exists
         (inspect it, or pass it with --commits); the guard denied a command or saw an exposure in the
         repository folder and the prose does not mention it; a claim could not be checked (no remote, no gh).
Other hex tokens in the prose (content hashes, memory ids, commits of another repository) are not claims: they are
ignored and appear in no finding. A fabricated id in prose without a commit word is therefore not caught: pass the
report's declared commits with --commits.
Limit: in a checkout shared by several Workers, a file another Worker changed passes as declared.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path

EXIT = {"PASS": 0, "FAIL": 1, "REVIEW": 3}
# Prose references (0.9.500): a hex token counts only when a commit word introduces it, in the same paragraph.
ID = re.compile(r"(?<![0-9A-Za-z_.#])[0-9a-fA-F]{7,40}(?![0-9A-Za-z_])")
SEP = r"[\s`'\"(),:;#=*_«»“”‘’\[\]>]"  # spaces, quotes, Markdown emphasis and code marks, label punctuation
WORD = (r"(?<![\w-])(?:commits?|sha|head|"
        r"merged|merge|squashed|rebased|reverted|cherry-picked|fusionad[oa]s?|confirmaci[oó]n(?:es)?)(?![\w-])")
COMMIT_WORDS = re.compile(rf"(?i){WORD}{SEP}*(?:(?:as|at|in|into|is|was|en|como|es){SEP}+)?"  # "merged as X"
                          rf"(?:[0-9a-f]{{7,40}}(?:{SEP}|\band\b|\bor\b|\by\b|\bo\b)+)*$")  # earlier ids of a list
QUALIFIED = re.compile(rf"(?i)(?<![\w-])(?:content|plugin|bundle|file|tree|blob|hash){SEP}*sha$")
LABEL = re.compile(rf"(?i){WORD}{SEP}*$")  # a line that introduces a list: "Commits:", "**Commits**", "## Commits"
BULLET = re.compile(r"\s*(?:[-*+]|\d+[.)])\s")
ITEM_START = re.compile(rf"\s*(?:[-*+]|\d+[.)])\s{SEP}*")
PARAGRAPH = re.compile(r"\n[ \t]*\n")
GUARD_WORDS = re.compile(r"guard|blocked|denied|bloque|deneg|exposure|exposici|credencial|credential", re.IGNORECASE)


def introduces(pattern: re.Pattern, text: str) -> bool:
    """PATTERN ends TEXT with a commit word, and that word is not a qualified hash ("content SHA", "plugin `SHA`",
    "**Content SHA:**"): a hash of something else, not a commit."""
    found = pattern.search(text)
    if not found:
        return False
    word_end = found.start() + len(re.match(r"[\w-]+", text[found.start():]).group(0))
    return not QUALIFIED.search(text[:word_end])


def prose_references(body: str) -> list[str]:
    """Hex tokens the prose presents as commits, in lower case: a commit word shortly before the token in the same
    paragraph ("commit X", "merged as X", "**Commit:** `X`", "commits X, Y and Z"), or the token opening a list item
    under a line that ends with a commit word ("Commits:" followed by bullets, one blank line allowed). Any other hex
    token in free text (a content hash, a memory id, a commit of another repository) is not a claim this check can
    interpret, and is left out of the result."""
    out = set()
    for match in ID.finditer(body):
        before = body[max(0, match.start() - 600):match.start()]
        paragraph = PARAGRAPH.split(before)[-1]
        introduced = introduces(COMMIT_WORDS, paragraph)
        lines = before.split("\n")
        if not introduced and len(lines) > 1 and ITEM_START.fullmatch(lines[-1]):
            rest = lines[:-1]  # walk back over the list, and one blank line, to the line that introduces it
            while rest and (BULLET.match(rest[-1]) or (rest[-1][:1] in (" ", "\t") and rest[-1].strip())):
                rest.pop()
            if rest and not rest[-1].strip():
                rest.pop()
            introduced = bool(rest) and introduces(LABEL, rest[-1])
        if introduced:
            out.add(match.group(0).lower())
    return sorted(out)


def git(repo: Path, *args: str, check: bool = True, strip: bool = True) -> str:
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_") or k in ("GIT_SSH", "GIT_SSH_COMMAND")}
    env["GIT_TERMINAL_PROMPT"] = "0"
    done = subprocess.run(["git", "-C", str(repo), "-c", "core.quotepath=off", *args], capture_output=True, text=True,
                          encoding="utf-8",
                          errors="replace", env=env, timeout=120)
    if check and done.returncode:
        raise RuntimeError(f"git {args[0]}: {done.stderr.strip()[:300]}")
    if done.returncode:
        return ""
    return done.stdout.strip() if strip else done.stdout


def finding(level: str, claim: str, detail: str) -> dict:
    return {"level": level, "claim": claim, "detail": detail}


def split(value: str | None) -> list[str]:
    out = []
    for item in (value or "").split(","):
        item = item.strip().strip('"').replace("\\", "/")
        while item.startswith("./"):
            item = item[2:]
        if item:
            out.append(item)
    return out


def key(path: str) -> str:
    """File names compare without case on Windows, as the file system does."""
    return path.casefold() if os.name == "nt" else path


def changed_paths(repo: Path, rng: str) -> set[str]:
    """Both sides of every change in the range, renames included."""
    out = set()
    fields = git(repo, "diff", "--name-status", "-z", "--find-renames", rng, strip=False).split("\0")
    i = 0
    while i < len(fields):
        status = fields[i]
        if not status:
            i += 1
            continue
        count = 2 if status[:1] in ("R", "C") else 1
        out.update(f for f in fields[i + 1:i + 1 + count] if f)
        i += 1 + count
    # files touched by a commit in the range but back to their old state, or renamed away, by its end
    out.update(f for f in git(repo, "log", "--name-only", "-z", "--format=", "--no-renames", rng,
                               strip=False).replace("\n", "\0").split("\0") if f)
    return out


def uncommitted(repo: Path) -> set[str]:
    out, fields = set(), git(repo, "status", "--porcelain=v1", "-z", "--untracked-files=all", strip=False).split("\0")
    i = 0
    while i < len(fields):
        entry = fields[i]
        if len(entry) > 3:
            out.add(entry[3:])
            if entry[:1] in ("R", "C"):
                out.add(fields[i + 1])
                i += 1
        i += 1
    return out


def commit_exists(repo: Path, sha: str) -> str:
    return git(repo, "rev-parse", "--verify", "--quiet", f"{sha}^{{commit}}", check=False)


def guard_events(repo: Path, since: str, session: str | None) -> list[dict]:
    home = Path(os.environ.get("AIEWS_HOME") or Path.home() / ".aiews") / "guard"
    root = os.path.normcase(os.path.normpath(str(repo.resolve())))
    out = []
    for name in ("events.log.1", "events.log"):
        path = home / name
        if not path.is_file() or path.is_symlink():
            continue
        for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
            try:
                event = json.loads(line)
            except ValueError:
                continue
            raw = str(event.get("cwd") or "")
            try:
                raw = str(Path(raw).resolve()) if raw else raw  # one spelling for 8.3 short names and links
            except OSError:
                pass
            cwd = os.path.normcase(os.path.normpath(raw))
            inside = cwd == root or cwd.startswith(root + os.sep)
            if (event.get("kind") in ("deny", "exposure") and inside and str(event.get("at", ""))[:19] >= since
                    and (not session or event.get("session") == session[:80])):
                out.append(event)
    return out


def records(output: str) -> list[list[str]]:
    """Git's lines split on LF only and fields on TAB only: a ref name may hold U+2028 and other characters that
    str.splitlines() treats as line breaks, but never a control character."""
    return [line.split("\t") for line in output.split("\n") if line]


def exact_ref(repo: Path, refname: str) -> str:
    """The commit of the ref named exactly REFNAME (case-sensitive), by enumeration, never by Git's lookup rules: a
    lookup of refs/heads/X also finds refs/tags/refs/heads/X, and a case-insensitive file system finds a case variant."""
    listing = git(repo, "for-each-ref", "--format=%(objectname)%09%(refname)", refname, check=False, strip=False)
    oid = next((f[0] for f in records(listing) if len(f) == 2 and f[1] == refname), "")
    return commit_exists(repo, oid) if oid else ""


def resolve_branch(repo: Path, name: str, remote: str) -> tuple[str, str]:
    """The commit of the branch NAME and a note: exactly refs/heads/NAME, else refs/remotes/REMOTE/NAME.

    --branch is a branch name and nothing else: never a revision expression (HEAD, a tag, NAME^, NAME@{0}, a full
    ref), which stays with --head. A name is data: it reaches Git as one argv element and only inside a full ref name
    (refs/...), so Git cannot read it as an option. Read-only: no fetch, no branch is created.
    """
    valid = (name and name != "HEAD" and not name.startswith("-") and subprocess.run(
        ["git", "check-ref-format", f"refs/heads/{name}"], capture_output=True, timeout=60).returncode == 0)
    if not valid:
        raise RuntimeError(f"--branch {name!r} is not a branch name; give a revision with --head instead")
    sha = exact_ref(repo, f"refs/heads/{name}")
    if sha:
        return sha, ""
    tracking = f"refs/remotes/{remote}/{name}"
    sha = exact_ref(repo, tracking)
    if sha:
        return sha, f"branch {name} is not local: checked the remote-tracking ref {tracking} ({sha[:7]})"
    raise RuntimeError(f"branch {name} exists neither locally nor as {tracking}; fetch it first "
                       f"(git fetch {remote}) and run the check again")


def check(args) -> tuple[int, dict]:
    repo = Path(args.repo).resolve()
    findings: list[dict] = []
    note = ""
    if args.branch is not None:
        head, note = resolve_branch(repo, args.branch, args.remote)
    else:
        head = git(repo, "rev-parse", "--verify", f"{args.head or 'HEAD'}^{{commit}}")
    base = git(repo, "rev-parse", "--verify", f"{args.base}^{{commit}}")
    merge_base = git(repo, "merge-base", base, head)
    changed = changed_paths(repo, f"{merge_base}..{head}")
    worktree = set()
    if args.head is None and args.branch is None:  # checking the working copy: uncommitted changes count too
        worktree = uncommitted(repo)
    present = {key(p) for p in changed | worktree}
    in_range = set(git(repo, "rev-list", f"{merge_base}..{head}").splitlines())

    if args.files_file:
        args.files = ",".join(x for x in (args.files, Path(args.files_file).read_text(
            encoding="utf-8", errors="replace").replace("\r", "").replace("\n", ",")) if x)
    declared = split(args.files)
    for path in declared:
        if key(path) not in present:
            findings.append(finding("FAIL", f"file {path}", f"declared as changed, but unchanged in {base[:7]}..{head[:7]}"))
    if args.files is not None:
        named = {key(p) for p in declared}
        undeclared = sorted(p for p in changed | worktree if key(p) not in named)
        if undeclared:
            shown = ", ".join(undeclared[:15]) + (f" and {len(undeclared) - 15} more" if len(undeclared) > 15 else "")
            findings.append(finding("REVIEW", "files", f"{len(undeclared)} changed file(s) not declared: {shown}"))

    for sha in split(args.commits):
        full = commit_exists(repo, sha)
        if not full:
            findings.append(finding("FAIL", f"commit {sha}", "does not exist in this repository"))
        elif full not in in_range:
            findings.append(finding("FAIL", f"commit {sha}", f"exists but is not in {base[:7]}..{head[:7]}"))

    if args.pushed:
        if not args.branch:
            findings.append(finding("REVIEW", "pushed", "no --branch given, push not checkable"))
        else:
            listing = subprocess.run(["git", "-C", str(repo), "ls-remote", args.remote, f"refs/heads/{args.branch}"],
                                     capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=120)
            # ls-remote matches a pattern by its tail (refs/heads/x/refs/heads/NAME too): only the exact ref counts
            exact = f"refs/heads/{args.branch}"
            remote_sha = next((f[0] for f in records(listing.stdout) if len(f) == 2 and f[1] == exact), "")
            if listing.returncode:
                findings.append(finding("REVIEW", "pushed", f"the remote {args.remote} could not be read"))
            elif not remote_sha:
                findings.append(finding("FAIL", "pushed", f"{args.remote}/{args.branch} does not exist on the remote"))
            elif remote_sha != head:
                findings.append(finding("FAIL", "pushed",
                                        f"{args.remote}/{args.branch} is at {remote_sha[:7]}, not at {head[:7]}"))

    if args.clean:
        status = git(repo, "status", "--porcelain=v1", "--untracked-files=normal")
        if status:
            findings.append(finding("FAIL", "clean", f"{len(status.splitlines())} uncommitted or untracked path(s)"))

    if args.pr:
        try:
            done = subprocess.run(["gh", "pr", "view", str(args.pr), "--json",
                                   "headRefOid,headRefName,state,baseRefName,mergeCommit"],
                                  cwd=repo, capture_output=True, text=True, timeout=60)
            info = json.loads(done.stdout) if done.returncode == 0 else None
        except (OSError, ValueError, subprocess.TimeoutExpired):
            info = None
        if info is None:
            findings.append(finding("REVIEW", f"PR #{args.pr}", "could not be read with gh"))
        else:
            pr_head = str(info.get("headRefOid") or "")
            merged = str((info.get("mergeCommit") or {}).get("oid") or "")

            def inside(oid: str) -> bool:
                return bool(oid) and (oid == head or (bool(commit_exists(repo, oid)) and subprocess.run(
                    ["git", "-C", str(repo), "merge-base", "--is-ancestor", oid, head], capture_output=True,
                    timeout=60).returncode == 0))

            contained = inside(pr_head) or (info.get("state") == "MERGED" and inside(merged))
            if args.branch and info.get("headRefName") != args.branch:
                findings.append(finding("FAIL", f"PR #{args.pr}",
                                        f"its branch is {info.get('headRefName')}, not {args.branch}"))
            elif not contained:
                findings.append(finding("FAIL", f"PR #{args.pr}",
                                        f"its head {pr_head[:7]} ({info.get('state')}) is not in the checked {head[:7]}"))

    for command in args.test or []:
        flags = subprocess.CREATE_NEW_PROCESS_GROUP if os.name == "nt" else 0
        child = subprocess.Popen(command, cwd=repo, shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                                 creationflags=flags, start_new_session=os.name != "nt")
        try:
            code = child.wait(timeout=args.timeout)
        except subprocess.TimeoutExpired:
            if os.name == "nt":  # the shell and everything it started, by the PID this check launched
                subprocess.run(["taskkill", "/T", "/F", "/PID", str(child.pid)], capture_output=True, timeout=60)
            else:
                os.killpg(child.pid, 9)
            child.wait(timeout=60)
            code = "timeout"
        if code != 0:
            findings.append(finding("FAIL", f"test {command}", f"exit {code}"))

    body = args.body or ""
    if args.report:
        body += "\n" + Path(args.report).read_text(encoding="utf-8", errors="replace")
    for sha in prose_references(body):
        if not commit_exists(repo, sha):
            findings.append(finding("REVIEW", f"prose names {sha}", "the prose calls it a commit, but there is no such "
                                    "commit in this repository: inspect it, or pass it with --commits to check it as "
                                    "a claim"))

    if args.report or args.body is not None:
        if args.since:
            since = args.since[:19]
        else:
            import time
            since = time.strftime("%Y-%m-%dT%H:%M:%S", time.gmtime(int(git(repo, "show", "-s", "--format=%ct", merge_base))))
        events = guard_events(repo, since, args.session)
        if events and not GUARD_WORDS.search(body):
            rules = sorted({e.get("rule", "") for e in events})
            findings.append(finding("REVIEW", "guard", f"{len(events)} guard event(s) in this repository since "
                                                       f"{since} ({', '.join(rules)}) not mentioned in the report"))

    levels = {f["level"] for f in findings}
    verdict = "FAIL" if "FAIL" in levels else "REVIEW" if "REVIEW" in levels else "PASS"
    result = {"verdict": verdict, "repo": str(repo), "base": base, "head": head, "note": note,
              "changed_files": len(changed),
              "uncommitted_files": len(worktree), "commits_in_range": len(in_range), "findings": findings}
    return EXIT[verdict], result


def events_writer():
    """`aiews_events.py` from this file's own folder, loaded by its exact path (never found by module name on
    `sys.path`, never a module already loaded under that name). Raises when it is missing or not a regular file."""
    import importlib.util
    import stat
    source = Path(__file__).resolve().with_name("aiews_events.py")
    info = os.lstat(source)
    if not stat.S_ISREG(info.st_mode) or getattr(info, "st_file_attributes", 0) & 0x400:
        raise OSError("not a regular file")
    spec = importlib.util.spec_from_file_location("_aiews_events_v1", source)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = parser.add_subparsers(dest="command", required=True)
    c = sub.add_parser("check")
    c.add_argument("--repo", required=True)
    c.add_argument("--base", required=True)
    where = c.add_mutually_exclusive_group()
    where.add_argument("--head")
    where.add_argument("--branch")
    c.add_argument("--remote", default="origin")
    c.add_argument("--files")
    c.add_argument("--files-file")
    c.add_argument("--commits")
    c.add_argument("--pushed", action="store_true")
    c.add_argument("--clean", action="store_true")
    c.add_argument("--pr", type=int)
    c.add_argument("--test", action="append")
    c.add_argument("--timeout", type=float, default=900)
    c.add_argument("--body")
    c.add_argument("--report")
    c.add_argument("--session")
    c.add_argument("--since")
    c.add_argument("--json")
    args = parser.parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):  # a branch name the console code page cannot show must not crash the check
        sys.stdout.reconfigure(errors="backslashreplace")
    try:
        code, result = check(args)
    except (RuntimeError, OSError, subprocess.TimeoutExpired) as error:
        print(f"ERROR: {error}")
        return 2
    if result["note"]:
        print(f"NOTE: {result['note']}")
    print(f"{result['verdict']}: {result['head'][:7]} against {result['base'][:7]} "
          f"({result['changed_files']} files, {result['commits_in_range']} commits)")
    for f in result["findings"]:
        print(f"  {f['level']:6} {f['claim']}: {f['detail']}")
    if args.json:
        Path(args.json).write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8", newline="\n")
    try:  # the local event record (schema v1): the verdict and its counts only; never changes the result
        levels = [f["level"] for f in result["findings"]]
        events_writer().record("report.verdict", "cli", verdict=result["verdict"], fail=levels.count("FAIL"),
                            review=levels.count("REVIEW"))
    except Exception:
        pass
    return code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

"""Explicitly install a pre-receive hook in a lab's bare repository."""

import shlex
import stat
import sys
from pathlib import Path

from .gitio import OID, GitError, Repository, ref_key
from .integrate import branch_ref, update_problem
from .verify import EXIT, check


def install_hook(repo, protect, python):
    if (
        repo.git("rev-parse", "--is-bare-repository").stdout.strip() != b"true"
        or Path(repo.git("rev-parse", "--absolute-git-dir").stdout.decode("utf-8").strip()).resolve() != repo.root
    ):
        raise GitError("--bare must name the root of a lab bare repository")
    ref = branch_ref(repo, protect)
    custom = repo.git("config", "--local", "--get-all", "core.hooksPath", check=False)
    if custom.returncode != 1:
        raise GitError("the lab repository has a custom or unreadable core.hooksPath")
    python = Path(python or sys.executable).resolve()
    cli = Path(__file__).resolve().with_name("__main__.py")
    args = [python.as_posix(), "-I", "-S", "-B", cli.as_posix(),
            "_pre-receive", "--bare", ".", "--protect", ref]
    command = " ".join(shlex.quote(arg) for arg in args)
    script = (
        "#!/bin/sh\n"
        f"if [ -x {shlex.quote(python.as_posix())} ]; then\n"
        f"    exec {command}\n"
        "fi\n"
        "export LC_ALL=C\n"
        f"protected={shlex.quote(ref)}\n"
        f"protected_key={shlex.quote(ref_key(ref))}\n"
        "while IFS=' ' read -r old new ref; do\n"
        '    case "$ref:$protected" in\n'
        "        *[!a-zA-Z0-9_./:-]*|*./*) ;;\n"
        "        *)\n"
        '            key=$(printf "%s" "$ref" | tr A-Z a-z) || exit 2\n'
        '            status=0\n'
        '            git symbolic-ref -q "$ref" >/dev/null 2>&1 || status=$?\n'
        '            if [ "$key" != "$protected_key" ] && [ ! "$ref" -ef "$protected" ] &&\n'
        '                [ "$status" = 1 ]; then\n'
        "                continue\n"
        "            fi ;;\n"
        "    esac\n"
        "    echo 'AIEWS Evidence Loop FAIL: verifier Python unavailable' >&2\n"
        "    exit 2\n"
        "done\n"
        "exit 0\n"
    )
    hook = repo.root / "hooks" / "pre-receive"
    hook.parent.mkdir(exist_ok=True)
    with hook.open("x", encoding="utf-8", newline="\n") as stream:
        stream.write(script)
    hook.chmod(hook.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
    return hook


def pre_receive(repo, protected, updates):
    for line in updates:
        old, new, ref = line.rstrip("\r\n").split(" ")
        if repo.ref_alias(ref, protected):
            print(f"AIEWS Evidence Loop FAIL: noncanonical ref {ref} aliases {protected}", file=sys.stderr)
            return 1
        if ref != protected:
            continue
        if not OID.fullmatch(old) or not OID.fullmatch(new):
            raise GitError("invalid protected ref update")
        if not new.strip("0"):
            print(f"AIEWS Evidence Loop FAIL: deletion of {ref} refused", file=sys.stderr)
            return 1
        if not old.strip("0"):
            print(f"AIEWS Evidence Loop FAIL: {ref} requires a trusted base and fast-forward",
                  file=sys.stderr)
            return 1
        if problem := update_problem(repo, old, old, new, ref):
            print(f"AIEWS Evidence Loop {problem['level']}: {ref}: {problem['detail']}", file=sys.stderr)
            return EXIT[problem["level"]]
        code, result = check(repo, old, new)
        if (code == 0) != (result["verdict"] == "PASS"):
            raise GitError("verifier verdict and exit status disagree")
        print(f"AIEWS Evidence Loop {result['verdict']}: {ref} {old} -> {new}", file=sys.stderr)
        for finding in result["findings"]:
            print(f"  {finding['id']}: {finding['detail']}", file=sys.stderr)
        if code != 0:
            return code
    return 0

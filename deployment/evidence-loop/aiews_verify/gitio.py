"""Read raw Git objects and materialize regular files without checkout filters."""

import io
import os
import re
import subprocess
from pathlib import Path
from unicodedata import normalize

OID = re.compile(r"(?:[0-9a-f]{40}|[0-9a-f]{64})\Z")
WINDOWS_DEVICES = {"CON", "PRN", "AUX", "NUL", "CONIN$", "CONOUT$"} | {
    f"{kind}{digit}" for kind in ("COM", "LPT") for digit in "123456789¹²³"
}
GIT_CONTEXT = (
    "GIT_DIR", "GIT_COMMON_DIR", "GIT_WORK_TREE", "GIT_INDEX_FILE", "GIT_PREFIX",
    "GIT_OBJECT_DIRECTORY", "GIT_ALTERNATE_OBJECT_DIRECTORIES", "GIT_QUARANTINE_PATH",
    "GIT_NAMESPACE", "GIT_REPLACE_REF_BASE", "GIT_CONFIG", "GIT_CONFIG_COUNT",
    "GIT_CONFIG_PARAMETERS", "GIT_CONFIG_SYSTEM", "GIT_ATTR_SOURCE",
)


class GitError(RuntimeError):
    pass


def ref_key(ref):
    canonical = normalize("NFC", ref).upper().casefold()
    return "/".join(part.rstrip(" .") for part in canonical.split("/"))


def git_env(quarantine=False):
    env = os.environ.copy()
    keep = {"GIT_OBJECT_DIRECTORY", "GIT_ALTERNATE_OBJECT_DIRECTORIES", "GIT_QUARANTINE_PATH"}
    for name in GIT_CONTEXT:
        if not quarantine or name not in keep:
            env.pop(name, None)
    env.update(GIT_NO_REPLACE_OBJECTS="1", GIT_GRAFT_FILE=os.devnull, GIT_CONFIG_NOSYSTEM="1",
               GIT_CONFIG_GLOBAL=os.devnull, GIT_TERMINAL_PROMPT="0")
    return env


def git(where, *args, data=None, check=True, env=None):
    result = subprocess.run(
        ["git", "-C", str(where), "-c", "core.fsmonitor=false",
         "-c", f"core.hooksPath={Path(__file__).resolve()}", *args],
        input=data, capture_output=True, env=env or git_env(), timeout=60,
    )
    if check and result.returncode:
        detail = result.stderr.decode("utf-8", errors="replace").strip()
        raise GitError(f"git {args[0]} exited {result.returncode}: {detail[:400]}")
    return result


class Repository:
    def __init__(self, root, quarantine=False):
        self.root = Path(root).resolve()
        self.env = git_env(quarantine)

    def git(self, *args, **kwargs):
        return git(self.root, *args, env=self.env, **kwargs)

    def resolve(self, ref):
        sha = self.git("rev-parse", "--verify", "--end-of-options", f"{ref}^{{commit}}")
        oid = sha.stdout.decode("ascii").strip()
        if not OID.fullmatch(oid):
            raise GitError("Git did not resolve a full commit SHA")
        return oid

    def is_ancestor(self, old, new):
        result = self.git("merge-base", "--is-ancestor", old, new, check=False)
        if result.returncode not in (0, 1):
            raise GitError(f"git merge-base exited {result.returncode}")
        return result.returncode == 0

    def ref_alias(self, ref, canonical):
        if ref_key(ref) == ref_key(canonical):
            return ref != canonical
        if ref == canonical:
            return False
        symbolic = self.git("symbolic-ref", "-q", ref, check=False)
        if symbolic.returncode == 0:
            return ref_key(symbolic.stdout.decode("utf-8").strip()) == ref_key(canonical)
        if symbolic.returncode != 1:
            raise GitError("could not determine symbolic ref identity")
        directory = Path(self.git("rev-parse", "--path-format=absolute", "--git-common-dir")
                         .stdout.decode("utf-8").rstrip("\r\n"))
        try:
            return (directory / ref).samefile(directory / canonical)
        except FileNotFoundError:
            return False

    def tree(self, oid):
        entries = {}
        listing = self.git("ls-tree", "-r", "-z", "--full-tree", oid).stdout
        for row in listing.split(b"\0")[:-1]:
            meta, raw_path = row.split(b"\t", 1)
            mode, kind, blob = meta.split()
            if kind != b"blob" or mode not in (b"100644", b"100755"):
                raise GitError("only regular Git files are supported in the fixture tree")
            entries[raw_path.decode("utf-8")] = blob
        validate_paths(entries)
        if not entries:
            return {}
        objects = sorted(set(entries.values()))
        stream = io.BytesIO(self.git("cat-file", "--batch", data=b"\n".join(objects) + b"\n").stdout)
        blobs = {}
        for expected in objects:
            fields = stream.readline().split()
            if len(fields) != 3 or fields[:2] != [expected, b"blob"]:
                raise GitError("could not read a tree blob")
            size = int(fields[2])
            contents = stream.read(size)
            if len(contents) != size or stream.read(1) != b"\n":
                raise GitError("incomplete Git blob")
            blobs[expected] = contents
        return {path: blobs[blob] for path, blob in entries.items()}


def validate_paths(paths):
    """Reject path segments with aliases or special meaning on Windows/POSIX."""
    seen = {}
    for path in paths:
        parts = path.split("/")
        for length, part in enumerate(parts, start=1):
            if (
                part in ("", ".", "..") or part.lower() == ".git"
                or part.endswith((" ", ".")) or part.split(".", 1)[0].rstrip(" ").upper() in WINDOWS_DEVICES
                or any(ord(ch) < 32 or ch in '\\:<>|?*"~' for ch in part)
            ):
                raise GitError(f"unsupported fixture path {path!r}")
            spelling = "/".join(parts[:length])
            key = spelling.casefold()
            entry = (spelling, length == len(parts))
            if seen.setdefault(key, entry) != entry:
                raise GitError(f"fixture path collision at {spelling!r}")


def materialize(tree, dest):
    validate_paths(tree)
    dest.mkdir()
    for rel, data in tree.items():
        path = dest / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)

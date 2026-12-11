"""Check the context pointer and plan closure fields on files changed since the PR base.

Use --base to compare against a ref other than origin/main. A missing base or one at HEAD checks only the pointer.
"""

import argparse
import importlib.util
import subprocess
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parents[1]
PLANS = PurePosixPath("project/plans")

spec = importlib.util.spec_from_file_location(
    "aiews_continuity", ROOT / "deployment/continuity/aiews-continuity/hooks/aiews_continuity.py"
)
continuity = importlib.util.module_from_spec(spec)
spec.loader.exec_module(continuity)


def read_control(root: Path, relative: PurePosixPath) -> str:
    """Read a regular project file without following links, including in parent directories."""
    for parent in reversed(relative.parents[:-1]):
        if not continuity.plain(root / parent, f"{parent}/", "dir"):
            raise ValueError(f"{parent}/ is missing or not a directory")
    path = root / relative
    if not continuity.plain(path, str(relative), "file"):
        raise ValueError(f"{relative} is missing or not a regular file")
    try:
        return path.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeError) as error:
        raise ValueError(f"could not read {relative} as UTF-8") from error


def plan_pointer(root: Path) -> PurePosixPath | None:
    context = read_control(root, PurePosixPath("project/context.md"))
    pointers = [
        line.removeprefix("active_plan:").strip().strip("`")
        for line in continuity.outside_code(context).splitlines()
        if line.startswith("active_plan:")
    ]
    if len(pointers) != 1:
        raise ValueError(f"project/context.md has {len(pointers)} active_plan lines; expected exactly one")
    if pointers[0].lower() == "none":
        return None
    path = PurePosixPath(pointers[0].replace("\\", "/"))
    if path.is_absolute() or PLANS not in path.parents or ".." in path.parts or ":" in path.as_posix():
        raise ValueError("active_plan must name a file inside project/plans/")
    return path


def git(root: Path, *args: str, check: bool = True) -> subprocess.CompletedProcess:
    return subprocess.run(["git", *args], cwd=root, capture_output=True, check=check)


def changed_plans(root: Path, base: str) -> set[PurePosixPath]:
    candidate = git(root, "rev-parse", "-q", "--verify", "--end-of-options", f"{base}^{{commit}}", check=False)
    if candidate.returncode == 1:
        return set()
    candidate.check_returncode()
    head = git(root, "rev-parse", "--verify", "HEAD").stdout.strip()
    commit = candidate.stdout.strip()
    if commit == head:
        return set()
    diff = git(
        root, "diff", "--name-only", "-z", "--no-renames", "--diff-filter=AMT",
        f"{commit.decode('ascii')}...HEAD", "--", str(PLANS),
    )
    paths = {PurePosixPath(name) for name in diff.stdout.decode("utf-8").split("\0") if name}
    return {
        path for path in paths
        if path.suffix.lower() == ".md" and "archive" not in {part.lower() for part in path.parts[2:-1]}
    }


def verify(root: Path, base: str) -> list[str]:
    active = plan_pointer(root)
    changed = changed_plans(root, base)
    plans = changed | ({active} if active else set())
    findings = []
    for path in sorted(plans):
        plan = continuity.parse_plan(read_control(root, path))
        if path == active and plan["status"] != "active":
            findings.append(f"active_plan points to {path}; expected status: active")
        if path in changed:
            if plan["status"] is None:
                findings.append(f"{path} needs one status: active or status: completed line")
            if plan["commits"] is None:
                findings.append(f"{path} needs one commits: authorized or commits: not authorized line")
            if plan["status"] == "completed" and plan["open"]:
                findings.append(f"{path} is completed and still has an open - [ ] step")
    return findings


def main(argv: list[str] | None = None, *, root: Path = ROOT) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--base", default="origin/main", metavar="REF", help="base ref (default: origin/main)")
    options = parser.parse_args(argv)
    try:
        findings = verify(root, options.base)
    except (continuity.Refused, ValueError) as error:
        findings = [str(error)]
    except subprocess.CalledProcessError as error:
        findings = [f"git {error.cmd[1]} exited {error.returncode}"]
    except OSError:
        findings = ["could not access project control files or run Git"]
    for finding in findings:
        print(f"FAIL: {finding}")
    if not findings:
        print("PASS: active_plan and changed plans are consistent")
    return int(bool(findings))


if __name__ == "__main__":
    raise SystemExit(main())

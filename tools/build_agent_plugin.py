"""Build the portable AI Work System skills-only package from an explicit allowlist."""

from __future__ import annotations

import shutil
import sys
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"
PACKAGE = DIST / "ai-work-system"
ARCHIVE = DIST / "ai-work-system.zip"
MANIFEST = ROOT / "distribution" / "agent-plugin" / "plugin.json"
SKILLS = (
    "ai-work-system-orchestrator",
    "model-development",
    "semantic-data-dictionary",
    "presentation-design",
)
FORBIDDEN_PATH_MARKERS = (
    "/project/",
    "/.git/",
    "secret",
    "environment_adapter",
    "/deployment/",
    "exampleco",
    "oracle",
    "semantic_data_dictionary_protocol.md",
)


def fail(message: str) -> None:
    print(f"FAIL: {message}")
    raise SystemExit(1)


def normalized(path: Path) -> str:
    return f"/{path.as_posix().lower().strip('/')}/"


def check_allowed_path(path: Path) -> None:
    path_text = normalized(path)
    if any(marker in path_text for marker in FORBIDDEN_PATH_MARKERS):
        fail(f"forbidden package input: {path.as_posix()}")


def source_files() -> list[tuple[Path, Path]]:
    if not MANIFEST.is_file():
        fail("missing portable plugin manifest")
    planned = [(MANIFEST, Path("plugin.json"))]
    for skill_name in SKILLS:
        source_root = ROOT / "skills" / skill_name
        if not source_root.is_dir():
            fail(f"missing allowed Skill source: {source_root.relative_to(ROOT)}")
        if source_root.is_symlink():
            fail(f"symlinked Skill source is not allowed: {source_root.relative_to(ROOT)}")
        for source in sorted(source_root.rglob("*")):
            if source.is_symlink():
                fail(f"symlink is not allowed in package input: {source.relative_to(ROOT)}")
            if source.is_file():
                planned.append((source, Path("skills") / skill_name / source.relative_to(source_root)))
    for source, destination in planned:
        check_allowed_path(source.relative_to(ROOT))
        check_allowed_path(destination)
    return planned


def expected_paths(planned: list[tuple[Path, Path]]) -> set[Path]:
    return {destination for _, destination in planned}


def verify_package(package: Path, expected: set[Path]) -> None:
    actual = {path.relative_to(package) for path in package.rglob("*") if path.is_file()}
    if actual != expected:
        missing = sorted(path.as_posix() for path in expected - actual)
        extra = sorted(path.as_posix() for path in actual - expected)
        fail(f"package allowlist mismatch; missing={missing}, extra={extra}")
    for path in actual:
        check_allowed_path(path)


def write_deterministic_zip(package: Path) -> None:
    with zipfile.ZipFile(ARCHIVE, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        # Sort by POSIX path string: native Path ordering differs on Windows and changes ZIP bytes.
        members = sorted(path.relative_to(package).as_posix() for path in package.rglob("*") if path.is_file())
        for relative in members:
            entry = zipfile.ZipInfo(f"ai-work-system/{relative}", date_time=(1980, 1, 1, 0, 0, 0))
            entry.compress_type = zipfile.ZIP_DEFLATED
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            archive.writestr(entry, (package / relative).read_bytes(), compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)


def main() -> None:
    planned = source_files()
    expected = expected_paths(planned)
    temporary = DIST / ".ai-work-system.tmp"
    if temporary.exists():
        shutil.rmtree(temporary)
    temporary.mkdir(parents=True)
    try:
        for source, destination in planned:
            target = temporary / destination
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, target)
        verify_package(temporary, expected)
        if PACKAGE.exists():
            shutil.rmtree(PACKAGE)
        if ARCHIVE.exists():
            ARCHIVE.unlink()
        temporary.replace(PACKAGE)
        write_deterministic_zip(PACKAGE)
        verify_package(PACKAGE, expected)
    except Exception:
        if temporary.exists():
            shutil.rmtree(temporary)
        raise
    print(f"PASS: built {PACKAGE.relative_to(ROOT)} with {len(expected)} files")


if __name__ == "__main__":
    main()

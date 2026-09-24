"""Build the standalone Orchestrator Skill from an explicit allowlist."""

from __future__ import annotations

import hashlib
import shutil
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SKILL_ROOT = ROOT / "skills" / "ai-work-system-orchestrator"
DIST_ROOT = ROOT / "dist" / "standalone"
ARCHIVE = DIST_ROOT / "ai-work-system-orchestrator.zip"
PACKAGE_ROOT = "ai-work-system-orchestrator"
FILES = (
    Path("SKILL.md"),
    Path("references/development-and-model-work.md"),
    Path("references/operating-principles.md"),
    Path("references/planning-and-continuity.md"),
    Path("references/worker-routing.md"),
)


def fail(message: str) -> None:
    print(f"FAIL: {message}")
    raise SystemExit(1)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def source_files() -> list[tuple[Path, Path]]:
    planned = [(SKILL_ROOT / relative, relative) for relative in FILES]
    for source, _ in planned:
        if not source.is_file() or source.is_symlink():
            fail(f"missing or symlinked allowlisted source: {source.relative_to(ROOT)}")
    return planned


def expected_members() -> set[str]:
    return {f"{PACKAGE_ROOT}/{relative.as_posix()}" for relative in FILES}


def write_deterministic_zip(archive_path: Path, planned: list[tuple[Path, Path]]) -> None:
    with zipfile.ZipFile(archive_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for source, relative in planned:
            entry = zipfile.ZipInfo(f"{PACKAGE_ROOT}/{relative.as_posix()}", date_time=(1980, 1, 1, 0, 0, 0))
            entry.compress_type = zipfile.ZIP_DEFLATED
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            archive.writestr(entry, source.read_bytes(), compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)


def verify_archive(archive_path: Path) -> None:
    expected = expected_members()
    with zipfile.ZipFile(archive_path) as archive:
        infos = archive.infolist()
        members = [info.filename for info in infos]
        if len(members) != len(set(members)):
            fail("ZIP must not contain duplicate members")
        if set(members) != expected:
            missing = sorted(expected - set(members))
            extra = sorted(set(members) - expected)
            fail(f"ZIP allowlist mismatch; missing={missing}, extra={extra}")
        if any(info.is_dir() for info in infos):
            fail("ZIP must not contain explicit directory entries")
        if {member.split("/", 1)[0] for member in members} != {PACKAGE_ROOT}:
            fail("ZIP must have exactly one Skill root")


def main() -> None:
    planned = source_files()
    temporary = DIST_ROOT / ".ai-work-system-orchestrator.tmp"
    if temporary.exists():
        shutil.rmtree(temporary)
    temporary.mkdir(parents=True)
    try:
        staged_archive = temporary / ARCHIVE.name
        write_deterministic_zip(staged_archive, planned)
        verify_archive(staged_archive)
        if ARCHIVE.exists():
            ARCHIVE.unlink()
        staged_archive.replace(ARCHIVE)
        verify_archive(ARCHIVE)
    finally:
        if temporary.exists():
            shutil.rmtree(temporary)
    print(f"PASS: built {ARCHIVE.relative_to(ROOT)} with {len(FILES)} files; zip={sha256(ARCHIVE)}")


if __name__ == "__main__":
    main()

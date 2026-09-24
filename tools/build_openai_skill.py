"""Build the OpenAI deployment overlay from an explicit, portable-safe allowlist."""

from __future__ import annotations

import hashlib
import shutil
import struct
import sys
import zlib
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SKILL_ROOT = ROOT / "skills" / "ai-work-system-orchestrator"
OVERLAY_ROOT = ROOT / "distribution" / "openai" / "ai-work-system-orchestrator"
LOGO_SOURCE = ROOT / "assets" / "logo.png"
DIST_ROOT = ROOT / "dist" / "openai"
PACKAGE = DIST_ROOT / "ai-work-system-orchestrator"
ARCHIVE = DIST_ROOT / "ai-work-system-orchestrator.zip"
PACKAGE_ROOT = "ai-work-system-orchestrator"
MAX_LOGO_BYTES = 5 * 1024 * 1024
MIN_DIMENSION = 48
MAX_DIMENSION = 4096

SKILL_FILES = (
    Path("SKILL.md"),
    Path("references/development-and-model-work.md"),
    Path("references/operating-principles.md"),
    Path("references/planning-and-continuity.md"),
    Path("references/worker-routing.md"),
)
OVERLAY_FILES = (Path("agents/openai.yaml"),)
EXPECTED_OPENAI_YAML = {
    "display_name": "Orchestrator Prime",
    "short_description": "AI Work System conversational orchestrator",
    "icon_small": "./assets/logo.png",
    "icon_large": "./assets/logo.png",
}


def fail(message: str) -> None:
    print(f"FAIL: {message}")
    raise SystemExit(1)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def validate_png(path: Path) -> tuple[int, int, int, str]:
    """Validate PNG container structure plus the OpenAI branding constraints."""
    if not path.is_file() or path.is_symlink():
        fail(f"logo source must be a regular file: {path.relative_to(ROOT)}")
    data = path.read_bytes()
    if len(data) > MAX_LOGO_BYTES:
        fail(f"logo exceeds {MAX_LOGO_BYTES} bytes: {len(data)}")
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        fail("logo is not a PNG: invalid signature")

    position = 8
    chunk_index = 0
    width = height = None
    saw_iend = False
    while position < len(data):
        if len(data) - position < 12:
            fail("logo PNG has a truncated chunk")
        length = struct.unpack(">I", data[position : position + 4])[0]
        chunk_type = data[position + 4 : position + 8]
        chunk_end = position + 12 + length
        if chunk_end > len(data):
            fail("logo PNG has a truncated chunk payload")
        payload = data[position + 8 : position + 8 + length]
        expected_crc = struct.unpack(">I", data[position + 8 + length : chunk_end])[0]
        actual_crc = zlib.crc32(chunk_type + payload) & 0xFFFFFFFF
        if actual_crc != expected_crc:
            fail(f"logo PNG has an invalid CRC in {chunk_type.decode('ascii', 'replace')}")
        if chunk_index == 0:
            if chunk_type != b"IHDR" or length != 13:
                fail("logo PNG must start with a 13-byte IHDR chunk")
            width, height = struct.unpack(">II", payload[:8])
        if chunk_type == b"IEND":
            if length != 0 or chunk_end != len(data):
                fail("logo PNG has an invalid IEND chunk")
            saw_iend = True
            break
        position = chunk_end
        chunk_index += 1

    if not saw_iend or width is None or height is None:
        fail("logo PNG is missing required image chunks")
    if width != height:
        fail(f"logo must be square: {width}x{height}")
    if not MIN_DIMENSION <= width <= MAX_DIMENSION:
        fail(f"logo width must be between {MIN_DIMENSION} and {MAX_DIMENSION}: {width}")
    if not MIN_DIMENSION <= height <= MAX_DIMENSION:
        fail(f"logo height must be between {MIN_DIMENSION} and {MAX_DIMENSION}: {height}")
    return width, height, len(data), sha256(path)


def parse_openai_yaml(path: Path) -> dict[str, str]:
    """Parse the deliberately narrow YAML shape used by this first overlay."""
    if not path.is_file() or path.is_symlink():
        fail(f"OpenAI metadata must be a regular file: {path.relative_to(ROOT)}")
    lines = path.read_text(encoding="utf-8").splitlines()
    if not lines or lines[0] != "interface:":
        fail("openai.yaml must start with interface:")
    values: dict[str, str] = {}
    for line in lines[1:]:
        if not line.startswith("  ") or ": " not in line:
            fail("openai.yaml has an unsupported YAML shape")
        key, raw_value = line[2:].split(": ", 1)
        if key in values or len(raw_value) < 2 or raw_value[0] != raw_value[-1] or raw_value[0] not in {'"', "'"}:
            fail("openai.yaml requires unique quoted interface values")
        values[key] = raw_value[1:-1]
    if values != EXPECTED_OPENAI_YAML:
        fail("openai.yaml must contain only the approved interface metadata")
    return values


def source_files() -> list[tuple[Path, Path]]:
    planned: list[tuple[Path, Path]] = []
    for relative in SKILL_FILES:
        planned.append((SKILL_ROOT / relative, relative))
    for relative in OVERLAY_FILES:
        planned.append((OVERLAY_ROOT / relative, relative))
    planned.append((LOGO_SOURCE, Path("assets/logo.png")))
    for source, _ in planned:
        if not source.is_file() or source.is_symlink():
            fail(f"missing or symlinked allowlisted source: {source.relative_to(ROOT)}")
    return planned


def verify_package(package: Path, expected: set[Path], source_logo_hash: str) -> None:
    actual = {path.relative_to(package) for path in package.rglob("*") if path.is_file()}
    if actual != expected:
        missing = sorted(path.as_posix() for path in expected - actual)
        extra = sorted(path.as_posix() for path in actual - expected)
        fail(f"package allowlist mismatch; missing={missing}, extra={extra}")
    validate_png(package / "assets/logo.png")
    if sha256(package / "assets/logo.png") != source_logo_hash:
        fail("packaged logo is not byte-for-byte identical to assets/logo.png")
    parse_openai_yaml(package / "agents/openai.yaml")


def write_deterministic_zip(package: Path) -> None:
    with zipfile.ZipFile(ARCHIVE, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for file_path in sorted(path for path in package.rglob("*") if path.is_file()):
            relative = file_path.relative_to(package).as_posix()
            entry = zipfile.ZipInfo(f"{PACKAGE_ROOT}/{relative}", date_time=(1980, 1, 1, 0, 0, 0))
            entry.compress_type = zipfile.ZIP_DEFLATED
            entry.external_attr = 0o100644 << 16
            archive.writestr(entry, file_path.read_bytes(), compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)


def verify_archive(expected: set[Path], source_logo_hash: str) -> None:
    expected_members = {f"{PACKAGE_ROOT}/{path.as_posix()}" for path in expected}
    with zipfile.ZipFile(ARCHIVE) as archive:
        actual_members = set(archive.namelist())
        if actual_members != expected_members:
            missing = sorted(expected_members - actual_members)
            extra = sorted(actual_members - expected_members)
            fail(f"ZIP allowlist mismatch; missing={missing}, extra={extra}")
        if any(info.is_dir() for info in archive.infolist()):
            fail("ZIP must not contain explicit directory entries")
        if hashlib.sha256(archive.read(f"{PACKAGE_ROOT}/assets/logo.png")).hexdigest() != source_logo_hash:
            fail("ZIP logo is not byte-for-byte identical to assets/logo.png")


def main() -> None:
    width, height, size, logo_hash = validate_png(LOGO_SOURCE)
    parse_openai_yaml(OVERLAY_ROOT / "agents/openai.yaml")
    planned = source_files()
    expected = {destination for _, destination in planned}
    temporary = DIST_ROOT / ".ai-work-system-orchestrator.tmp"
    if temporary.exists():
        shutil.rmtree(temporary)
    temporary.mkdir(parents=True)
    try:
        for source, destination in planned:
            target = temporary / destination
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, target)
        verify_package(temporary, expected, logo_hash)
        if PACKAGE.exists():
            shutil.rmtree(PACKAGE)
        if ARCHIVE.exists():
            ARCHIVE.unlink()
        temporary.replace(PACKAGE)
        write_deterministic_zip(PACKAGE)
        verify_package(PACKAGE, expected, logo_hash)
        verify_archive(expected, logo_hash)
    except Exception:
        if temporary.exists():
            shutil.rmtree(temporary)
        raise
    print(
        f"PASS: built {PACKAGE.relative_to(ROOT)} and {ARCHIVE.relative_to(ROOT)} "
        f"with {len(expected)} files; logo={width}x{height}, {size} bytes, sha256={logo_hash}"
    )


if __name__ == "__main__":
    main()

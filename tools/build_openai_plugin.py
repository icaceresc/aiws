"""Build the OpenAI AI Work System plugin from an explicit positive allowlist."""

from __future__ import annotations

import hashlib
import json
import re
import shutil
import struct
import zlib
import zipfile
from pathlib import Path

import build_continuity_plugin

ROOT = Path(__file__).resolve().parents[1]
PORTABLE_MANIFEST = ROOT / "distribution" / "plugin.json"
LOGO_SOURCE = ROOT / "assets" / "logo.png"
SKILL_NAMES = (
    "aiws-orchestration",
    "data-science",
    "data-dictionary",
    "presentation-design",
    "data-analysis",
    "data-engineering",
    "skill-engineering",
    "aiws-development",
    "aiws-infrastructure",
    "aiws-cybersecurity",
)
DIST_ROOT = ROOT / "dist" / "openai"
PACKAGE = DIST_ROOT / "ai-work-system"
ARCHIVE = DIST_ROOT / "ai-work-system.zip"
PACKAGE_ROOT = "ai-work-system"

MAX_LOGO_BYTES = 5 * 1024 * 1024
MIN_DIMENSION = 48
MAX_DIMENSION = 4096
LOGO_DESTINATION = Path("assets/logo.png")

# The canonical medallion serves as both composerIcon and logo on light and dark themes.
# Brand colors are exact banner pixels: #CF02C0 at (1044, 2), #F500FB at (835, 6).
# Their sRGB contrast is 4.75:1 against white and 4.81:1 against #212121, respectively.
OPENAI_INTERFACE = {
    "displayName": "A.I.W.S.",
    "shortDescription": "Verifiable technical workflows",
    "developerName": "A.I.W.S.",
    "composerIcon": "./assets/logo.png",
    "logo": "./assets/logo.png",
    "brandColor": "#CF02C0",
    "brandColorDark": "#F500FB",
}
FORBIDDEN_PATH_MARKERS = (
    "/project/",
    "/.git/",
    "/evals/",
    "/orchestrator/",
    "/worker/",
    "/secrets/",
    "/deployment/",
    "/legacy/",
)


def fail(message: str) -> None:
    print(f"FAIL: {message}")
    raise SystemExit(1)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def normalized(path: Path) -> str:
    return f"/{path.as_posix().lower().strip('/')}/"


def check_allowed_path(path: Path) -> None:
    path_text = normalized(path)
    if any(marker in path_text for marker in FORBIDDEN_PATH_MARKERS):
        fail(f"forbidden package path: {path.as_posix()}")


def require_regular_file(path: Path, label: str) -> None:
    if not path.is_file() or path.is_symlink():
        fail(f"{label} must be a regular file: {path.relative_to(ROOT)}")


def validate_png(path: Path) -> tuple[int, int, int, str]:
    """Validate the canonical PNG with the established OpenAI logo restrictions."""
    require_regular_file(path, "logo")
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
            name = chunk_type.decode("ascii", "replace")
            fail(f"logo PNG has an invalid CRC in {name}")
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


def load_portable_manifest() -> dict[str, object]:
    require_regular_file(PORTABLE_MANIFEST, "portable manifest")
    try:
        manifest = json.loads(PORTABLE_MANIFEST.read_text(encoding="utf-8"))
    except json.JSONDecodeError as error:
        fail(f"portable manifest is not valid JSON: {error}")
    if not isinstance(manifest, dict):
        fail("portable manifest must be a JSON object")
    if manifest.get("$schema") != "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json":
        fail("portable manifest must declare the Agent Plugins schema")
    if manifest.get("name") != PACKAGE_ROOT:
        fail(f"portable manifest name must be {PACKAGE_ROOT}")
    if "extensions" in manifest:
        fail("portable manifest must remain free of deployment extensions")
    author = manifest.get("author")
    if not isinstance(author, dict) or author.get("name") != OPENAI_INTERFACE["developerName"]:
        fail("developerName requires matching portable author evidence")
    return manifest


def openai_manifest(portable_manifest: dict[str, object]) -> bytes:
    manifest = dict(portable_manifest)
    manifest["extensions"] = {"com.openai": {"interface": OPENAI_INTERFACE}}
    return (json.dumps(manifest, indent=2, ensure_ascii=False) + "\n").encode("utf-8")


def validate_openai_manifest(data: bytes, portable_manifest: dict[str, object]) -> None:
    try:
        manifest = json.loads(data.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as error:
        fail(f"packaged plugin.json is invalid: {error}")
    if not isinstance(manifest, dict):
        fail("packaged plugin.json must be an object")
    extension = manifest.pop("extensions", None)
    if manifest != portable_manifest:
        fail("packaged plugin.json changes portable identity or metadata")
    expected_extension = {"com.openai": {"interface": OPENAI_INTERFACE}}
    if extension != expected_extension:
        fail("packaged plugin.json has an unapproved OpenAI extension")


def source_files() -> list[tuple[Path, Path]]:
    planned = [(LOGO_SOURCE, LOGO_DESTINATION)]
    for skill_name in SKILL_NAMES:
        skill_source = ROOT / "skills" / skill_name
        skill_destination = Path("skills") / skill_name
        require_regular_file(skill_source / "SKILL.md", f"{skill_name} Skill")
        references = skill_source / "references"
        if references.is_symlink() or (references.exists() and not references.is_dir()):
            fail(f"{skill_name} Skill references directory must be a real directory")

        planned.append((skill_source / "SKILL.md", skill_destination / "SKILL.md"))
        for source in sorted(skill_source.rglob("*")):
            if source.is_symlink():
                fail(f"symlinked Skill input is not allowed: {source.relative_to(ROOT)}")
            if source.is_file():
                relative = source.relative_to(skill_source)
                if relative == Path("SKILL.md"):
                    continue
                if not relative.parts or relative.parts[0] != "references":
                    fail(f"unsupported Skill input outside references: {source.relative_to(ROOT)}")
                planned.append((source, skill_destination / relative))

    for source, destination in planned:
        require_regular_file(source, "allowlisted source")
        check_allowed_path(destination)
        # Keep Windows and Linux package bytes identical; see .gitattributes.
        if source.suffix != ".png" and b"\r" in source.read_bytes():
            fail(f"CRLF text input; re-checkout with LF per .gitattributes: {source.relative_to(ROOT)}")
    return planned


def expected_paths(planned: list[tuple[Path, Path]]) -> set[Path]:
    return {Path("plugin.json"), *(destination for _, destination in planned)}


def package_files(package: Path) -> set[Path]:
    actual: set[Path] = set()
    for path in package.rglob("*"):
        if path.is_symlink():
            fail(f"package must not contain symlinks: {path.relative_to(package)}")
        if path.is_file():
            actual.add(path.relative_to(package))
    return actual


def verify_package(
    package: Path,
    expected: set[Path],
    portable_manifest: dict[str, object],
    source_logo_hash: str,
) -> None:
    actual = package_files(package)
    if actual != expected:
        missing = sorted(path.as_posix() for path in expected - actual)
        extra = sorted(path.as_posix() for path in actual - expected)
        fail(f"package allowlist mismatch; missing={missing}, extra={extra}")
    for path in actual:
        check_allowed_path(path)
    validate_openai_manifest((package / "plugin.json").read_bytes(), portable_manifest)
    validate_png(package / LOGO_DESTINATION)
    if sha256(package / LOGO_DESTINATION) != source_logo_hash:
        fail("packaged logo.png is not byte-for-byte identical to assets/logo.png")


def write_deterministic_zip(package: Path) -> None:
    with zipfile.ZipFile(ARCHIVE, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        # Sort by POSIX path string: native Path ordering differs on Windows and changes ZIP bytes.
        members = sorted(path.relative_to(package).as_posix() for path in package.rglob("*") if path.is_file())
        for relative in members:
            entry = zipfile.ZipInfo(f"{PACKAGE_ROOT}/{relative}", date_time=(1980, 1, 1, 0, 0, 0))
            entry.compress_type = zipfile.ZIP_DEFLATED
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            archive.writestr(entry, (package / relative).read_bytes(), compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)


def verify_archive(
    expected: set[Path], portable_manifest: dict[str, object], source_logo_hash: str
) -> None:
    expected_members = {f"{PACKAGE_ROOT}/{path.as_posix()}" for path in expected}
    with zipfile.ZipFile(ARCHIVE) as archive:
        infos = archive.infolist()
        actual_members = [info.filename for info in infos]
        if len(actual_members) != len(set(actual_members)):
            fail("ZIP must not contain duplicate members")
        if set(actual_members) != expected_members:
            missing = sorted(expected_members - set(actual_members))
            extra = sorted(set(actual_members) - expected_members)
            fail(f"ZIP allowlist mismatch; missing={missing}, extra={extra}")
        if any(info.is_dir() for info in infos):
            fail("ZIP must not contain explicit directory entries")
        roots = {member.split("/", 1)[0] for member in actual_members}
        if roots != {PACKAGE_ROOT}:
            fail("ZIP must have exactly one plugin root")
        validate_openai_manifest(archive.read(f"{PACKAGE_ROOT}/plugin.json"), portable_manifest)
        packaged_logo = archive.read(f"{PACKAGE_ROOT}/{LOGO_DESTINATION.as_posix()}")
        if hashlib.sha256(packaged_logo).hexdigest() != source_logo_hash:
            fail("ZIP logo.png is not byte-for-byte identical to assets/logo.png")


def main() -> None:
    portable_manifest = load_portable_manifest()
    for field in ("brandColor", "brandColorDark"):
        if not re.fullmatch(r"#[0-9A-F]{6}", OPENAI_INTERFACE[field]):
            fail(f"{field} must be an uppercase #RRGGBB hex color")
    width, height, size, logo_hash = validate_png(LOGO_SOURCE)
    planned = source_files()
    expected = expected_paths(planned)
    temporary = DIST_ROOT / ".ai-work-system.tmp"
    if temporary.exists():
        shutil.rmtree(temporary)
    temporary.mkdir(parents=True)
    try:
        for source, destination in planned:
            target = temporary / destination
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, target)
        (temporary / "plugin.json").write_bytes(openai_manifest(portable_manifest))
        verify_package(temporary, expected, portable_manifest, logo_hash)
        if PACKAGE.exists():
            shutil.rmtree(PACKAGE)
        if ARCHIVE.exists():
            ARCHIVE.unlink()
        temporary.replace(PACKAGE)
        write_deterministic_zip(PACKAGE)
        verify_package(PACKAGE, expected, portable_manifest, logo_hash)
        verify_archive(expected, portable_manifest, logo_hash)
        # Codex and Antigravity read the Project Persistence plugin from the same channel; the ChatGPT
        # archive above stays hook-free.
        build_continuity_plugin.copy_into(DIST_ROOT / "aiws-continuity")
    except Exception:
        if temporary.exists():
            shutil.rmtree(temporary)
        raise
    print(
        f"PASS: built {PACKAGE.relative_to(ROOT)} and {ARCHIVE.relative_to(ROOT)} "
        f"with {len(expected)} files; logo={width}x{height}, {size} bytes, "
        f"logo.png={logo_hash}, zip={sha256(ARCHIVE)}"
    )


if __name__ == "__main__":
    main()

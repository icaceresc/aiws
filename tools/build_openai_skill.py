"""Build the OpenAI deployment overlay from an explicit, portable-safe allowlist."""

from __future__ import annotations

import base64
import hashlib
import shutil
import struct
import sys
import zlib
import zipfile
from pathlib import Path
from xml.etree import ElementTree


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
ICON_PNG = Path("assets/icon.png")
ICON_SVG = Path("assets/icon.svg")
SVG_DIMENSION = "1254"
SVG_VIEWBOX = "0 0 1254 1254"
SVG_NAMESPACE = "http://www.w3.org/2000/svg"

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
    "icon_small": "./assets/icon.svg",
    "icon_large": "./assets/icon.svg",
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


def generate_icon_svg(png_data: bytes) -> bytes:
    """Embed the canonical raster logo in the deterministic OpenAI SVG artifact."""
    encoded_png = base64.b64encode(png_data).decode("ascii")
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        f'<svg xmlns="{SVG_NAMESPACE}" width="{SVG_DIMENSION}" '
        f'height="{SVG_DIMENSION}" viewBox="{SVG_VIEWBOX}">'
        f'<image x="0" y="0" width="{SVG_DIMENSION}" height="{SVG_DIMENSION}" '
        f'href="data:image/png;base64,{encoded_png}"/>'
        "</svg>\n"
    ).encode("utf-8")


def validate_icon_svg(svg_data: bytes, source_logo_hash: str) -> None:
    """Verify the generated SVG contains only the canonical PNG data URI."""
    try:
        svg_text = svg_data.decode("utf-8")
    except UnicodeDecodeError as error:
        fail(f"icon SVG is not UTF-8: {error}")
    try:
        root = ElementTree.fromstring(svg_text)
    except ElementTree.ParseError as error:
        fail(f"icon SVG is not valid XML: {error}")

    for element in root.iter():
        local_name = element.tag.rsplit("}", 1)[-1]
        if local_name == "script":
            fail("icon SVG must not contain scripts")
        for value in element.attrib.values():
            if value.startswith("data:"):
                continue
            lowered = value.lower()
            if any(marker in lowered for marker in ("http://", "https://", "//", "javascript:")):
                fail("icon SVG must not contain external URLs or script references")

    svg_tag = f"{{{SVG_NAMESPACE}}}svg"
    image_tag = f"{{{SVG_NAMESPACE}}}image"
    if root.tag != svg_tag:
        fail("icon SVG root element must be svg in the SVG namespace")
    expected_root_attributes = {
        "width": SVG_DIMENSION,
        "height": SVG_DIMENSION,
        "viewBox": SVG_VIEWBOX,
    }
    if root.attrib != expected_root_attributes:
        fail("icon SVG must have the required square dimensions and viewBox")
    if len(root) != 1 or root[0].tag != image_tag:
        fail("icon SVG must contain exactly one image element")

    image = root[0]
    expected_image_attributes = {
        "x": "0",
        "y": "0",
        "width": SVG_DIMENSION,
        "height": SVG_DIMENSION,
    }
    data_uri = image.attrib.pop("href", None)
    if image.attrib != expected_image_attributes or len(image) != 0:
        fail("icon SVG image must occupy the full canvas without extra content")
    if data_uri is None or not data_uri.startswith("data:image/png;base64,"):
        fail("icon SVG image must embed a PNG data URI")
    try:
        recovered_png = base64.b64decode(data_uri.removeprefix("data:image/png;base64,"), validate=True)
    except ValueError as error:
        fail(f"icon SVG PNG data URI is invalid base64: {error}")
    if hashlib.sha256(recovered_png).hexdigest() != source_logo_hash:
        fail("icon SVG PNG does not match assets/logo.png")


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
    planned.append((LOGO_SOURCE, ICON_PNG))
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
    validate_png(package / ICON_PNG)
    if sha256(package / ICON_PNG) != source_logo_hash:
        fail("packaged icon.png is not byte-for-byte identical to assets/logo.png")
    validate_icon_svg((package / ICON_SVG).read_bytes(), source_logo_hash)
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
        if hashlib.sha256(archive.read(f"{PACKAGE_ROOT}/{ICON_PNG.as_posix()}")).hexdigest() != source_logo_hash:
            fail("ZIP icon.png is not byte-for-byte identical to assets/logo.png")
        validate_icon_svg(archive.read(f"{PACKAGE_ROOT}/{ICON_SVG.as_posix()}"), source_logo_hash)


def main() -> None:
    width, height, size, logo_hash = validate_png(LOGO_SOURCE)
    parse_openai_yaml(OVERLAY_ROOT / "agents/openai.yaml")
    planned = source_files()
    expected = {destination for _, destination in planned} | {ICON_SVG}
    icon_svg = generate_icon_svg(LOGO_SOURCE.read_bytes())
    validate_icon_svg(icon_svg, logo_hash)
    temporary = DIST_ROOT / ".ai-work-system-orchestrator.tmp"
    if temporary.exists():
        shutil.rmtree(temporary)
    temporary.mkdir(parents=True)
    try:
        for source, destination in planned:
            target = temporary / destination
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, target)
        (temporary / ICON_SVG).write_bytes(icon_svg)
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
        f"with {len(expected)} files; logo={width}x{height}, {size} bytes, "
        f"icon.png={logo_hash}, icon.svg={sha256(PACKAGE / ICON_SVG)}, zip={sha256(ARCHIVE)}"
    )


if __name__ == "__main__":
    main()

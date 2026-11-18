"""Build the native A.I.W.S. Claude Code plugin and its local marketplace."""

from __future__ import annotations

import json
import shutil
import zipfile
from pathlib import Path

import build_continuity_plugin

ROOT = Path(__file__).resolve().parents[1]
METADATA = ROOT / "distribution" / "plugin.json"
DIST_ROOT = ROOT / "dist" / "claude"
PACKAGE = DIST_ROOT / "ai-work-system"
ARCHIVE = DIST_ROOT / "ai-work-system.zip"
MANIFEST_PATH = Path(".claude-plugin/plugin.json")
SKILLS = (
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


def load_metadata() -> dict:
    metadata = json.loads(METADATA.read_text(encoding="utf-8"))
    if metadata.get("name") != "ai-work-system" or not metadata.get("version"):
        raise ValueError("Unexpected shared plugin identity")
    if metadata.get("author", {}).get("name") != "A.I.W.S.":
        raise ValueError("Shared author/display branding must be A.I.W.S.")
    return metadata


def claude_manifest(metadata: dict) -> bytes:
    manifest = {key: value for key, value in metadata.items() if key != "$schema"}
    manifest["displayName"] = metadata["author"]["name"]
    manifest["icon"] = "./assets/logo.png"
    return (json.dumps(manifest, indent=2, ensure_ascii=False) + "\n").encode("utf-8")


def validate_claude_manifest(data: bytes, metadata: dict) -> None:
    if data != claude_manifest(metadata):
        raise ValueError("Claude manifest differs from canonical metadata/branding")


def require_lf_text(source: Path) -> None:
    """Refuse CR bytes in text so Windows and Linux checkouts build identical packages."""
    if source.suffix != ".png" and b"\r" in source.read_bytes():
        raise ValueError(f"CRLF text input; re-checkout with LF per .gitattributes: {source}")


def source_files() -> list[tuple[Path, Path]]:
    planned = [
        (ROOT / "assets" / "logo.png", Path("assets/logo.png")),
        (ROOT / "distribution" / "claude" / "README.md", Path("README.md")),
    ]
    for name in SKILLS:
        source_root = ROOT / "skills" / name
        if not (source_root / "SKILL.md").is_file():
            raise ValueError(f"Missing canonical Skill: {name}")
        references = source_root / "references"
        if references.is_symlink() or (references.exists() and not references.is_dir()):
            raise ValueError(f"{name} Skill references directory must be a real directory")
        for source in sorted(source_root.rglob("*")):
            if source.is_symlink():
                raise ValueError(f"Symlinked input: {source}")
            if source.is_file():
                relative = source.relative_to(source_root)
                if relative != Path("SKILL.md") and relative.parts[0] != "references":
                    raise ValueError(f"unsupported Skill input outside references: {source}")
                planned.append((source, Path("skills") / name / relative))
    for source, destination in planned:
        if source.is_symlink() or not source.is_file():
            raise ValueError(f"Input must be a regular file: {source}")
        require_lf_text(source)
        if any(part.lower() in {"worker", "project", "deployment", "legacy", ".git", "evals", "orchestrator", "secrets"} for part in destination.parts):
            raise ValueError(f"Out-of-scope package input: {destination}")
    return planned


def expected_paths(planned: list[tuple[Path, Path]]) -> set[Path]:
    return {MANIFEST_PATH, *(destination for _, destination in planned)}


def marketplace(metadata: dict) -> bytes:
    catalog = {
        "name": "aiws-local",
        "description": metadata["description"],
        "owner": metadata["author"],
        "plugins": [{"name": metadata["name"], "source": "./ai-work-system",
                     "displayName": metadata["author"]["name"]},
                    {"name": "aiws-continuity", "source": "./aiws-continuity",
                     "displayName": "A.I.W.S. Project Persistence"}],
    }
    return (json.dumps(catalog, indent=2) + "\n").encode("utf-8")


def require_plain_output(path: Path) -> None:
    """Refuse redirected outputs before replacing a generated directory."""
    if not path.resolve().is_relative_to(ROOT.resolve()):
        raise ValueError(f"Output escapes repository: {path}")
    for parent in [path, *path.parents]:
        if parent.is_symlink() or (hasattr(parent, "is_junction") and parent.is_junction()):
            raise ValueError(f"Redirected output: {parent}")
        if parent == ROOT:
            break


def main() -> None:
    metadata = load_metadata()
    planned = source_files()
    expected = expected_paths(planned)
    staging = DIST_ROOT / ".ai-work-system.tmp"
    for path in (PACKAGE, ARCHIVE, staging, DIST_ROOT / ".claude-plugin" / "marketplace.json",
                 DIST_ROOT / "aiws-continuity"):
        require_plain_output(path)
    if staging.exists():
        raise ValueError("Existing staging directory needs review before rebuilding")
    staging.mkdir(parents=True)
    try:
        for source, destination in planned:
            target = staging / destination
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, target)
        manifest = staging / MANIFEST_PATH
        manifest.parent.mkdir(parents=True)
        manifest.write_bytes(claude_manifest(metadata))
        actual = {p.relative_to(staging) for p in staging.rglob("*") if p.is_file()}
        if actual != expected:
            raise ValueError("Claude package membership differs from allowlist")
        validate_claude_manifest(manifest.read_bytes(), metadata)
        if PACKAGE.exists():
            shutil.rmtree(PACKAGE)
        staging.replace(PACKAGE)
        with zipfile.ZipFile(ARCHIVE, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
            for relative in sorted(path.as_posix() for path in expected):
                entry = zipfile.ZipInfo(f"ai-work-system/{relative}", date_time=(1980, 1, 1, 0, 0, 0))
                entry.compress_type = zipfile.ZIP_DEFLATED
                entry.create_system = 3
                entry.external_attr = 0o100644 << 16
                archive.writestr(entry, (PACKAGE / relative).read_bytes(), compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
        build_continuity_plugin.copy_into(DIST_ROOT / "aiws-continuity")
        catalog = DIST_ROOT / ".claude-plugin" / "marketplace.json"
        catalog.parent.mkdir(parents=True, exist_ok=True)
        catalog.write_bytes(marketplace(metadata))
    finally:
        if staging.exists():
            shutil.rmtree(staging)
    print(f"PASS: built {ARCHIVE.relative_to(ROOT)} with {len(expected)} files, aiws-continuity and native marketplace")


if __name__ == "__main__":
    main()

"""Build the AIEWS Project Persistence plugin (`aiews-continuity`) from its single source folder.

The same folder serves Claude Code, Codex, Antigravity and OpenCode through thin native adapters around one
read-only core. The Claude and Codex builders place it beside `aiews` in their local marketplaces;
this script also writes the standalone release archive `dist/continuity/aiews-continuity.zip`.

0.9.400: the Evidence Loop verifier (`deployment/evidence-loop/aiews_verify/`, its single source) ships inside the
plugin as `hooks/aiews_verify/`, so the live loop (pre-commit gate and turn-end check) runs wherever AIEWS is installed.
"""

from __future__ import annotations

import json
import shutil
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "deployment" / "continuity" / "aiews-continuity"
NAME = "aiews-continuity"
FILES = (
    ".claude-plugin/plugin.json",
    ".codex-plugin/plugin.json",
    ".antigravity-plugin/plugin.json",
    "hooks.json",
    "hooks/hooks.json",
    "hooks/codex-hooks.json",
    "hooks/aiews_hook.py",
    "hooks/aiews_continuity.py",
    "hooks/aiews_project.py",
    "hooks/aiews_memory.py",
    "hooks/aiews_guard.py",
    "hooks/aiews_report.py",
    "opencode/aiews-continuity.js",
)
EVIDENCE = ROOT / "deployment" / "evidence-loop" / "aiews_verify"
VERIFIER = ("__init__.py", "__main__.py", "contract.py", "execute.py", "gitio.py", "hook.py", "integrate.py", "live.py",
            "methods.py", "mutate.py", "registry.py", "rules.py", "runner.py", "verify.py")
MANIFESTS = (".claude-plugin/plugin.json", ".codex-plugin/plugin.json", ".antigravity-plugin/plugin.json")
DIST = ROOT / "dist" / "continuity"
ARCHIVE = DIST / f"{NAME}.zip"


def source_files() -> list[tuple[Path, Path]]:
    """Exactly the allowlisted files, regular, unlinked and LF-only, with manifests at the shared version."""
    version = json.loads((ROOT / "distribution" / "plugin.json").read_text(encoding="utf-8"))["version"]
    actual = {p.relative_to(SOURCE).as_posix() for p in SOURCE.rglob("*") if p.is_file() and "__pycache__" not in p.parts}
    if actual != set(FILES):
        raise ValueError(f"{NAME} source differs from allowlist: {sorted(actual ^ set(FILES))}")
    planned = []
    for rel in FILES:
        source = SOURCE / rel
        if any(p.is_symlink() for p in (source, *source.parents) if p != ROOT and ROOT in p.parents):
            raise ValueError(f"Linked input: {source}")
        if b"\r" in source.read_bytes():
            raise ValueError(f"CRLF text input; re-checkout with LF per .gitattributes: {source}")
        planned.append((source, Path(rel)))
    actual = {p.name for p in EVIDENCE.iterdir() if p.is_file()}
    if actual != set(VERIFIER):
        raise ValueError(f"evidence-loop verifier differs from allowlist: {sorted(actual ^ set(VERIFIER))}")
    for name in VERIFIER:
        source = EVIDENCE / name
        if source.is_symlink() or b"\r" in source.read_bytes():
            raise ValueError(f"Linked or CRLF input: {source}")
        planned.append((source, Path("hooks") / "aiews_verify" / name))
    for rel in MANIFESTS:
        manifest = json.loads((SOURCE / rel).read_text(encoding="utf-8"))
        if manifest.get("name") != NAME or manifest.get("version") != version:
            raise ValueError(f"{rel} must declare {NAME} {version}")
    return planned


def copy_into(target: Path) -> int:
    """Write the plugin folder at `target` (a fresh directory inside a builder's staging/output)."""
    planned = source_files()
    if target.exists():
        shutil.rmtree(target)
    for source, rel in planned:
        destination = target / rel
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, destination)
    return len(planned)


def write_zip(archive: Path, prefix: str = NAME) -> None:
    with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as out:
        for source, rel in sorted(source_files(), key=lambda item: item[1].as_posix()):
            entry = zipfile.ZipInfo(f"{prefix}/{rel.as_posix()}", date_time=(1980, 1, 1, 0, 0, 0))
            entry.compress_type = zipfile.ZIP_DEFLATED
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            out.writestr(entry, source.read_bytes(), compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)


def main() -> None:
    from build_claude_plugin import require_plain_output
    for path in (DIST / NAME, ARCHIVE):
        require_plain_output(path)
    count = copy_into(DIST / NAME)
    write_zip(ARCHIVE)
    print(f"PASS: built {ARCHIVE.relative_to(ROOT)} with {count} files")


if __name__ == "__main__":
    main()

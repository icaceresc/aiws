"""Check both target packages against canonical sources, branding and exact ZIP membership."""

from __future__ import annotations

import importlib.util
import json
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
CANONICAL_SKILLS = (
    "aiws-orchestration", "data-science", "data-dictionary",
    "presentation-design", "data-analysis", "data-engineering", "skill-engineering", "aiws-development", "aiws-infrastructure", "aiws-cybersecurity",
)


def verify_skill_parity(root: Path, packages: tuple[Path, ...], skills: tuple[str, ...]) -> None:
    source_root = root / "skills"
    expected = {
        path.relative_to(source_root): path.read_bytes()
        for name in skills for path in (source_root / name).rglob("*") if path.is_file()
    }
    assert all((source_root / name / "SKILL.md").is_file() for name in skills), "Missing canonical Skill"
    for package in packages:
        package_root = package / "skills"
        actual = {path.relative_to(package_root): path.read_bytes()
                  for path in package_root.rglob("*") if path.is_file()}
        assert actual == expected, f"Skill membership or bytes differ from canonical sources: {package}"


def main() -> None:
    version = json.loads((ROOT / "distribution" / "plugin.json").read_text(encoding="utf-8"))["version"]
    excluded = {".github", ".git", "project", "scratch", "worker", "evals", "deployment", "legacy", "orchestrator", "secrets"}
    verify_skill_parity(ROOT, (ROOT / "dist/openai/ai-work-system", ROOT / "dist/claude/ai-work-system"), CANONICAL_SKILLS)
    for filename in ("build_openai_plugin.py", "build_claude_plugin.py"):
        spec = importlib.util.spec_from_file_location(filename, ROOT / "tools" / filename)
        builder = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(builder)
        planned = builder.source_files()
        expected = {"ai-work-system/" + path.as_posix() for path in builder.expected_paths(planned)}
        actual = {"ai-work-system/" + p.relative_to(builder.PACKAGE).as_posix()
                  for p in builder.PACKAGE.rglob("*") if p.is_file()}
        assert actual == expected, "Generated directory differs from allowlist"
        assert all(not p.is_symlink() for p in builder.PACKAGE.rglob("*")), "Linked package content"
        with zipfile.ZipFile(builder.ARCHIVE) as archive:
            names = archive.namelist()
            assert len(names) == len(set(names)), "Duplicate ZIP members"
            assert set(names) == expected, "ZIP differs from allowlist"
            assert archive.testzip() is None, "ZIP integrity failure"
            assert all(not excluded.intersection(
                part.lower() for part in Path(name).parts) for name in names), "Out-of-scope content"
            for source, destination in planned:
                data = source.read_bytes()
                assert archive.read("ai-work-system/" + destination.as_posix()) == data, source
                assert (builder.PACKAGE / destination).read_bytes() == data, source
            for entry in archive.infolist():
                assert entry.date_time == (1980, 1, 1, 0, 0, 0) and entry.create_system == 3
            if filename == "build_openai_plugin.py":
                path = "plugin.json"
                data = archive.read("ai-work-system/" + path)
                builder.validate_openai_manifest(data, builder.load_portable_manifest())
                manifest = json.loads(data)
                ui = manifest["extensions"]["com.openai"]["interface"]
                assert ui["displayName"] == "A.I.W.S." and len(ui["shortDescription"]) <= 30
            else:
                path = ".claude-plugin/plugin.json"
                data = archive.read("ai-work-system/" + path)
                metadata = builder.load_metadata()
                builder.validate_claude_manifest(data, metadata)
                manifest = json.loads(data)
                assert manifest["displayName"] == "A.I.W.S."
                catalog = builder.DIST_ROOT / ".claude-plugin" / "marketplace.json"
                assert catalog.read_bytes() == builder.marketplace(metadata)
                assert "README.md" in {Path(n).name for n in names}
            assert (builder.PACKAGE / path).read_bytes() == data
            assert manifest["name"] == "ai-work-system" and manifest["version"] == version
        print(f"PASS: {filename}: {len(expected)} exact members, canonical bytes and A.I.W.S. branding")


if __name__ == "__main__":
    main()

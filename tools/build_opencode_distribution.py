"""Build a deterministic project-local OpenCode Skill distribution."""
from pathlib import Path
import re
import zipfile

from build_claude_plugin import ROOT, SKILLS, source_files

ARCHIVE = ROOT / "dist" / "opencode" / "ai-work-system.zip"


def members():
    result = {}
    for source, destination in source_files():
        if destination.parts[0] != "skills":
            continue
        name = destination.parts[1]
        if name not in SKILLS or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name):
            raise ValueError(f"Invalid Skill ID: {name}")
        if source.suffix != '.md' or any(part.startswith('.') or 'secret' in part.lower() for part in destination.parts):
            raise ValueError(f"Unsupported Skill input: {destination}")
        path = (Path(".opencode") / destination).as_posix()
        if path in result:
            raise ValueError(f"Duplicate path: {path}")
        result[path] = source.read_bytes()
    for name in SKILLS:
        path = f".opencode/skills/{name}/SKILL.md"
        if path not in result:
            raise ValueError(f"Missing Skill: {name}")
        lines = result[path].decode("utf-8").splitlines()
        if not lines or lines[0] != '---' or '---' not in lines[1:]:
            raise ValueError(f"Missing frontmatter: {name}")
        frontmatter = lines[1:lines.index('---', 1)]
        if frontmatter.count(f"name: {name}") != 1 or not any(line.startswith('description: ') for line in frontmatter):
            raise ValueError(f"Missing or mismatched Skill ID: {name}")
    return result


def main():
    # Refuse pre-existing outputs; never replace another owner's files.
    from build_claude_plugin import require_plain_output
    require_plain_output(ARCHIVE)
    if ARCHIVE.exists():
        raise FileExistsError(f"Remove or archive the existing generated output after review: {ARCHIVE}")
    planned = members()
    ARCHIVE.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(ARCHIVE, "x", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for name, data in sorted(planned.items()):
            entry = zipfile.ZipInfo(name, (1980, 1, 1, 0, 0, 0))
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            entry.compress_type = zipfile.ZIP_DEFLATED
            archive.writestr(entry, data, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
    print(f"PASS: built {ARCHIVE.relative_to(ROOT)} with {len(planned)} canonical files")


if __name__ == "__main__":
    main()

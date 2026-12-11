"""Verify Antigravity archive membership, safe paths, canonical parity and guards."""
from io import BytesIO
from pathlib import Path, PurePosixPath
import tempfile
from unittest.mock import patch
import zipfile

import build_antigravity_distribution as builder
from build_antigravity_distribution import ARCHIVE, ROOT, SKILLS, members

expected = members()
canonical = {
    f".agents/skills/{path.relative_to(ROOT / 'skills').as_posix()}": path.read_bytes()
    for name in SKILLS
    for path in (ROOT / "skills" / name).rglob("*")
    if path.is_file()
}
assert expected == canonical, "Planned members differ from canonical skills/"
with zipfile.ZipFile(ARCHIVE) as archive:
    names = archive.namelist()
    assert len(names) == len(set(names))
    assert set(names) == set(expected)
    assert archive.testzip() is None
    for info in archive.infolist():
        path = PurePosixPath(info.filename)
        assert not path.is_absolute() and ".." not in path.parts
        assert path.parts[:2] == (".agents", "skills") and path.parts[2] in SKILLS
        assert len(path.parts) >= 4 and (path.parts[3] == "SKILL.md" or path.parts[3] == "references")
        assert archive.read(info) == expected[info.filename]
        assert info.date_time == (1980, 1, 1, 0, 0, 0)
        assert info.create_system == 3 and info.external_attr == (0o100644 << 16)
        assert not any(part.startswith(".") or "secret" in part.lower() for part in path.parts[2:])
out = BytesIO()
with zipfile.ZipFile(out, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
    for name, data in sorted(expected.items()):
        entry = zipfile.ZipInfo(name, (1980, 1, 1, 0, 0, 0))
        entry.create_system = 3
        entry.external_attr = 0o100644 << 16
        entry.compress_type = zipfile.ZIP_DEFLATED
        archive.writestr(entry, data, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
assert out.getvalue() == ARCHIVE.read_bytes(), "Archive is not reproducible"

try:
    builder.main()
except FileExistsError:
    pass
else:
    raise AssertionError("Existing archive overwrite was not refused")

with tempfile.TemporaryDirectory() as tmp:
    outside = Path(tmp) / "outside.zip"
    with patch.object(builder, "ARCHIVE", outside):
        try:
            builder.main()
        except ValueError:
            pass
        else:
            raise AssertionError("Outside-repository output path was not refused")
    bad_file = Path(tmp) / "bad.md"
    bad_file.write_text("---\nname: wrong\ndescription: x\n---\n", encoding="utf-8")
    for case in (
        [(bad_file, Path("skills/Bad_ID/SKILL.md"))],
        [(bad_file, Path("skills/skill-engineering/.hidden.md"))],
        [(bad_file, Path("skills/skill-engineering/references/secret_note.md"))],
        [(bad_file, Path("skills/skill-engineering/SKILL.md"))],
    ):
        with patch.object(builder, "source_files", return_value=case):
            try:
                builder.members()
            except ValueError:
                pass
            else:
                raise AssertionError(f"Invalid Skill input was accepted: {case}")

print(f"PASS: {len(expected)} exact canonical files; safe paths, unique Skill IDs and builder guards verified")

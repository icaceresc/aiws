"""Verify OpenCode archive membership, safe paths and canonical bytes."""
from pathlib import PurePosixPath
from io import BytesIO
import zipfile

from build_opencode_distribution import ARCHIVE, SKILLS, members

expected = members()
with zipfile.ZipFile(ARCHIVE) as archive:
    names = archive.namelist()
    assert len(names) == len(set(names))
    assert set(names) == set(expected)
    assert archive.testzip() is None
    for info in archive.infolist():
        path = PurePosixPath(info.filename)
        assert not path.is_absolute() and '..' not in path.parts
        assert path.parts[:2] == ('.opencode', 'skills') and path.parts[2] in SKILLS
        assert len(path.parts) >= 4 and (path.parts[3] == 'SKILL.md' or path.parts[3] == 'references')
        assert archive.read(info) == expected[info.filename]
        assert info.date_time == (1980, 1, 1, 0, 0, 0)
        assert not any(part.startswith('.') or 'secret' in part.lower() for part in path.parts[2:])
out = BytesIO()
with zipfile.ZipFile(out, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
    for name, data in sorted(expected.items()):
        entry = zipfile.ZipInfo(name, (1980, 1, 1, 0, 0, 0))
        entry.create_system = 3
        entry.external_attr = 0o100644 << 16
        entry.compress_type = zipfile.ZIP_DEFLATED
        archive.writestr(entry, data, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)
assert out.getvalue() == ARCHIVE.read_bytes(), 'Archive is not reproducible'
print(f"PASS: {len(expected)} exact canonical files; safe paths and unique Skill IDs")

"""Check the fragment points to the one canonical Core without writing files."""
import json
from pathlib import Path
import subprocess
import sys
from unittest.mock import patch

import worker_config

here = Path(__file__).resolve().parent
result = subprocess.run([sys.executable, '-B', str(here / 'worker_config.py')],
                        check=True, capture_output=True, text=True)
config = json.loads(result.stdout)
core = here.parents[1] / 'worker' / 'aiews-worker.md'
assert config == {'instructions': [core.as_posix()]}
assert core.is_file()
with patch.object(Path, 'is_file', return_value=False):
    try:
        worker_config.main()
    except FileNotFoundError as exc:
        assert 'Canonical Worker Core is missing' in str(exc)
    else:
        raise AssertionError('Missing canonical Worker Core was accepted')
print('PASS: native instructions fragment references the canonical Worker Core')

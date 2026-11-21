"""Print a project-local OpenCode V2 instructions fragment for the canonical Worker Core."""
import json
from pathlib import Path


def main():
    core = Path(__file__).resolve().parents[2] / 'worker' / 'aiews-worker.md'
    if not core.is_file():
        raise FileNotFoundError('Canonical Worker Core is missing')
    print(json.dumps({'instructions': [core.as_posix()]}, indent=2))


if __name__ == '__main__':
    main()

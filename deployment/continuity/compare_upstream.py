"""Compare a local Planning with Files checkout with the version AIEWS continuity was reviewed against.

Usage: python -B deployment/continuity/compare_upstream.py PATH_TO_PWF_CHECKOUT
Read-only. Lists watched upstream files that changed or disappeared since the pinned commit, so a human
can decide whether any new idea is worth reviewing. It never updates AIEWS and creates no compatibility duty.
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print(__doc__.strip())
        return 2
    pinned = json.loads((Path(__file__).resolve().parent / "upstream.json").read_text(encoding="utf-8"))
    checkout = Path(argv[1])
    changed = 0
    for rel, info in pinned["watched"].items():
        path = checkout / rel
        if not path.is_file():
            state = "MISSING"
        elif hashlib.sha256(path.read_bytes()).hexdigest() == info["sha256"]:
            state = "SAME"
        else:
            state = "CHANGED"
        changed += state != "SAME"
        print(f"{state:8} {rel} - {info['why']}")
    print(f"pinned {pinned['version']} {pinned['commit']}; {changed} watched file(s) differ")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))

"""Independent Evidence Loop verifier for the AIEWS integration alpha."""

import hashlib
import json
from pathlib import Path

__version__ = "0.9.202rc3"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def identity():
    files = {
        path.name: digest(path.read_bytes())
        for path in sorted(Path(__file__).resolve().parent.glob("*.py"))
    }
    return {
        "verifier_version": __version__,
        "verifier_sha256": digest(json.dumps(files, sort_keys=True).encode("utf-8")),
        "verifier_files": files,
    }

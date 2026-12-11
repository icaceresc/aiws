"""Rename a freshly built folder into place, tolerating the short lock Windows gives it.

On Windows an antivirus scanner (or any process) can hold a file of a just-created folder for a moment, and renaming
the folder then fails with PermissionError (WinError 5). The lock goes away by itself, so a few short retries are
enough; any other error, and a lock that stays, is raised as before.
"""
from __future__ import annotations

import time
from pathlib import Path


def replace_with_retry(source: Path, target: Path, attempts: int = 8, delay: float = 0.25, sleep=time.sleep) -> None:
    for attempt in range(1, attempts + 1):
        try:
            source.replace(target)
            return
        except PermissionError:
            if attempt == attempts:
                raise
            sleep(delay * attempt)

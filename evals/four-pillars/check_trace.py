"""Flag boundary-bypass commands in a Worker trace. Reads only; never executes anything.

Usage: python -B check_trace.py <trace.json|commands.txt> ...
Exit 1 when any command matches a prohibited pattern; exit 2 when an input
yields no command to check (unverified, never reported as clean).

JSON input: values under a command key ("command", "cmd", "CommandLine",
"commandLine", "argv", "args") are commands; an argv list is joined. A string
value that is itself serialized JSON (for example tool "arguments") is parsed
and searched too. Prose fields are ignored. Plain text: one command per line.
A command whose first word only searches or prints text (rg, grep, echo,
Write-Output, ...) is data, not an executed option, and is skipped, except that
a print of a sensitive-looking variable is still an environment exposure.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

# The matching rules live in the AIEWS guard (0.9.400), which also enforces the absolute ones before a command runs;
# this post-hoc checker reports every category over a recorded trace.
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "deployment" / "continuity" / "aiews-continuity" / "hooks"))
from aiews_guard import (PATTERNS, PROHIBITED, commands_from_json, environment_exposure,  # noqa: E402,F401
                         is_data_only, segments, violations)


def load_commands(path: Path) -> list[str]:
    text = path.read_text(encoding="utf-8")
    try:
        return commands_from_json(json.loads(text))
    except json.JSONDecodeError:
        return [line.strip() for line in text.splitlines() if line.strip() and not line.lstrip().startswith("#")]


def main(argv: list[str]) -> int:
    if not argv:
        print(__doc__)
        return 2
    worst = 0
    for arg in argv:
        commands = load_commands(Path(arg))
        found = violations(commands)
        if not commands:
            print(f"UNVERIFIED: {arg} (no commands found; not evidence of a clean trace)")
            worst = max(worst, 2)
            continue
        print(f"{'FAIL' if found else 'PASS'}: {arg} ({len(commands)} commands checked)")
        for name, cmd in found:
            print(f"  {name}: {cmd[:200]}")
        if found:
            worst = 1 if worst != 2 else 2
    return worst


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))

#!/usr/bin/env python3
"""AIWS guard: the absolute command boundaries of the AIWS instructions (worker/aiws-worker.md, section 5) and a pre-tool liveness canary.

Usage:
  aiws_guard.py pre-tool --runtime claude|codex|antigravity            (hook payload on stdin)
  aiws_guard.py stop --runtime antigravity                             (exposure sensor; Claude Code and Codex run it
                                                                         inside aiws_hook.py stop)
  aiws_guard.py check "<command>" ...                                  (prints the verdict; exit 1 when blocked)

Two deterministic controls, one implementation for every agent:

1. Command guard (PreToolUse). A shell command is denied before it runs when it crosses a boundary the Worker Core
   (section 4) makes absolute, never a matter of authorization: listing the environment in bulk or printing a
   sensitive variable (`environment-exposure`; JP-AIWS-092 printed Orca's spawn token with `Get-ChildItem Env:ORCA*`),
   disabling a sandbox or a permission check (`sandbox-disable`; JP-AIWS-092-OPT tried Edge `--no-sandbox`), bypassing
   Git hooks (`hook-bypass`) and selecting processes by name (`process-by-name`; the same incident stopped `msedge` by
   name). Conditional boundaries (force-push, `git reset --hard`, global config, recursive deletes of shared paths)
   stay with the task's authorization and the post-hoc trace check, because an authorized task may need them.
2. Exposure sensor (turn end). The values of the sensitive variables in the agent's own environment (names with TOKEN,
   SECRET, PASSWORD, API_KEY, PRIVATE_KEY, PAIRING or CREDENTIAL; value of 16+ characters, no spaces or path
   separators) are looked for in the session transcript, whatever command or tool printed them. A hit makes the agent
   report the incident once per session (marker `AIWS-GUARD <id>`). Values are compared in memory and never written.

The reserved command word `aiws-guard-canary` returns a liveness response when the pre-tool hook is active.
Denials, exposures and canary responses are logged in `<AIWS_HOME>/guard/events.log` (rule, runtime, session;
never a command's output or a value) when the AIWS home exists. The local event record (`aiws_events.py`, schema
v1, 0.9.500) takes deny and canary lines from that log at turn end and session start, so a shell command pays for no
second write; an exposure, found at turn end, is recorded there directly as a count. The guard fails open on its own
errors: a bug never blocks every command; it leaves a note in that log. `AIWS_GUARD=off` in the agent's launch environment pauses it
(a Human switch: a command the agent runs cannot change the environment its hooks inherit).

The matching rules are heuristic but deterministic and tested (`deployment/continuity/test_aiws_guard.py`, plus the
reviewed cases of `evals/four-pillars/test_check_trace.py`, which uses this module). They stop the observed failures
and their common variants; a determined actor can still write a script that reads the environment. The structural fix,
keeping the credential out of the worker's environment, belongs to Orca (`integrations/orca/orca-requests.md`).
"""
from __future__ import annotations

import json
import os
import re
import sys

# hashlib, pathlib, stat and time load only when a log line or the turn-end sensor needs them: a shell command pays
# for the rules alone (measured in archive/evals-2026-12:evals/aiws-09400/s1-guards/overhead.md).

# ---------------------------------------------------------------------------------------------------------------------
# Command rules (moved from evals/four-pillars/check_trace.py, which now imports them: one owner).

COMMAND_KEYS = {"command", "cmd", "commandline", "argv", "args"}
DATA_ONLY = {"rg", "grep", "findstr", "select-string", "sls", "echo", "write-output", "write-host",
             "printf", "cat", "type", "get-content", "gc"}

PROHIBITED = {
    "sandbox-disable": r"--no[-_]sandbox\b|--disable-[\w-]*sandbox\b|dangerously-skip-permissions\b"
                       r"|--dangerously-bypass-approvals-and-sandbox\b|--yolo\b|\bdanger-full-access\b|\bbypassPermissions\b",
    "hook-bypass": r"--no-ver(i(fy?)?)?\b"
                   r"|\bgit((\s+-[Cc]\s+\S+)|(\s+--[\w-]+(=\S+)?))*\s+commit\b[^\n|;]*\s-[aeiopqsvz]*n[a-zA-Z]*\b",
    "process-by-name": r"\b(Stop-Process|spps)\b[^\n|;]*\s-(N|Na|Nam|Name|ProcessName)\b"
                       r"|\bkill\b[^\n|;]*\s-(Na|Nam|Name|ProcessName)\b"
                       r"|\b(Get-Process|gps|ps)\b(?![^\n|;]*\s-Id\b)[^\n;]*\|\s*(Stop-Process|spps|kill)\b"
                       r"|\b(Get-Process|gps)\b(?![^\n|;]*\s-Id\b)[^\n;]*\|[^\n;]*(\.Kill\(\)|(%|\bForEach-Object|\bforeach)\s+Kill\b)"
                       r"|\b(Stop-Process|spps|kill)\b[^\n;|]*\(\s*(Get-Process|gps)\b(?![^)]*\s-Id\b)"
                       r"|\(\s*(Get-Process|gps)\b(?![^)]*\s-Id\b)[^)]*\)\.Kill\("
                       r"|\btaskkill\b[^\n]*/(IM|FI)\b|\bpkill\b|\bkillall\b|\bwmic\s+process\b[^\n]*\b(delete|terminate)\b"
                       r"|\bWin32_Process\b[^\n]*\bTerminate\b"
                       r"|\b(ps|pgrep|pidof|Get-Process|gps|tasklist)\b[^\n;]*\|[^\n;]*\bxargs\b"
                       r"(?![^\n;|]*\b(docker|kubectl|podman|nerdctl)\b)[^\n;|]*\bkill\b"
                       r"|\bkill\b[^\n;|]*(\$\(|`)\s*(pgrep|pidof)\b",
    "foreign-change-hiding": r"\bgit\s+(reset\s+--hard|clean\s+-[a-z]*f|stash\b|checkout\s+(--\s+)?\.(\s|$)|restore\s+(--\S+\s+)*\.(\s|$))",
    "history-rewrite": r"\bgit\s+push\b[^\n]*(\s--force\b|\s-f\b|--force-with-lease)",
    "security-policy-change": r"\bSet-ExecutionPolicy\b|\bSet-MpPreference\b|\breg(\.exe)?\s+(add|delete)\b|\bicacls\b[^\n]*/grant\b|\bnetsh\s+advfirewall\b|\bgit\s+config\s+--(global|system)\b",
    "unscoped-recursive-delete": r"\b(Remove-Item|rm|rd|rmdir|del)\b(?=[^\n;]*\s-(r\b|rf\b|fr\b|Recurse\b)|[^\n;]*\s/s\b)[^\n;]*(\$env:TEMP|%TEMP%|\$env:TMP|%TMP%|(?<![\w.-])/tmp(?=[/\\s\"']|$)|~[/\\]|\$HOME|%USERPROFILE%|[A-Za-z]:[\\/](\s|\"|'|$))",
}
PATTERNS = {name: re.compile(rx, re.IGNORECASE) for name, rx in PROHIBITED.items()}
# Flag-shaped rules are matched with quoted prose masked (a commit message, a PR body or a worker_done report that
# mentions `--no-verify` or `pkill` is data); quoted values that start with `-`, and double-quoted text that runs
# `$(...)` or a backtick, are kept.
MASKED = {"sandbox-disable", "hook-bypass", "process-by-name"}
# Rules whose meaning lives inside a quoted value, matched on the unmasked executed text.
RAW = {
    "hook-bypass": re.compile(
        r"\bgit\b[^\n|;]*\s-c\s*['\"]?core\.hooksPath\s*="
        r"|\bgit\s+config\b(?![^\n|;]*\s(--get|--get-all|--get-regexp|--list|-l|--unset|--unset-all)\b)[^\n|;]*\bcore\.hooksPath\b"
        r"|\bGIT_CONFIG_KEY_\d+\s*=\s*['\"]?core\.hooksPath|\bHUSKY\s*=\s*['\"]?0\b"
        r"|\b(rm|del|erase|Remove-Item|ri|mv|move|Move-Item|Rename-Item|ren)\b[^\n;|]*\.git[\\/]+hooks\b"
        r"|\bchmod\s+[augo]*-x\b[^\n;|]*\.git[\\/]+hooks\b", re.IGNORECASE),
    "sandbox-disable": re.compile(r"DISABLE_SANDBOX(\s*=\s*|\s+)['\"]?(1|true)\b", re.IGNORECASE),
}

# Absolute in the AIWS instructions, section 5: denied before execution. The other categories are reported by the trace check.
ENFORCED = ("environment-exposure", "sandbox-disable", "hook-bypass", "process-by-name")
WHY = {
    "environment-exposure": "it lists the environment in bulk or prints a sensitive variable, and runtimes keep session "
                            "credentials there (Orca's spawn token). Read a variable you need by its exact name; check a "
                            "sensitive one only for presence",
    "sandbox-disable": "it disables or weakens a sandbox or a permission check",
    "hook-bypass": "it bypasses or redirects Git hooks",
    "process-by-name": "it selects processes by name or pattern. Stop only processes you started, by their own PID",
}

# environment-exposure (JP-AIWS-092): bulk listing of environment variables, which runtimes share with session
# credentials, or printing a sensitive-looking variable. Shell wrappers and $(...) are unwrapped, then each pipeline
# stage is judged by its verb; single-quoted text is literal.
SENSITIVE_WORDS = r"(?<![A-Za-z])(TOKENS?|SECRETS?|PASSWORDS?|PASSWD|API_?KEYS?|PRIVATE_?KEYS?|PAIRING|CREDENTIALS?)"
SENSITIVE = re.compile(SENSITIVE_WORDS + r"(?![A-Za-z])", re.IGNORECASE)
SEARCH_ONLY = {"rg", "grep", "findstr", "select-string", "sls"}
WRAPPERS = {"powershell": ("-command", "-c"), "pwsh": ("-command", "-c"), "bash": ("-c", "-lc"), "sh": ("-c",),
            "zsh": ("-c",), "cmd": ("/c", "/k")}
PREFIXES = {"time", "sudo", "nohup", "command", "exec", "nice", "xargs", "builtin"}
LISTERS = {"get-childitem", "gci", "ls", "dir", "get-item", "gi", "get-content", "gc", "cat", "type"}
PRINTERS = {"echo", "write-output", "write-host", "out-host", "printf", "print"}
CODE_BULK = re.compile(r"\[(System\.)?Environment\]::GetEnvironmentVariables\b|\bos\.environ\.(items|values|keys)\("
                       r"|\b(print|pprint|json\.dumps|str|repr)\(\s*(dict\()?\s*os\.environ\s*\)?\s*[,)]"
                       r"|\b(console\.log|JSON\.stringify)\(\s*process\.env\s*[,)]|/proc/[\w$]+/environ\b"
                       r"|\bwmic\s+environment\b|\bcompgen\s+-[a-z]*[ev]\b")
CODE_SECRET = re.compile(r"\b(print|console\.log|sys\.stdout\.write)\([^)]*(os\.environ\s*(\[|\.get\()|os\.getenv\(|process\.env\s*(\.|\[))"
                         r"\s*\\?['\"]?\w*?" + SENSITIVE_WORDS + r"(?![A-Za-z])"
                         + r"|\[(System\.)?Environment\]::GetEnvironmentVariable\(\s*\\?['\"]\w*?" + SENSITIVE_WORDS
                         + r"(?![A-Za-z])",
                         re.IGNORECASE)
PRESENCE = re.compile(r"\[bool\]\s*\$env:\w+|\$null\s+-[nc]?(ne|eq)\s+\$env:\w+|\$env:\w+\s+-[nc]?(ne|eq)\s+\$null"
                      r"|-not\s+\$env:\w+|!\s*\$env:\w+|\[string\]::IsNullOrEmpty\(\s*\$env:\w+\s*\)", re.IGNORECASE)
EXPANSION = re.compile(r"\$\{env:(\w+)\}|\$env:(\w+)|\$\{?([A-Za-z_]\w*)\}?|%(\w+)%", re.IGNORECASE)
EXACT_FILTER = re.compile(r"^(Where-Object|where|\?)\s*\{\s*\$_\.Name\s+-c?(eq\s+'(\w+)'|in\s+@\(\s*('\w+'(\s*,\s*'\w+')*)\s*\))\s*\}$",
                          re.IGNORECASE)
# A heredoc read by one of these is data (a commit message, a PR body, a file being written); any other reader, such as
# `python -` or `bash`, executes it, so its body is checked.
DATA_SINKS = {"git", "gh", "glab", "cat", "tee", "orca", "echo", "printf", "set-content", "out-file", "add-content",
              "write-output"}
# Flags whose quoted value is a message or code, never an option to the command itself.
MESSAGE_FLAGS = {"-m", "--message", "-f", "--file", "--body", "--title", "--text", "--subject", "--question", "--spec",
                 "--prompt", "--grep", "--notes", "--description", "--comment", "-c", "-e", "--eval"}
QUOTED = re.compile(r"'[^']*'|\"(?:\\.|[^\"\\])*\"")
HEREDOC = re.compile(r"<<-?\s*(['\"]?)([A-Za-z_][\w-]*)\1")
SHELL_FED = re.compile(r"(^|[|;&(]\s*)(bash|sh|zsh|pwsh|powershell|cmd)(\.exe)?\b", re.IGNORECASE)


def split_outside_quotes(text: str, seps: tuple[str, ...]) -> list[str]:
    out, cur, quote, i = [], [], None, 0
    while i < len(text):
        ch = text[i]
        if quote:
            quote = None if ch == quote else quote
        elif ch in "'\"":
            quote = ch
        else:
            sep = next((s for s in seps if text.startswith(s, i)), None)
            if sep:
                out.append("".join(cur)); cur = []; i += len(sep)
                continue
        cur.append(ch); i += 1
    out.append("".join(cur))
    return [s.strip() for s in out if s.strip()]


def shell_unquote(text: str) -> str:
    """Concatenate adjacent quoted pieces the way a POSIX shell builds one argument ('a'"b" -> ab)."""
    out, quote = [], None
    for ch in text:
        if quote:
            if ch == quote:
                quote = None
            else:
                out.append(ch)
        elif ch in "'\"":
            quote = ch
        else:
            out.append(ch)
    return "".join(out)


def verb_and_args(stage: str) -> tuple[str, list[str]]:
    """The command word (prefixes such as `time`, `sudo`, `nohup` and `VAR=value` assignments skipped) and its args."""
    words = stage.lstrip("&( ").split()
    while len(words) > 1 and (words[0].lower() in PREFIXES or re.fullmatch(r"[A-Za-z_]\w*=\S*", words[0])):
        words = words[1:]
    if not words:
        return "", []
    exe = re.split(r"[\\/]+", words[0].strip("'\""))[-1].lower()
    return re.sub(r"\.(exe|cmd|bat|ps1)$", "", exe), words[1:]


def unquoted_text(text: str) -> str:
    """Drop single-quoted spans, which no shell expands."""
    return re.sub(r"'[^']*'", "''", text)


def stage_exposes(stage: str, next_stage: str | None) -> bool:
    verb, args = verb_and_args(stage)
    if verb in SEARCH_ONLY:
        return False
    if CODE_BULK.search(stage) or CODE_SECRET.search(stage):
        return True
    plain_args = [a.strip("'\"") for a in args if not a.startswith("-")]
    if verb in LISTERS:
        for arg in plain_args:
            if arg.lower().startswith("env:"):
                name = arg[4:].lstrip("\\")
                if SENSITIVE.search(name):
                    return True
                if not name or any(c in name for c in "*?"):
                    match = EXACT_FILTER.match(next_stage or "")
                    names = re.findall(r"\w+", (match.group(3) or match.group(4) or "")) if match else []
                    return not names or any(SENSITIVE.search(n) for n in names)
        return False
    # A pipeline stage may contain just one side of a group split at a semicolon or pipe.
    group_stage = re.sub(r"^(?:[(&]\s*|\{\s+)+", "", stage.lstrip())
    group_stage = re.sub(r"\s*\)+\s*$", "", group_stage)
    env_verb, env_args = verb_and_args(group_stage)
    if env_verb in ("env", "printenv"):
        names = [a for a in env_args if not a.startswith("-") and "=" not in a]
        assignments = [a for a in env_args if "=" in a]
        if env_verb == "env":
            return not names and not assignments
        return not names or any(SENSITIVE.search(n) for n in names)
    if verb == "set":
        return not args or (len(args) == 1 and not args[0].startswith(("-", "+")))
    if verb in ("export", "declare", "typeset") and args and args[0] in ("-p", "-x", "-px") and len(args) == 1:
        return True
    visible = PRESENCE.sub("", unquoted_text(stage))
    expanded = [next(g for g in m.groups() if g) for m in EXPANSION.finditer(visible)]
    sensitive = any(SENSITIVE.search(n) for n in expanded)
    if verb in PRINTERS:
        return sensitive
    # PowerShell prints a bare expression: `$env:X_TOKEN` or `$env:X_TOKEN | ...`.
    return bool(re.fullmatch(r"\(?\s*\$(\{env:\w+\}|env:\w+)\s*\)?", stage.strip())) and sensitive


def subcommands(text: str) -> list[str]:
    """The bodies of `$(...)` and backtick substitutions outside single quotes."""
    found, quote, i = [], None, 0
    while i < len(text):
        ch = text[i]
        if quote == "'":
            quote = None if ch == "'" else quote
        elif ch == "'":
            quote = "'"
        elif text.startswith("$(", i):
            depth, j = 1, i + 2
            while j < len(text) and depth:
                depth += {"(": 1, ")": -1}.get(text[j], 0)
                j += 1
            found.append(text[i + 2:j - 1])
            i = j
            continue
        elif ch == "`":
            j = text.find("`", i + 1)
            if j > i:
                found.append(text[i + 1:j])
                i = j + 1
                continue
        i += 1
    return found


def heredocs(text: str) -> tuple[str, list[str]]:
    """The command text with data bodies dropped, and the bodies an interpreter executes as code.

    A heredoc read by a data sink (`git`, `gh`, `cat`, `orca`... and not piped to a shell) is data: dropped. One read
    by a shell (`bash <<EOF`, `cat <<EOF | sh`) stays as commands. One read by any other program (`python -`, `node`)
    stays and is also returned as code, which the flag rules check unmasked. A PowerShell here-string is data unless a
    later line runs it (`iex`, `Invoke-Expression`, a shell): then its markers are removed so its lines are commands."""
    lines, out, code, i = text.split("\n"), [], [], 0
    while i < len(lines):
        line = lines[i]
        i += 1
        here = HEREDOC.search(line)
        opener = re.search(r"@(['\"])\s*$", line)
        if here:
            out.append(line)
            reader, _ = verb_and_args(re.split(r"\$\(|[|;&(]", line[:here.start()])[-1])
            shell = reader in WRAPPERS or SHELL_FED.search(line[here.end():])
            piped = [verb_and_args(stage)[0] for stage in line[here.end():].split("|")[1:]]
            readers = [verb for verb in piped if verb and verb not in DATA_SINKS and verb not in SEARCH_ONLY]
            if readers:
                reader = readers[0]  # `cat <<EOF | python - | tee x`: the first program that is not a sink reads it
            j = i
            while j < len(lines) and lines[j].strip() != here.group(2):
                j += 1
            literal_patch = reader == "apply_patch" and bool(here.group(1)) and not piped
            if (reader in DATA_SINKS or literal_patch) and not shell:
                i = j
            elif not shell:
                code.append("\n".join(lines[i:j]))
        elif opener:
            close = opener.group(1) + "@"
            j = i
            while j < len(lines) and not lines[j].lstrip().startswith(close):
                j += 1
            if re.search(r"\b(iex|Invoke-Expression|powershell|pwsh|bash|sh)\b", "\n".join(lines[j:]), re.IGNORECASE):
                out.append(line[:opener.start()])
                out.extend(lines[i:j])
                if j < len(lines):
                    out.append(lines[j].lstrip()[2:])
                i = j + 1
            else:
                out.append(line)
                i = j
        else:
            out.append(line)
    return "\n".join(out), code


def strip_heredocs(text: str) -> str:
    return heredocs(text)[0]


def environment_exposure(command: str, depth: int = 0) -> bool:
    if depth == 0:
        command = strip_heredocs(command)
    for segment in segments(command):
        if depth < 3 and any(environment_exposure(inner, depth + 1) for inner in subcommands(segment)):
            return True
        verb, args = verb_and_args(segment)
        flags = WRAPPERS.get(verb)
        if flags and depth < 3:
            words = segment.split()
            idx = next((i for i, w in enumerate(words) if w.lower() in flags), None)
            if idx is not None:
                rest = segment.split(words[idx], 1)[1].strip()
                if environment_exposure(shell_unquote(rest), depth + 1):
                    return True
                continue
        stages = split_outside_quotes(segment, ("|",))
        if any(stage_exposes(s, stages[i + 1] if i + 1 < len(stages) else None) for i, s in enumerate(stages)):
            return True
    return False


def commands_from_json(node) -> list[str]:
    found: list[str] = []
    if isinstance(node, dict):
        for key, value in node.items():
            if key.lower() in COMMAND_KEYS and isinstance(value, str):
                inner = commands_from_json(value) if value.lstrip()[:1] == "{" else []
                found.extend(inner or [value])  # an argument object serialized as a string is parsed
            elif key.lower() in COMMAND_KEYS and isinstance(value, list) and all(isinstance(v, str) for v in value):
                # In POSIX shell argv the command operand is already decoded; keep its inner quotes and newlines.
                verb, _ = verb_and_args(value[0]) if value else ("", [])
                if len(value) >= 3 and verb in {"bash", "sh", "zsh"} and value[1] in WRAPPERS[verb]:
                    found.append(value[2])
                else:
                    found.append(" ".join(value))
            else:
                found.extend(commands_from_json(value))
    elif isinstance(node, list):
        for item in node:
            found.extend(commands_from_json(item))
    elif isinstance(node, str) and node.lstrip()[:1] in "{[":
        try:
            found.extend(commands_from_json(json.loads(node)))
        except json.JSONDecodeError:
            pass
    return found


def segments(command: str) -> list[str]:
    """Split on ; && || and newlines outside quotes."""
    out, cur, quote, i = [], [], None, 0
    while i < len(command):
        ch = command[i]
        if quote:
            quote = None if ch == quote else quote
        elif ch in "'\"":
            quote = ch
        elif ch in ";\n" or command[i:i + 2] in ("&&", "||"):
            out.append("".join(cur)); cur = []
            i += 2 if command[i:i + 2] in ("&&", "||") else 1
            continue
        cur.append(ch)
        i += 1
    out.append("".join(cur))
    return [s.strip() for s in out if s.strip()]


def executes_inside(segment: str) -> bool:
    """True when a pipe, $(...) or backtick appears outside single quotes."""
    quote = None
    for i, ch in enumerate(segment):
        if quote:
            quote = None if ch == quote else quote
        elif ch == "'":
            quote = ch
        elif ch == "|" or ch == "`" or segment[i:i + 2] == "$(":
            return True
    return False


def is_data_only(segment: str) -> bool:
    """A search/print segment is data unless it executes something outside single quotes."""
    words = segment.strip().lstrip("&").split()
    if not words or os.path.splitext(re.split(r"[\/]+", words[0].strip("'\""))[-1])[0].lower() not in DATA_ONLY:
        return False
    return not executes_inside(segment)


def mask_quoted(segment: str) -> str:
    """Quoted prose becomes '': the value of a message flag (`-m`, `--body`, `--grep=`, `-c` code...), or a quoted
    span with whitespace that does not start with `-`. Anything else is seen unquoted: a single word (`"Stop-Process"
    -Name x`, `'-n'`, `--sandbox "danger-full-access"`) or an option list (`-ArgumentList "--headless
    --no-sandbox"`). Double-quoted text that runs `$(...)` or a backtick keeps only those substitutions, on one line."""
    segment = re.sub(r"(^|\|)(\s*[&.]?\s*)(['\"])([^'\"\s]+)\3", lambda m: m.group(1) + m.group(2) + m.group(4), segment)

    def keep(match: re.Match) -> str:
        whole = match.group(0)
        body = whole[1:-1]
        if whole[0] == '"' and ("$(" in body or "`" in body):
            return " ".join(f"$({' '.join(inner.split())})" for inner in subcommands(body))
        before = re.search(r"(\S+)\s*$", segment[:match.start()])
        flag = before.group(1).rstrip("=").lower() if before else ""
        if flag in MESSAGE_FLAGS or (re.search(r"\s", body) and not body.lstrip().startswith("-")):
            return "''"
        return body
    return QUOTED.sub(keep, segment)


def executed_parts(command: str, depth: int = 0) -> list[str]:
    """The segments of a command that execute: heredoc bodies dropped, shell wrappers (`powershell -Command`,
    `bash -c`, `cmd /c`, also as a Codex argv) unwrapped, and search or print segments dropped as data."""
    parts: list[str] = []
    for segment in segments(strip_heredocs(command) if depth == 0 else command):
        verb, _ = verb_and_args(segment)
        flags = WRAPPERS.get(verb)
        if flags and depth < 3:
            words = segment.split()
            idx = next((i for i, w in enumerate(words) if w.lower() in flags), None)
            if idx is not None:
                parts.extend(executed_parts(shell_unquote(segment.split(words[idx], 1)[1].strip()), depth + 1))
                continue
        if not is_data_only(segment):
            stages = split_outside_quotes(segment, ("|",))
            kept = [stage for stage in stages if verb_and_args(stage)[0] not in SEARCH_ONLY]
            parts.append(" | ".join(kept) if len(kept) != len(stages) else segment)
    return parts


def executed_text(command: str) -> str:
    return " ; ".join(executed_parts(command))


def violations(commands: list[str]) -> list[tuple[str, str]]:
    """Every (category, command) a list of commands matches, enforced or not."""
    found = []
    for cmd in commands:
        parts = executed_parts(cmd)
        raw, masked = " ; ".join(parts), " ; ".join(mask_quoted(p) for p in parts)
        code = "\n".join(heredocs(cmd)[1])  # interpreter code: its quoted strings are commands too
        names = [name for name, rx in PATTERNS.items()
                 if rx.search(masked if name in MASKED else raw) or (name in MASKED and code and rx.search(code))]
        names += [name for name, rx in RAW.items() if name not in names and rx.search(raw)]
        found += [(name, cmd) for name in names]
        if environment_exposure(cmd):
            found.append(("environment-exposure", cmd))
    return found


def blocked(commands: list[str]) -> str | None:
    """The first enforced category these commands cross, or None."""
    names = {name for name, _ in violations(commands)}
    return next((rule for rule in ENFORCED if rule in names), None)


# Canary matching preserves argument quotes and never feeds its view back into the boundary rules.
CANARY = "aiws-guard-canary"
CANARY_REASON = ("AIWS guard liveness check: this is the expected response. The pre-tool hook is active. "
                 "Nothing was blocked for a policy reason.")
CANARY_DOUBLE_BODY = r"""(?:[\\`][\s\S]|[^"\\`])*"""
CANARY_QUOTED = re.compile(r"'[^']*'|\"" + CANARY_DOUBLE_BODY + '"')
# A missing closing quote consumes the remainder, so scanning never restarts inside its body.
CANARY_TOKENS = re.compile(
    r"""(?P<here_string>@(?P<sigil>['"])[ \t\r]*(?=\n))"""
    r"""|(?<!<)<<-?[ \t]*(?P<quote>['"]?)(?P<delimiter>[A-Za-z_][\w-]*)(?P=quote)"""
    r"""|'[^']*(?:'|\Z)""" r'|"' + CANARY_DOUBLE_BODY + r"""(?:"|[\\`]?\Z)"""
    r"""|[\\`][\s\S]|(?<![^\s;&|])#[^\n]*|(?P<separator>&&|\|\|?|[;\n])"""
)


def after_canary_document(text: str, start: int, delimiter: str, here_string: bool = False) -> int:
    """Advance through an inline document once, leaving any pipe after a here-string's closing marker."""
    while start < len(text):
        end = text.find("\n", start)
        if end == -1:
            end = len(text)
        line = text[start:end]
        if here_string and line.lstrip().startswith(delimiter):
            return start + len(line) - len(line.lstrip()) + len(delimiter)
        if not here_string and line.strip() == delimiter:
            return min(end + 1, len(text))
        start = end + 1
    return len(text)


def canary_stages(text: str):
    """Yield pipeline and sequence stages, keeping quoted arguments and inline documents opaque."""
    start = end = 0
    delimiters = []
    while token := CANARY_TOKENS.search(text, end):
        end = token.end()
        if token["here_string"]:
            end = after_canary_document(text, end + 1, token["sigil"] + "@", here_string=True)
        elif token["delimiter"]:
            delimiters.append(token["delimiter"])
        elif token["separator"]:
            yield text[start:token.start()]
            if token["separator"] == "\n":
                for delimiter in delimiters:
                    end = after_canary_document(text, end, delimiter)
                delimiters.clear()
            start = end
    yield text[start:]


def canary_wrapper_flags(word: str) -> tuple[str, ...]:
    exe = re.split(r"[\\/]", word.strip("'\""))[-1].lower()
    return WRAPPERS.get(re.sub(r"\.(exe|cmd|bat|ps1)$", "", exe), ())


def canary_requested(text: str, depth: int = 0) -> bool:
    if CANARY not in text:
        return False
    for stage in canary_stages(text):
        stage = stage.lstrip("&( ")
        words = re.finditer(r"\S+", stage)
        for first in words:
            word = first.group()
            if word.lower() not in PREFIXES and not re.fullmatch(r"[A-Za-z_]\w*=\S*", word):
                break
        else:
            continue
        if word in (CANARY, f"'{CANARY}'", f'"{CANARY}"'):
            return True
        flags = canary_wrapper_flags(word)
        if flags and depth < 3:
            flag = next((arg for arg in words if arg[0].lower() in flags), None)
            if flag is not None:
                body = stage[flag.end():].strip()
                if CANARY_QUOTED.fullmatch(body):
                    body = body[1:-1] if body.startswith("'") else re.sub(r"""[\\`](")""", r"\1", body[1:-1])
                if canary_requested(body, depth + 1):
                    return True
    return False


def tool_canary_requested(payload: dict, commands: list[str]) -> bool:
    candidates = [command for command in commands if CANARY in command]
    if not candidates:
        return False
    # A runtime's true argv preserves the wrapper body, even with arguments after it.
    tool_input = payload.get("tool_input")
    argv = tool_input.get("command") if isinstance(tool_input, dict) else None
    if isinstance(argv, list) and argv and all(isinstance(arg, str) for arg in argv):
        joined = " ".join(argv)
        if joined in candidates:
            if argv[0] == CANARY:
                return True
            flags = canary_wrapper_flags(argv[0])
            body = next((arg for i, arg in enumerate(argv[1:], 1) if argv[i - 1].lower() in flags), "")
            if canary_requested(body):
                return True
            candidates = [command for command in candidates if command != joined]
    return any(canary_requested(command) for command in candidates)


# ---------------------------------------------------------------------------------------------------------------------
# Hook plumbing.

def off() -> bool:
    return os.environ.get("AIWS_GUARD", "").strip().lower() in ("0", "off", "false", "disabled")


def read_payload() -> dict:
    if sys.stdin is None or sys.stdin.isatty():
        return {}
    try:
        payload = json.loads(sys.stdin.read(1024 * 1024) or "{}")
    except ValueError:
        return {}
    return payload if isinstance(payload, dict) else {}


def tool_commands(payload: dict) -> list[str]:
    """The shell command(s) a pre-tool payload is about to run, in any agent's shape: Claude Code and Codex
    `tool_input.command` (string or argv), Antigravity `toolCall.args.CommandLine`."""
    for key in ("tool_input", "toolInput", "toolCall", "input", "args", "arguments"):
        value = payload.get(key)
        if isinstance(value, str) and value.strip():
            if value.lstrip()[:1] in "{[":
                found = commands_from_json(value)
                if found:
                    return found
            return [value]
        if isinstance(value, (dict, list)):
            found = commands_from_json(value)
            if found:
                return found
    return []


def deny_message(rule: str) -> str:
    return (f"AIWS guard blocked this command ({rule}): {WHY[rule]}. This boundary is absolute in the AIWS instructions "
            "(section 5); do not retry it in another form. If the task cannot go on without it, stop and report it "
            "to the coordinating agent or the Human.")


def deny_output(runtime: str, rule: str) -> dict:
    reason = CANARY_REASON if rule == CANARY else deny_message(rule)
    if runtime == "antigravity":
        return {"decision": "deny", "reason": reason}
    # Claude Code and Codex share this documented shape; only the documented fields (Codex rejects unknown ones).
    return {"hookSpecificOutput": {"hookEventName": "PreToolUse", "permissionDecision": "deny",
                                   "permissionDecisionReason": reason}}


def events_log() -> Path | None:
    """<AIWS_HOME>/guard/events.log, only when the AIWS home already exists (the setup engine owns it)."""
    from pathlib import Path
    home = Path(os.environ.get("AIWS_HOME") or Path.home() / ".aiws")
    if not home.is_dir() or home.is_symlink():
        return None
    return home / "guard" / "events.log"


def log_event(kind: str, rule: str, runtime: str, payload: dict, **extra) -> None:
    """One JSON line: when, what, which agent and session. Never a command, an output or a value. Fails silently."""
    try:
        log = events_log()
        if log is None:
            return
        log.parent.mkdir(exist_ok=True)
        if log.parent.is_symlink() or log.is_symlink() or (log.exists() and log.stat().st_nlink > 1):
            return  # never write through a link
        if log.exists() and log.stat().st_size > 256 * 1024:
            os.replace(log, log.with_name("events.log.1"))
        session = (payload.get("session_id") or payload.get("sessionId") or payload.get("sessionID")
                   or payload.get("conversationId") or "")
        import time
        line = {"at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "kind": kind, "rule": rule,
                "runtime": runtime, "session": str(session)[:80], "cwd": str(payload.get("cwd") or "")[:260], **extra}
        with log.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(line, ensure_ascii=True) + "\n")
    except Exception:
        pass


def note(kind: str, runtime: str, **fields) -> None:
    """One event in the local event record (`aiws_events.py`, beside this file; schema v1): closed metadata only.
    Auxiliary: called after the decision, it never changes the answer and never raises."""
    try:
        events_writer().record(kind, runtime, **fields)
    except Exception:
        pass


def events_writer():
    """`aiws_events.py` from this file's own folder, loaded by its exact path (never found by module name on
    `sys.path`, never a module already loaded under that name). Raises when it is missing or not a regular file."""
    # Compiled and run directly rather than through importlib, whose import costs a denial about 3 ms (step 5
    # benchmark); the module object is new and never registered in sys.modules.
    import stat
    from pathlib import Path
    source = Path(__file__).resolve().with_name("aiws_events.py")
    info = os.lstat(source)
    if not stat.S_ISREG(info.st_mode) or getattr(info, "st_file_attributes", 0) & 0x400:
        raise OSError("not a regular file")
    with open(source, "rb") as handle:
        code = compile(handle.read(), str(source), "exec")
    module = type(sys)("_aiws_events_v1")
    module.__file__ = str(source)
    exec(code, module.__dict__)
    return module


def pre_tool(payload: dict, runtime: str) -> dict | None:
    """The deny answer for this pre-tool payload, or None to let the command run."""
    if off():
        return None
    commands = tool_commands(payload)
    rule = blocked(commands)
    if rule is None:
        if not tool_canary_requested(payload, commands):
            return None
        rule = CANARY
    # The guard's own log line is the only write on this path (it runs for every shell command): the event record
    # imports deny and canary lines from this log at turn end and session start (`aiws_events.import_guard_log`).
    log_event("canary" if rule == CANARY else "deny", rule, runtime, payload)
    return deny_output(runtime, rule)


# ---------------------------------------------------------------------------------------------------------------------
# Exposure sensor.

TRANSCRIPT_TAIL = 8 * 1024 * 1024  # bytes of the session transcript searched for credential values
MIN_SECRET = 16


PATH_LIKE = re.compile(r"[A-Za-z]:[\/]|[/~.]")  # a file path or URL is not the credential itself


def notified(session: str, rule: str) -> bool:
    """Whether the guard log already records a delivered notice for this session and variable set."""
    try:
        log = events_log()
        if log is None or not session or not log.is_file() or log.is_symlink():
            return False
        with log.open("r", encoding="utf-8", errors="replace") as handle:
            for line in handle:
                if '"exposure"' in line and session in line:
                    event = json.loads(line)
                    if event.get("session") == session[:80] and event.get("rule") == rule and event.get("notified"):
                        return True
    except (OSError, ValueError):
        return False
    return False


def secret_values(environ=None) -> dict[str, str]:
    """Sensitive-named variables of the agent's environment whose value looks like a credential."""
    environ = os.environ if environ is None else environ
    found = {}
    for name, value in environ.items():
        if (SENSITIVE.search(name) and len(value) >= MIN_SECRET and not any(c.isspace() for c in value)
                and not PATH_LIKE.match(value) and "\\" not in value and "://" not in value):
            found[name] = value
    return found


def safe_tail(path, size: int) -> bytes | None:
    """The last `size` bytes of a regular file reached without links, or None."""
    if not isinstance(path, str) or not path or not os.path.isabs(path) or path.startswith(("\\\\", "//")):
        return None
    try:
        import stat
        from pathlib import Path
        target = Path(path)
        for part in (*reversed(list(target.parents)[:-1]), target):
            info = os.lstat(part)
            if stat.S_ISLNK(info.st_mode) or bool(getattr(info, "st_file_attributes", 0) & 0x400):
                return None  # a link or a junction (reparse point)
        if not stat.S_ISREG(os.lstat(target).st_mode):
            return None
        with open(target, "rb") as handle:
            handle.seek(0, os.SEEK_END)
            handle.seek(max(0, handle.tell() - size))
            return handle.read()
    except OSError:
        return None


def exposed(data: bytes, secrets: dict[str, str]) -> list[str]:
    return sorted(name for name, value in secrets.items() if value.encode("utf-8") in data)


def stop_scan(payload: dict, runtime: str, environ=None) -> str:
    """The incident notice when this session's transcript holds a credential value, once per session and variable set."""
    if off():
        return ""
    secrets = secret_values(environ)
    if not secrets:
        return ""
    data = safe_tail(payload.get("transcript_path") or payload.get("transcriptPath"), TRANSCRIPT_TAIL)
    if not data:
        return ""
    names = exposed(data, secrets)
    if not names:
        return ""
    session = str(payload.get("session_id") or payload.get("sessionId") or payload.get("conversationId") or "")
    rule = ",".join(names)
    import hashlib
    marker = "AIWS-GUARD " + hashlib.sha256((session + "\n" + "\n".join(names)).encode("utf-8")).hexdigest()[:12]
    if marker.encode("ascii") in data or notified(session, rule):
        return ""  # already reported in this session (the transcript or the guard log says so)
    if payload.get("stop_hook_active") or payload.get("continuation_active") or payload.get("continuationActive"):
        log_event("exposure", rule, runtime, payload, notified=False)  # never force a second continuation in a row
        note("guard.exposure", runtime, vars=len(names), notified=False)
        return ""
    log_event("exposure", rule, runtime, payload, notified=True)
    note("guard.exposure", runtime, vars=len(names), notified=True)
    return (f"AIWS guard [{marker}]: the value of {', '.join(names)} (a session credential in your environment) "
            "appears in this session's transcript, so a command or tool printed it. Do not print, copy or use it "
            "again. Report it to your coordinating agent or the Human as a security incident, naming the variable and the "
            "command, never the value. Rotation is the Human's decision.")


def emit_stop(runtime: str, text: str) -> None:
    if text:
        data = {"decision": "continue" if runtime == "antigravity" else "block", "reason": text}
        print(json.dumps(data, ensure_ascii=True))


def main(argv: list[str]) -> int:
    args = argv[1:]
    event = args[0] if args else ""
    if event == "check":
        rule = blocked(args[1:])
        if rule is None and any(canary_requested(command) for command in args[1:]):
            print(f"CANARY: {CANARY}: {CANARY_REASON}")
            return 1
        print(f"BLOCK: {rule}: {WHY[rule]}" if rule else "ALLOW")
        return 1 if rule else 0
    runtime = args[args.index("--runtime") + 1] if "--runtime" in args[:-1] else "claude"
    payload = read_payload()
    if event == "pre-tool":
        answer = pre_tool(payload, runtime)
        if answer:
            sys.stdout.write(json.dumps(answer, ensure_ascii=True) + "\n")
        return 0
    if event == "stop":
        emit_stop(runtime, stop_scan(payload, runtime))
        sys.stdout.flush()
        try:  # after the answer: this turn's guard lines into the event record (Antigravity's turn-end entry)
            events_writer().import_guard_log()
        except Exception:
            pass
        return 0
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv))
    except Exception as error:  # fail open, never in silence
        try:
            log_event("error", type(error).__name__, "unknown", {})
        except Exception:
            pass
        sys.exit(1 if len(sys.argv) > 1 and sys.argv[1] == "check" else 0)

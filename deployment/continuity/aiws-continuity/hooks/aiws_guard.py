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
and their common variants; a determined actor can still write a script that reads the environment. Quoted text is data
only when it provably cannot run: a heredoc read by a data command, a Python heredoc made of an allowlist of inert
operations, an escaped substitution in a message, or an environment listing reduced to counts or names before it is
shown. Anything else stays blocked. The structural fix,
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
                       r"|\benv:\\?\*?\s*\)\.Values?\b"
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
HEREDOC = re.compile(r"(?<!<)<<(?!<)-?\s*(\\?)(['\"]?)([A-Za-z_][\w-]*)\2")
SHELL_FED = re.compile(r"(^|[|;&(]\s*)(bash|sh|zsh|pwsh|powershell|cmd)(\.exe)?\b", re.IGNORECASE)
# Words that open a group or a clause in front of the command itself: `{ env; }`, `then cat <<EOF`, `! env`.
OPENERS = re.compile(r"^(?:\s*(?:[(&!]|\{(?=\s)|(?:if|then|elif|else|while|until|do)(?=\s)))+\s*")
# A command that can run text it is given. When one appears outside quotes, nothing that reaches it is called data.
RUNS_TEXT = re.compile(r"(?:^|[\s;&|(]|/bin/)(?:bash|sh|zsh|dash|ksh|fish|pwsh|powershell|cmd|eval|source|iex|"
                       r"Invoke-Expression|ssh|xargs|su)(?:\.exe)?(?=$|[\s;&|)<>])|(?:^|[;&|]\s*)\.\s+\S",
                       re.IGNORECASE | re.MULTILINE)
POWERSHELL = re.compile(r"env:|\b[A-Za-z]+-[A-Za-z]+\b|\b(gci|dir|ls|gc)\b", re.IGNORECASE)
MESSAGE_VALUE = re.compile(r"\s(?:-m|--message|--body|--title|--subject|--spec|--question|--notes|--description|--comment)"
                           r"(?=\s|=|'')")
RUNS_ARGUMENT = re.compile(r"\s(?:-c|-x|--exec|foreach|filter-branch|bisect|alias|terminal)(?=\s|=|$)")
PIPED_TO_PROGRAM = re.compile(r"(?<!\|)\|(?!\|)&?\s*(?:\S*/)?(?:python(?:3(?:\.\d+)?)?|node|perl|ruby)\b")
# Listed names that the same command can turn back into values.
INDIRECT = re.compile(r"\$\{!|\bprintenv\s+[\"']?\$")
GROUP_TO_SHELL = re.compile(r"(?:\}|\)|\bdone\b|\bfi\b|\besac\b)\s*\|(?!\|)\s*(?:sudo\s+)?"
                            r"(?:bash|sh|zsh|pwsh|powershell|python3?|node)\b")

# A Python program fed by a quoted heredoc is data when it only edits and prints text: every name, attribute, import and
# statement is in these lists, so it has no way to start a process or read the environment.
PY_STDIN = re.compile(r"\s*(?:PYTHON(?:UTF8|IOENCODING|DONTWRITEBYTECODE)=\S*\s+)*(?:[^\s;&|]*/)?python(?:3(?:\.\d+)?)?"
                      r"(?:\.exe)?(?:\s+-[BIuSE]+)*(?:\s+-(?:\s[^|;&<>`()]*)?)?\s*")
PY_NODES = ("Module Expr Assign AugAssign AnnAssign For While If With withitem Try ExceptHandler Raise Assert Pass Break "
            "Continue Return Global Import ImportFrom alias FunctionDef arguments arg Lambda Call keyword Name Constant "
            "JoinedStr FormattedValue Attribute Subscript Slice List Tuple Dict Set ListComp SetComp DictComp GeneratorExp "
            "comprehension BinOp BoolOp UnaryOp Compare IfExp Starred expr_context operator boolop unaryop cmpop")
PY_MODULES = {"json", "pathlib", "re", "sys", "textwrap"}
PY_FROM = {("pathlib", "Path"), ("textwrap", "dedent")}
PY_BUILTINS = set(("abs all any bool bytes chr dict enumerate filter float int isinstance iter len list map max min next "
                   "open ord print range repr reversed round set sorted str sum tuple zip AssertionError Exception "
                   "FileNotFoundError IndexError KeyError OSError RuntimeError SystemExit ValueError").split())
# No `format`: a format string can walk from an object to `sys.modules` and the environment.
PY_ATTRIBUTES = set((
    "add append argv as_posix capitalize close compile copy count decode dedent dump dumps encode end endswith escape "
    "exists exit expandtabs extend find findall finditer fullmatch get glob group groupdict groups indent index insert "
    "is_dir is_file isdigit isspace items iterdir join joinpath keys ljust load loads lower lstrip match mkdir name open "
    "parent parents partition pop read read_bytes read_text readline readlines relative_to remove removeprefix "
    "removesuffix replace resolve reverse rfind rglob rindex rjust rpartition rsplit rstrip search setdefault sort span "
    "split splitlines start startswith stderr stdin stdout stem strip sub subn suffix title update upper values with_name "
    "with_suffix write write_bytes write_text writelines zfill DOTALL I IGNORECASE M MULTILINE S Path").split())

# Environment listings that show no value: what follows the listing only counts lines or keeps the names.
NAME_SED = re.compile(r"s([/|#,])=\.\*\$?\1\1g?p?")
NAME_PATTERNS = {"^[^=]*", "^[^=]+", "^[^=]*=?"}
PS_NAMES = re.compile(r"(?:Select-Object|select)\s+(?:-(?:ExpandProperty|Property)\s+)?(?:Name|Key)(?:\s+-First\s+\d+)?"
                      r"|(?:ForEach-Object|foreach|%)\s+(?:Name|Key)|Measure-Object|measure"
                      r"|(?:Format-Table|ft|Format-List|fl|Format-Wide|fw)\s+(?:-Property\s+)?(?:Name|Key)", re.IGNORECASE)
PS_SORT = re.compile(r"(?:Sort-Object|sort)(?:\s+(?:Name|Key))?", re.IGNORECASE)
PS_AFTER_NAMES = {"sort-object", "sort", "measure-object", "measure", "select-string", "sls", "findstr", "out-string",
                  "out-file", "set-content"}
NAMES_PRINT = re.compile(r"\bprint\(\s*(?:(['\"])\\n\1\.join\(\s*)?(?:sorted|list|len)\(\s*os\.environ(?:\.keys\(\))?"
                         r"\s*\)\s*\)?\s*\)")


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


def command_stage(stage: str) -> str:
    """The stage without what only surrounds its command: group and clause openers, closing parentheses, and runners
    such as `timeout 5` or `busybox`."""
    stage = OPENERS.sub("", stage.strip())
    stage = re.sub(r"^(?:(?:timeout|stdbuf|busybox|nice|setsid|sudo)(?:\s+-\S+(?:\s+\d+)?)*(?:\s+\d+(?:\.\d+)?[smhd]?)?"
                   r"\s+(?=[\w/\\'\"]))+", "", stage)
    stage = stage.rstrip()  # closing `)` and ` }`, taken one by one: a regex here is quadratic on long blank runs
    while stage.endswith(")") or (stage.endswith("}") and stage[-2:-1].isspace()):
        stage = stage[:-1].rstrip()
    return stage


def without_redirects(args: list[str]) -> list[str]:
    """The arguments of a listing command with its redirections removed: `env > file` still lists everything."""
    words = [w for a in args for w in ([a] if re.match(r"(?:\d|&)?[<>]|[^'\"]*['\"]", a)
                                       else re.split(r"(?<=[\w-])(?=>)", a))]
    out, skip = [], False
    for word in words:
        if word.startswith("#"):  # a comment: `env # why` still lists everything
            break
        if skip:
            skip = False
            continue
        redirect = re.fullmatch(r"(?:\d|&)?(?:>>?|<)\|?(&\d+|&-)?(.*)", word)
        if redirect:
            skip = not redirect.group(1) and not redirect.group(2)
        else:
            out.append(word)
    return out


def shell_listing(stage: str) -> tuple[str, list[str]] | None:
    """(verb, arguments) when the stage prints shell variables or the environment: env, printenv, set, export."""
    stage = re.sub(r"^(env|printenv|set|export|declare|typeset)(?=[<>])", r"\1 ", command_stage(stage))
    verb, args = verb_and_args(stage)
    args = without_redirects(args)
    if verb in ("env", "printenv"):
        if verb == "env":  # the operand of -u and -C is not a command to run
            args = [a for i, a in enumerate(args) if a not in ("-u", "-C", "--unset", "--chdir")
                    and (not i or args[i - 1] not in ("-u", "-C", "--unset", "--chdir"))]
        names = [a for a in args if not a.startswith("-") and "=" not in a]
        if verb == "env":
            dumps = not names and not any("=" in a for a in args if not a.startswith("--unset="))
        else:
            dumps = not names or any(SENSITIVE.search(n) for n in names)
    elif verb == "set":
        dumps = not args or (len(args) == 1 and not args[0].startswith(("-", "+")))
    elif verb in ("export", "declare", "typeset"):
        flags = [a for a in args if a.startswith("-")]
        names = [a for a in args if not a.startswith("-")]
        listing = all(re.fullmatch(r"-[pxg]+", f) for f in flags)
        dumps = listing and (not names or (any("p" in f for f in flags) and any(SENSITIVE.search(n) for n in names)))
    else:
        return None
    return (verb, args) if dumps else None


def stage_exposes(stage: str, next_stage: str | None, listed_only: bool = False, message: bool = False) -> bool:
    verb, args = verb_and_args(command_stage(stage))
    if verb in SEARCH_ONLY:
        return False
    # In a message, quoted words only name code; a substitution among them is judged by itself.
    said = QUOTED.sub("''", stage) if message else stage
    code = NAMES_PRINT.sub("", said)
    # `ls -l /proc/1/environ` shows the file's metadata, not its content; handed to `xargs`, its path could be read.
    if listed_only and verb in ("ls", "stat", "test", "["):
        code = re.sub(r"/proc/[\w$]+/environ\b", "", code)
    if CODE_BULK.search(code) or CODE_SECRET.search(said):
        return True
    if shell_listing(stage):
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
    visible = PRESENCE.sub("", unquoted_text(stage))
    expanded = [next(g for g in m.groups() if g) for m in EXPANSION.finditer(visible)]
    sensitive = any(SENSITIVE.search(n) for n in expanded)
    if verb in PRINTERS:
        return sensitive
    # PowerShell prints a bare expression: `$env:X_TOKEN` or `$env:X_TOKEN | ...`.
    return bool(re.fullmatch(r"\(?\s*\$(\{env:\w+\}|env:\w+)\s*\)?", stage.strip())) and sensitive


def words_of(stage: str) -> tuple[str, list[str]]:
    """Verb and arguments as a POSIX shell reads them, so a quoted `"x -c"` is one argument and not a flag."""
    import shlex
    stage = re.sub(r"\s[12]?>\s*(?:&[12]|/dev/null)(?=$|\s|\))", " ", command_stage(stage))
    try:
        words = shlex.split(stage)
    except ValueError:
        return "", []
    return (words[0].lower(), words[1:]) if words else ("", [])


def redirects(stage: str) -> bool:
    bare = QUOTED.sub("", re.sub(r"\s2>\s*(?:&1|/dev/null)", " ", stage))
    return ">" in bare or "<" in bare


def grep_flags(args: list[str]) -> tuple[set[str], list[str]]:
    flags, operands, i = set(), [], 0
    while i < len(args):
        word = args[i]
        i += 1
        if word == "--":
            operands += args[i:]
            break
        if word.startswith("--"):
            flags.add(word.split("=")[0])
            i += word in ("--regexp", "--file")
        elif word.startswith("-") and len(word) > 1:
            for at, letter in enumerate(word[1:], 1):
                flags.add(letter)
                if letter in "efmABCdD":  # the rest of the word, or the next one, is this flag's value
                    i += at == len(word) - 1
                    break
        else:
            operands.append(word)
    return flags, operands


def counts_only(verb: str, args: list[str]) -> bool:
    if verb == "grep":
        return bool(grep_flags(args)[0] & {"c", "q", "--count", "--quiet", "--silent"})
    return verb == "wc" and all(re.fullmatch(r"-[lcwm]+|--(lines|bytes|chars|words)", a) for a in args)


def names_only(verb: str, args: list[str]) -> bool:
    """True when this filter keeps only the variable name of each `NAME=value` line."""
    if verb == "cut":
        text = " ".join(args)
        rest = re.sub(r"(?:-d ?=|--delimiter==|-f ?1(?!\S)|--fields=1(?!\S)|-[sz](?!\S))", "", text)
        return not rest.strip() and bool(re.search(r"-d ?=|--delimiter==", text)) and bool(
            re.search(r"(-f ?|--fields=)1(?!\S)", text))
    if verb == "sed":
        scripts = [a for a in args if a not in ("-E", "-n", "-r", "-z", "-e")]
        return len(scripts) == 1 and bool(NAME_SED.fullmatch(scripts[0]))
    if verb == "awk":
        program = [a for a in args if a not in ("-F=", "-F", "=")]
        return (("-F=" in args) or ("-F" in args and "=" in args)) and len(program) == 1 and bool(
            re.fullmatch(r"\s*\{\s*print\s+\$1\s*;?\s*\}\s*", program[0]))
    if verb == "grep":
        flags, operands = grep_flags(args)
        return "o" in flags and flags <= set("oEPz") and len(operands) == 1 and operands[0] in NAME_PATTERNS
    return False


def multiline_environment() -> bool:
    """A line filter cannot tell the second line of a value from a name. The hook shares the agent's environment, so
    it can tell whether such a value exists (exported shell functions are not credentials)."""
    return any("\n" in value for name, value in os.environ.items() if not name.startswith("BASH_FUNC_"))


def shows_no_value(stage: str, rest: list[str], captured: bool) -> bool:
    """True when the listing in `stage` is reduced to counts, or to names, before anything can show a value. Names
    that are captured by `$(...)` or handed to another command could be used to print each value, so they count as a
    dump."""
    listing = shell_listing(stage)
    if not listing:
        verb, args = verb_and_args(command_stage(stage))
        if verb not in LISTERS or not any(a.strip("'\"").lower().startswith("env:") for a in args) or captured:
            return False
        if redirects(stage):
            return False
        for i, later in enumerate(rest):
            if PS_NAMES.fullmatch(command_stage(later)):
                return all(verb_and_args(command_stage(s))[0] in PS_AFTER_NAMES for s in rest[i + 1:])
            if not PS_SORT.fullmatch(command_stage(later)):
                return False
        return False
    if redirects(stage):
        return False
    nul = any(a in ("-0", "--null") for a in listing[1])
    for i, later in enumerate(rest):
        verb, args = words_of(later)
        if counts_only(verb, args):
            return True
        if redirects(later) and not names_only(verb, args):
            return False
        if names_only(verb, args):
            if nul and not ({"-z", "--zero-terminated"} & set(args)):
                return False
            pure = {"grep", "sort", "uniq", "head", "tail", "wc", "column", "nl", "tr", "cat"}
            return (not captured and (nul or not multiline_environment())
                    and all(words_of(s)[0] in pure for s in rest[i + 1:]))
        passes = (verb == "grep"
                  or (verb == "sort" and all(re.fullmatch(r"-[urfz]+", a) for a in args))
                  or (verb == "uniq" and all(a.startswith("-") for a in args))
                  or (verb in ("head", "tail") and all(re.fullmatch(r"-n?\d*|\d+", a) for a in args)))
        if not passes:
            return False
    return False


def subcommands(text: str, literal: bool = False) -> list[str]:
    """The bodies of `$(...)` and backtick substitutions outside single quotes. With `literal` (a message no shell
    will run again), a substitution escaped inside double quotes is text."""
    found, quote, i = [], None, 0
    while i < len(text):
        ch = text[i]
        follow = text[i + 1:i + 2]
        if quote == "'":
            quote = None if ch == "'" else quote
        elif ch == "\\" and follow and follow in "\\'\"":
            i += 2
            continue
        elif ch == "\\" and literal and quote == '"' and follow == "`":
            i += 2
            continue
        # PowerShell does not escape with a backslash, so `dir\$(...)` and PowerShell code still execute.
        elif (ch == "\\" and literal and quote == '"' and text.startswith("$(", i + 1)
              and not re.match(r"[\w.:~)}\]]", text[i - 1:i])
              and 0 <= (close := text.find(")", i, i + 500))
              and not POWERSHELL.search(text[i + 3:close])):
            i += 2
            continue
        elif ch == '"':
            quote = None if quote else '"'
        elif ch == "'" and not quote:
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


def message_segment(segment: str) -> bool:
    """A segment that only prints, searches for or sends its text: nothing in it runs the text a second time."""
    verb, _ = verb_and_args(command_stage(segment))
    if len(split_outside_quotes(segment, ("|",))) != 1:
        return False
    if verb in ("git", "gh", "glab", "orca"):  # only as the value of a message, never `--exec` or a typed terminal
        bare = QUOTED.sub("''", segment)
        return bool(MESSAGE_VALUE.search(bare)) and not RUNS_ARGUMENT.search(bare)
    return verb in PRINTERS or verb in SEARCH_ONLY


def keeps_literals(command: str) -> bool:
    return not RUNS_TEXT.search(QUOTED.sub("''", command))


def expansions(body: str) -> list[str]:
    """What the shell runs or prints inside a heredoc whose delimiter is unquoted, as commands to judge. Quotes do
    not protect anything there."""
    found, i = [], 0
    while i < len(body):
        if body[i] == "\\":
            i += 2
            continue
        if body.startswith("$(", i):
            depth, j = 1, i + 2
            while j < len(body) and depth:
                depth += {"(": 1, ")": -1}.get(body[j], 0)
                j += 1
            found.append(body[i + 2:j - 1])
            i = j
            continue
        if body[i] == "`" and body.find("`", i + 1) > i:
            j = body.find("`", i + 1)
            found.append(body[i + 1:j])
            i = j + 1
            continue
        variable = re.compile(r"\$\{?!?([A-Za-z_]\w*)").match(body, i)
        if variable and SENSITIVE.search(variable.group(1)):
            found.append(f"\necho ${variable.group(1)}")
        i += 1
    # A substitution that starts with `-` names no program (a flag in a Markdown code span).
    return [text[1:] if text.startswith("\n") else f": $({text})"
            for text in found if not text.lstrip(" ").startswith("-")]


def inert_python(source: str) -> bool:
    """True when this program can only work on text and files: see the PY_* lists. Anything unknown is False."""
    import ast
    import builtins
    # A coding line makes Python decode the file differently from what is read here.
    if re.match(r"(?:.*\n)?[ \t\f]*#.*?coding[:=]", source):
        return False
    try:
        nodes = list(ast.walk(ast.parse(source)))
    except (SyntaxError, ValueError, RecursionError, MemoryError):
        return False
    allowed = tuple(getattr(ast, name) for name in PY_NODES.split())
    bound = {n.id for n in nodes if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store)}
    bound |= {n.name for n in nodes if isinstance(n, (ast.FunctionDef, ast.ExceptHandler)) and n.name}
    bound |= {n.arg for n in nodes if isinstance(n, ast.arg)}
    imported = set()
    for node in nodes:
        if isinstance(node, ast.Import):
            if any(a.name not in PY_MODULES for a in node.names):
                return False
            imported |= {a.asname or a.name for a in node.names}
        elif isinstance(node, ast.ImportFrom):
            if node.level or any((node.module, a.name) not in PY_FROM for a in node.names):
                return False
            imported |= {a.asname or a.name for a in node.names}
    # A script that rebinds a built-in name could still reach the real one, so it is not judged inert.
    if any(name.startswith("__") or hasattr(builtins, name) for name in bound | imported):
        return False
    for node in nodes:
        if not isinstance(node, allowed):
            return False
        if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load):
            if node.id not in bound | imported | PY_BUILTINS:
                return False
        elif isinstance(node, ast.Attribute):
            if node.attr not in PY_ATTRIBUTES or not isinstance(node.ctx, ast.Load):
                return False
        elif isinstance(node, ast.FunctionDef) and node.decorator_list:
            return False
        elif isinstance(node, ast.Constant) and isinstance(node.value, (str, bytes)):
            if ("/proc" if isinstance(node.value, str) else b"/proc") in node.value:
                return False
    return True


def python_data(line: str, here: re.Match, body: list[str], before: str, outer: str) -> bool:
    """True when this heredoc is the source of an inert Python program and its output is not run."""
    if not PY_STDIN.fullmatch(re.split(r"[;&|]", line[:here.start()])[-1]):
        return False
    after = QUOTED.sub("''", line[here.end():])
    piped = [verb_and_args(part)[0] for part in re.split(r"(?<!\|)\|(?!\|)", after)[1:]]
    if ">(" in after or any(v not in ("head", "tail", "wc", "grep", "sort", "uniq", "cat", "tee") for v in piped):
        return False
    before = QUOTED.sub("''", before)
    if before.count("(") != before.count(")") or before.count("`") % 2 or RUNS_TEXT.search(QUOTED.sub("''", outer)):
        return False
    tabs = "<<-" in line
    return inert_python("\n".join(x.lstrip("\t") if tabs else x for x in body))


def outside_heredocs(lines: list[str]) -> str:
    out, i = [], 0
    while i < len(lines):
        out.append(lines[i])
        here = HEREDOC.search(lines[i])
        i += 1
        if here:
            while i < len(lines) and lines[i].strip() != here.group(3):
                i += 1
    return "\n".join(out)


def heredocs(text: str) -> tuple[str, list[str]]:
    """The command text with data bodies dropped, and the bodies an interpreter executes as code.

    A heredoc read by a data sink (`git`, `gh`, `cat`, `orca`... and not piped to a shell) is data: dropped, except the
    substitutions an unquoted delimiter lets the shell run. A quoted heredoc that is an inert Python program is data
    too. One read by a shell (`bash <<EOF`, `cat <<EOF | sh`) stays as commands. One read by any other program
    (`python -`, `node`) stays and is also returned as code, which the flag rules check unmasked. A PowerShell
    here-string is data unless a later line runs it (`iex`, `Invoke-Expression`, a shell): then its markers are removed
    so its lines are commands."""
    lines, out, code, i = text.split("\n"), [], [], 0
    outer = outside_heredocs(lines) if "<<" in text else text
    grouped = bool(GROUP_TO_SHELL.search(outer))
    bare = QUOTED.sub("''", outer) if "<<" in text else ""
    runs_later = bool(RUNS_TEXT.search(bare) or PIPED_TO_PROGRAM.search(bare))
    while i < len(lines):
        line = lines[i]
        i += 1
        here = HEREDOC.search(line)
        opener = re.search(r"@(['\"])\s*$", line)
        if here:
            out.append(line)
            before_reader = re.split(r"\$\(|[|;&(]", line[:here.start()])[-1]
            reader, _ = verb_and_args(OPENERS.sub("", before_reader))
            # `{ cat <<EOF ...; } 2>&1 | sh`: behind a brace or keyword, any way to run text in the command counts.
            run_later = grouped or (runs_later and OPENERS.match(before_reader) is not None)
            shell = reader in WRAPPERS or SHELL_FED.search(line[here.end():])
            piped = [verb_and_args(stage)[0] for stage in line[here.end():].split("|")[1:]]
            readers = [verb for verb in piped if verb and verb not in DATA_SINKS and verb not in SEARCH_ONLY]
            if readers:
                reader = readers[0]  # `cat <<EOF | python - | tee x`: the first program that is not a sink reads it
            j = i
            while j < len(lines) and lines[j].strip() != here.group(3):
                j += 1
            quoted = bool(here.group(1) or here.group(2))
            literal_patch = reader == "apply_patch" and quoted and not piped
            if (reader in DATA_SINKS or literal_patch) and not shell and not run_later:
                if not quoted:
                    out.extend(expansions("\n".join(lines[i:j])))
                i = j
            elif not shell or verb_and_args(re.split(r"[;&|]", line[:here.start()])[-1])[0].startswith("python"):
                # `python - <<EOF | sh` runs the program and then what it prints: both are code.
                before = "\n".join(out[:-1] + [line[:here.start()]])
                # Only the exact terminator ends the program, as in the shell.
                last = lines[j] if j < len(lines) else None
                ended = last is not None and (last.lstrip("\t") if "<<-" in line else last).rstrip("\r") == here.group(3)
                if quoted and ended and not grouped and python_data(line, here, lines[i:j], before, outer):
                    i = j
                else:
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


def jobs(segment: str) -> list[str]:
    """A segment split at a background `&`, leaving redirections such as `2>&1` whole."""
    held = re.sub(r"(?<=[<>|])&|&(?=>)", "\x00", segment)
    return [part.replace("\x00", "&") for part in split_outside_quotes(held, ("&",))]


def environment_exposure(command: str, depth: int = 0, captured: bool = False, literal: bool = True) -> bool:
    if depth == 0:
        command = strip_heredocs(command)
        literal = keeps_literals(command)
        captured = bool(INDIRECT.search(command))
    for segment in segments(command):
        data = literal and message_segment(segment)
        if depth < 3 and any(environment_exposure(inner, depth + 1, True, literal)
                             for inner in subcommands(segment, data)):
            return True
        for job in jobs(segment):
            words = job.split()
            verb, _ = verb_and_args(command_stage(job))
            flags = WRAPPERS.get(verb)
            if depth < 3 and (flags or verb == "eval"):
                idx = next((i for i, w in enumerate(words) if w.lower() in (flags or ("eval",))), None)
                if idx is not None:
                    rest = job.split(words[idx], 1)[1].strip()
                    if environment_exposure(shell_unquote(rest), depth + 1, captured, False):
                        return True
                    continue
            stages = split_outside_quotes(job, ("|",))
            for i, stage in enumerate(stages):
                following = stages[i + 1] if i + 1 < len(stages) else None
                listed_only = i == 0 and all(verb_and_args(command_stage(s))[0] in ("cut", "head", "tail", "grep", "wc")
                                             for s in stages[1:])
                if (stage_exposes(stage, following, listed_only, data)
                        and not shows_no_value(stage, stages[i + 1:], captured)):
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


def mask_quoted(segment: str, literal: bool = False) -> str:
    """Quoted prose becomes '': the value of a message flag (`-m`, `--body`, `--grep=`, `-c` code...), or a quoted
    span with whitespace that does not start with `-`. Anything else is seen unquoted: a single word (`"Stop-Process"
    -Name x`, `'-n'`, `--sandbox "danger-full-access"`) or an option list (`-ArgumentList "--headless
    --no-sandbox"`). Double-quoted text that runs `$(...)` or a backtick keeps only those substitutions, on one line."""
    segment = re.sub(r"(^|\|)(\s*[&.]?\s*)(['\"])([^'\"\s]+)\3", lambda m: m.group(1) + m.group(2) + m.group(4), segment)

    message = literal and message_segment(segment)

    def keep(match: re.Match) -> str:
        whole = match.group(0)
        body = whole[1:-1]
        if whole[0] == '"' and ("$(" in body or "`" in body):
            runs = subcommands(whole, message)
            if runs:
                return " ".join(f"$({' '.join(inner.split())})" for inner in runs)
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
        literal = keeps_literals(strip_heredocs(cmd))
        raw, masked = " ; ".join(parts), " ; ".join(mask_quoted(p, literal) for p in parts)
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

# AIEWS 0.9.302: what AIEWS adds to a session, before and after

Measured on the reference Windows 11 workstation (Python 3.13, Claude Code 2.1.330, Codex 0.171.0) on 2026-11-23 with
`tools/measure_overhead.py`. Baseline = the installed 0.9.301 (`~/.aiews/channels`, the live Worker Core); candidate =
this branch's sources. Raw results: [raw/](raw/). Tokens are an estimate (UTF-8 bytes / 4), the same rule on both
sides; latency is the wall time of the hook command as the harness launches it on this OS (Codex on Windows:
`powershell.exe -NoProfile -Command <commandWindows>`, as observed in a real Codex run). The machine was not idle
(other agents were running), so read latencies as orders of magnitude and compare like with like.

Reproduce (from the repository root; about 4 minutes per row set):

```text
python -B tools/measure_overhead.py --label baseline --runs 9                      # the installed AIEWS
python -B tools/measure_overhead.py --label candidate --runs 9 \
    --continuity deployment/continuity/aiews-continuity --skills skills --worker-file worker/aiews-worker.md
python -B tools/measure_overhead.py --label baseline-6 --runs 5 --concurrent 6     # 6 agents starting at once
```

## Fixed tokens per session (same for Claude Code and Codex)

| Part | 0.9.301 | 0.9.302 | Change |
|---|---:|---:|---:|
| Worker Core (global CLAUDE.md / AGENTS.md) | 3234 | 2989 | -245 |
| Skill listing (10 names + descriptions) | 848 | 817 | -31 |
| SessionStart hook context (memory recall; 12 memories exist for this project) | 1308 | 695 | -613 |
| **Fixed per session** | **5390** | **4501** | **-889 (-16.5%)** |
| Hook context when the repository has an active plan (this repository's `context.md`) | 2552 | 1939 | -613 |
| Bot SOUL managed block (only the Companion bot's sessions) | ~498 | ~530 | +30 (one routing sentence) |

AIEWS adds **no hook and no tokens per tool call**: its hooks run at SessionStart and Stop only (the per-tool hooks
in the user's settings belong to Orca). A Stop that finds nothing to say adds no tokens; a reminder or a project
control finding is the only Stop output.

## Hook processes and latency (p50 / p95, milliseconds, wall time of the event)

| Case | 0.9.301 | 0.9.302 |
|---|---:|---:|
| Processes per event, SessionStart / Stop | 3 / 2 | 1 / 1 |
| PowerShell starts per Codex hook | 2 (nested) | 1 |
| Claude Code SessionStart, 1 agent | 186 / 287 | 184 / 407 |
| Claude Code Stop, 1 agent | 169 / 173 | 163 / 168 |
| Claude Code SessionStart, 6 agents at once | 420 / 558 | 295 / 342 |
| Claude Code Stop, 6 agents at once | 347 / 377 | 217 / 223 |
| Codex SessionStart, 1 agent | 1981 / 2206 | 1013 / 1942 |
| Codex Stop, 1 agent | 2171 / 5559 | 1302 / 1603 |
| **Codex SessionStart, 6 agents at once** | **12507 / 14237** | **1506 / 1721** |
| **Codex Stop, 6 agents at once** | **4845 / 5038** | **1417 / 1442** |

## Cause of the "hook takes too long" warnings

Codex runs a Windows hook as `powershell.exe -NoProfile -Command <commandWindows>`. The 0.9.301 `commandWindows`
started a second `powershell.exe -EncodedCommand` inside it, and there were three hooks at SessionStart and two at
the end of every turn: 5 to 6 PowerShell cold starts of about 0.7 s of CPU each, per agent. Several agents starting at
once (Orca workers) multiplied that: 6 agents measure 12.5 s for SessionStart against the 10 s hook timeout, so the
hooks time out. The Agent Memory hook also waited up to 10 s (the harness timeout) for the store lock and ran two
`git` processes per turn. Claude Code was never close to a limit (0.2 to 0.5 s). The exact warning text the Human
sees was not observed; the cause is the measurement above. Verified on a real Codex in an isolated `CODEX_HOME`:
the 0.9.302 hook runs once, as one PowerShell, and completes.

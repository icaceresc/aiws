# AIEWS 0.9.302: what AIEWS adds to a session, before and after

Measured on the reference Windows 11 workstation (Python 3.13, Claude Code 2.1.330, Codex 0.171.0) on 2026-11-23 with
`tools/measure_overhead.py`. Baseline = the installed 0.9.301 (`~/.aiews/channels`, the live Worker Core); candidate =
this branch's sources. Raw results: [raw/](raw/). Tokens are an estimate (UTF-8 bytes / 4), the same rule on both
sides; latency is the wall time of the hook command as the harness launches it on this OS (Codex on Windows:
`powershell.exe -NoProfile -Command <commandWindows>`, as observed in a real Codex run). Other agents were running on
the machine, so read latencies as orders of magnitude and compare like with like.

Reproduce (from the repository root; a few minutes per row set):

```text
python -B tools/measure_overhead.py --label baseline --runs 9                      # the installed AIEWS
python -B tools/measure_overhead.py --label candidate --runs 9 --continuity deployment/continuity/aiews-continuity --skills skills --worker-file worker/aiews-worker.md
python -B tools/measure_overhead.py --label baseline-6 --runs 5 --concurrent 6     # 6 agents starting at once
```

## Fixed tokens per session (the same for Claude Code and Codex)

| Part | 0.9.301 | 0.9.302 | Change |
|---|---:|---:|---:|
| Worker Core (global CLAUDE.md / AGENTS.md) | 3234 | 3234 | 0 (unchanged: see below) |
| Skill listing (10 names + descriptions) | 848 | 829 | -19 |
| SessionStart hook context (memory recall; 12 memories exist for this project) | 1311 | 709 | -602 |
| **Fixed per session** | **5393** | **4772** | **-621 (-11.5%)** |
| Hook context when the repository has an active plan (this repository's `context.md`) | 2555 | 1953 | -602 |
| Bot SOUL managed block (only the Companion bot's sessions) | ~498 | ~530 | +30 (one routing sentence) |

AIEWS adds **no hook and no tokens per tool call**: its hooks run at SessionStart and Stop only (the per-tool hooks
in the user's settings belong to Orca). A Stop that finds nothing to say adds no tokens; a reminder or a project
control finding is the only Stop output.

The Worker Core was trimmed 7.5% in an early candidate and **restored to the 0.9.301 text**: the independent review
found clauses the trim had weakened, and about 245 tokens did not justify the risk to a contract that gates every
agent's behavior. The saving comes from the hook context (Agent Memory recall: 8 memories of 280 characters and a
three-command how-to become 5 memories of 160 characters and one CLI line) and from latency.

## Hook processes and latency (p50 / p95, milliseconds, wall time of the event)

| Case | 0.9.301 | 0.9.302 |
|---|---:|---:|
| Processes per event, SessionStart / Stop | 3 / 2 | 1 / 1 |
| PowerShell starts per Codex hook | 2 (nested) | 1 |
| Claude Code SessionStart, 1 agent | 183 / 198 | 171 / 174 |
| Claude Code Stop, 1 agent | 166 / 184 | 165 / 168 |
| Claude Code SessionStart, 6 agents at once | 394 / 431 | 309 / 311 |
| Claude Code Stop, 6 agents at once | 320 / 354 | 227 / 234 |
| Codex SessionStart, 1 agent | 1821 / 1868 | 921 / 1135 |
| Codex Stop, 1 agent | 1680 / 1736 | 919 / 1032 |
| **Codex SessionStart, 6 agents at once** | **7592 / 7664** | **1600 / 1638** |
| **Codex Stop, 6 agents at once** | **4408 / 4530** | **1460 / 1555** |

An earlier, noisier run of the same comparison measured 12.5 s (p95 14.2 s) for Codex SessionStart with 6 agents under
the 0.9.301 hooks, above the 10 s hook timeout; the table above is the later run with the final code.

## Cause of the "hook takes too long" warnings

Codex runs a Windows hook as `powershell.exe -NoProfile -Command <commandWindows>`. The 0.9.301 `commandWindows`
started a second `powershell.exe -EncodedCommand` inside it, and there were three hooks at SessionStart and two at
the end of every turn: 5 to 6 PowerShell cold starts of about 0.7 s of CPU each, per agent. Several agents starting at
once (Orca workers) multiplied that, so the hooks approached and at times passed their 10 s timeout. The Agent Memory
hook also waited up to 10 s (the harness timeout) for the store lock and ran two `git` processes per turn. Claude Code
was never close to a limit (0.2 to 0.5 s). The exact warning text the Human sees was not observed; the cause is the
measurement above. Verified on a real Codex in an isolated `CODEX_HOME`: the 0.9.302 hook runs once, as one
PowerShell, and completes.

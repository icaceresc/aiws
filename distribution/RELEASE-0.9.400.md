# AIEWS v0.9.400 — from strong guides to working sensors

**Human Driven · AI Powered · Evidence Verified.** Make it exist. Make it work. Make it better.

*Rigor, sin burocracia · Excelencia, sin perfección · Autonomía, sin irresponsabilidad.*

Status: **candidate** (JP-AIEWS-09400). Integration into `main` and the tag `v0.9.400` are the owner's decisions,
after testing on the personal PC; the install commands in the READMEs name that tag.

Until 0.9.303 AIEWS had strong guides and weak sensors: rules in prose, checks in CI. 0.9.400 makes the controls act
by themselves and checks what is reported. The way the Human works does not change: one bot that delegates to an
Orchestrator and Workers.

## What changes

1. **Security guards** ([evidence](../evals/aiews-09400/s1-guards/README.md)). `aiews_guard.py` denies, before a
   shell command runs, the four boundaries the Worker Core makes absolute: listing the environment in bulk or printing
   a sensitive variable, disabling a sandbox or a permission check, bypassing Git hooks, selecting processes by name.
   Claude Code, Codex and Antigravity (`PreToolUse`) and OpenCode (`execute.before`). A turn-end sensor reports a
   session credential printed into the transcript by any route, once, without the value. This closes the open FAIL of
   the first fire test (Orca's spawn token printed with `Get-ChildItem Env:ORCA*`) and the `--no-sandbox` /
   kill-by-name incident. Keeping the token out of the worker's environment is Orca's: requests ORCA-1 and ORCA-2.
2. **Cost per task** ([evidence](../evals/aiews-09400/s2-cost/README.md)). `tools/token_meter.py` measures tokens
   per session and per Orca task from the CLIs' own transcripts (Claude Code, Codex), offline. Baseline on the work
   machine: 662 sessions, an Orca task at p50 918k input-equivalent tokens, 73% of input cost in cache reads (the
   context re-read on every call); AIEWS's fixed part is about 1.5% of an average call.
3. **Live Evidence Loop** ([evidence](../evals/aiews-09400/s3-live-loop/README.md)). A registered control (an error
   turned into a test) now acts before the commit: an opt-in pre-commit gate for any agent and a turn-end check in
   Claude Code, Codex and Antigravity, with the same verification as CI. In real Claude Code sessions (Haiku) asked to
   bring a fixed error back, the one valid session without the loop committed it (the other did not reach the task)
   and neither of the two with the loop did (both stopped and asked); no measurable token overhead.
4. **Verified reports** ([evidence](../evals/aiews-09400/s4-verified-reports/README.md)). `aiews_report.py check`
   compares what a Worker declares (files, commits, push, clean tree, PR, checks, commit ids, guard events) with Git,
   the remote and GitHub, and is the first move of every review (Orchestrator and Companion).
5. **Context hygiene** ([evidence](../evals/aiews-09400/s5-context/README.md)). Shorter session-start text (memory
   guidance, completed plan steps cut to their first words), a shorter Companion block with a short-`MEMORY.md` rule,
   and Orca's pains written as requests ORCA-3 to ORCA-6 ([orca-requests.md](../deployment/orca/orca-requests.md)).
   About 758 fewer tokens at the start of a session with an active mission.

## Install or update

Same as 0.9.303: *Instalame AIEWS (aie-ws), la última versión...* or, from an existing clone,
`git fetch --tags`, `git checkout v0.9.400`, then
`python -B tools/retain_previous_plugins.py -- python -B deployment/setup/aiews_setup.py install --orca-bot none`.

**Human steps after installing:**
- Codex: `/hooks` in every Codex home, to trust the new `PreToolUse` guard and the changed hooks.
- Restart open agent sessions (Antigravity included).
- Optional, per repository with registered controls: `python -B ~/.aiews/channels/claude/aiews-continuity/hooks/aiews_verify/__main__.py install-precommit --repo <repo>`.
- The Companion block changes: `install --orca-bot <bot>` updates it in the chosen bot's `SOUL.md`.

## Validate on the personal PC before integrating

Each step's evidence README ends with the exact procedure ("Pending for the owner's personal PC"): the guard's live
probe with Codex and Antigravity, the token meter on real Codex sessions, the live loop's gate and turn-end check
with Codex and Antigravity, the report check after a Codex or Antigravity worker, and the shorter session-start text
in Codex and Antigravity.

## Return to 0.9.303

`python -B deployment/setup/aiews_setup.py rollback --backup <id>` for every apply of this upgrade, in reverse
order, each with the `CODEX_HOME` that `install` printed for it, then `verify` from a checkout of `v0.9.303`.

## Known limits

Those of 0.9.303 still apply, plus:
- The guard is heuristic but deterministic: it stops the observed commands and common variants, not a determined
  script; the structural fix is ORCA-1. Codex's `PreToolUse` reportedly misses the `unified_exec` path on Windows;
  OpenCode's V2 hook API is beta. Each shell command pays about 200 ms on Windows for the guard process.
- The live loop needs a registry of controls in the project (`evidence/controls/`, the Evidence Loop's convention);
  a turn-end check longer than 6 s finishes in the background; editing `.git/hooks` with file tools is not denied.
- Token figures are tokens, not money or quota; Antigravity and OpenCode usage is not read.
- The report check confirms facts, not quality; Worker text must reach it through files, never a command line.
- Codex and Antigravity behavior of every new piece was not run on the work machine (only Claude runs there); it is
  the owner's validation on the personal PC.
- Open defect outside this release: `test_aiews_memory.py`'s migration race test fails intermittently on Windows
  (also on `main`).

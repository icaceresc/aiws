# JP-AIEWS-09300 — AIEWS 0.9.300: AIE's first product, fully integrated with Orca

status: active
commits: authorized

Objective: rename AIWS → AIEWS (product, Skills, plugins, setup, runtime home `~/.aiws` → `~/.aiews`) with a safe, idempotent, reversible migration; make Orca AIEWS's official home and primary channel (Strategic Companion profile, Orchestrator Orca loop, Smart Routing table); retire the ChatGPT channel; rename the GitHub repo to `icaceresc/aie-ws`; release v0.9.300 following the v0.9.203 precedent.

Hierarchy: Human (CEO) → Strategic Companion (Orca bot; the mission's JP author and reviewer) → this Project Orchestrator → Workers. The Orchestrator reports to the Companion through `ask` and `worker_done` on its dispatch.

Authorizations (from the JP): branches, commits, push of change branches, PRs, local installs for verification with setup backups, reversible Agent Memory maintenance (never `purge`), as many Workers as needed with the Orchestrator's own routing. Never force-push. Not authorized without Gate 2: GitHub repo rename, fast-forward of `main`, tag, Release, branch deletion. Out of scope: moving `C:\Dev\ai-work-system` or re-registering it in Orca (propose only); repo visibility stays private.

Gate 1: APPROVED by the Companion (2026-11-21) with adjustments:
- DB migration atomic and race-safe: lock, copy to a temp file inside `~/.aiews/memory`, verify (integrity + counts + hash), final `os.replace`; no-op if another session already migrated; a test with two simultaneous processes.
- After apply, verify no legacy `aiws-*` hook or plugin still writes to `~/.aiws/memory` (both Codex homes — system and Orca's managed account —, Claude, Antigravity, OpenCode); evidence in the report.
- Routing: check Codex responds before routing W1/W4 to it, fallback claude sonnet-5-5; xhigh only for W2; keep this plan current.
- Bot templates: at most 15 minutes checking whether Orca supports user/repo-defined bot templates; otherwise a SOUL adoption block. Never modify an existing bot.

Rename map: AIWS/A.I.W.S. → AIEWS in live text (historical evals, plans and RELEASE-0.9.2xx keep old names); Skills `aiws-*` → `aiews-*` (still ten); plugins `ai-work-system` → `aiews`, `aiws-continuity` → `aiews-continuity`, marketplace `aiws-local` → `aiews-local`; `worker/aiws-worker.md` → `worker/aiews-worker.md`; `aiws_setup.py` → `aiews_setup.py`; hooks `aiws_*` → `aiews_*`; CI `aiews-checks.yml`; env `AIEWS_HOME` (legacy `AIWS_HOME` read as fallback); OpenAI/ChatGPT channel → Codex (`build_codex_plugin.py`, `dist/codex`, channel `channels/codex`); release assets `aiews-0.9.300-*`; repo URLs `icaceresc/aie-ws`.

## Steps

- [x] F0 Plan and context recorded; Codex availability checked; bot-template check (≤15 min): plan 07a8d4a; system Codex quota exhausted (until 22:39), Orca's managed Codex account answers (`gpt-6.2-sol`, effort high); bot templates are a built-in array in the Orca 1.4.265 bundle (no user/repo templates) → SOUL adoption block plus optional `orca bot create --offer`
- Workers: W1 codex `ctx_bd955cbda069` (rename); W2 claude-opus-5-5 xhigh (migration); W3 claude-sonnet-5-5 high (docs); W4 codex (review). Specs in `scratch/tmp-jp09300/` (ephemeral; contents summarized here).
- [x] F1 W1 mechanical rename: Skills, plugin ids, builders/tools, CI, validators, Worker Core, ChatGPT retirement in builders; builders and validators green: commit 2088d24 (58 files, 24 `git mv`); W1 reported validators 9/9, builders 5/5, package checks 8/8, Evidence Loop 47 tests, bootstrap 68 assertions, `git diff --check` clean (5 symlink cases skipped on Windows for lack of privilege; CI Linux runs them); 9 remaining grep hits are intentional legacy handling
- [x] F2a W2 setup engine + migration (home, legacy retirement, rollback) + bootstrap.ps1 + Agent Memory (home resolution, race-safe one-time migration, `rescope`) + tests: commits db78d08 (memory: O_EXCL lock with stale rule, verified backup-API copy, os.replace, `migrate [--merge]`, `rescope [--undo]`) and 90f262c (setup: `memory`, `legacy:*`, `split-brain`, `trust:codex` MANUAL; shared Codex plugin cache handled; rollback per CODEX_HOME); setup 86 tests, memory 24, continuity 34, bootstrap 70 assertions, builders 5/5, package checks and parity exit 0, `git diff --check` clean; isolated real-Codex `--root` run: 0.9.203 install → apply PASS (memory 5/5, hash equal) → idempotent → rollback, legacy home bytes identical; read-only `plan` on this workstation shows 50 memories to copy and every legacy component. Install order on this workstation: system apply, then `apply --agents codex` with CODEX_HOME set to the Orca managed account home, then system `apply --agents codex` again (shared cache); roll back in reverse, each with its CODEX_HOME
- [x] F2b W3 docs (commits be74829, c253067, 6144cc9; validators 9/9, parity, builders 5/5 + package tests exit 0, 23 .md files with resolving relative links; the Skill validator forbids provider names inside Skills, so the concrete routing table lives in `deployment/orca/smart-routing.md` and `worker-routing.md` keeps the provider-neutral version; memory/rescope wording to be checked against W2 in F3): six READMEs, INSTALL, deployment/orca channel (Companion profile, JP template, SOUL block or bot template), references strategic-companion / orca-loop / routing table, RELEASE-0.9.300.md
- [ ] F3 W4 independent review of the full diff; fixes routed; Orchestrator global verification
- [ ] F3b Install candidate: isolated `--root`, then this workstation (backups); memory DB before/after evidence; split-brain check across all homes
- [ ] F4 PR to `main`, CI Linux + Windows green
- [ ] Gate 2 (Human GO via the Companion), then: GitHub repo rename → `icaceresc/aie-ws`; update remotes of `C:\Dev\ai-work-system` and its worktrees; memory `rescope`; Human re-trusts Codex `/hooks` in both Codex homes (then verified); fast-forward `main`; annotated tag `v0.9.300`; Release with assets verified after download; install from the tag, all components PASS; delete branches so only `main` exists, local and remote, in sync
- [ ] Close: this plan `status: completed`, `project/context.md` `active_plan: none`

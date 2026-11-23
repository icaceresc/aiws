# JP aiews-stable-2026-11-23 — AIEWS 0.9.302: stable, lean and installable on the work workstation

status: active
commits: authorized

Objective (Job Packet of the Strategic Companion, Human GO 2026-11-23): tomorrow the Human tells the agent on their work workstation "instalame aie-ws, la última versión" and it must just work. Before that: verify the installation, measure what AIEWS adds to each agent session and tool call, reduce it without losing benefits, improve Smart Routing, and remove the slow-hook warnings. Priority 1 (Human, 2026-11-23): the install works tomorrow, from the branch and from `main`.

Hierarchy: Human → Strategic Companion (Punky, JP author, gate approver) → this Project Orchestrator (worker `task_b180d5a6d8b7`, branch `release/0.9.302`) → Workers. Reports go to the Companion through `ask` and `worker_done`.

Authorizations: change branch, commits, push of the branch, PR to `main`; installing the candidate on this workstation with a verified backup and rollback ready (`install --orca-bot punky` approved by the Companion; Bardo not applied: it would change that bot's behavior and the member chooses); Workers under the Human's quota rule (minimum agent, model and effort; Opus only for a named critical step with the reason in the report). Merge to `main`, annotated tag `v0.9.302` and the release are authorized only after the Companion answers GO to the evidence gate (checks green, isolated and live installs verified, independent Codex review with no open finding). No force-push, no history rewrite, no accounts or provider settings.

Gate 1 approved by the Companion with four conditions: (1) live upgrade must not break open sessions: old entries keep working until they restart; (2) memory fails open without losing a save in silence, with a test; (3) look at Codex Stop with 6 agents (now 1.4 s); (4) `install --orca-bot punky`.

## Steps

- [x] M0 Branch `release/0.9.302` from `main` a8db0bf; baseline measured with `tools/measure_overhead.py` (reproducible, offline): `evals/aiews-09302/measurements.md`.
- [x] M1 Gate 1 sent and approved with four conditions (above).
- [x] M2 Hooks: one process per event (`aiews_hook.py`), Codex `commandWindows` without a nested PowerShell (verified on a real Codex in an isolated `CODEX_HOME`), memory fast path, 3 s lock wait with `hook-skips.log`, a busy `save` queued in `.aiews-inbox/` (test `test_busy_store_never_loses_a_save_and_leaves_a_note`), one git process for the memory baseline; continuity 39 tests, memory 39 tests green.
- [x] M3 Tokens: fixed per session 5390 to 4501 (-16.5%), Codex 6 agents SessionStart 12.5 s to 1.5 s, Stop 4.8 s to 1.4 s (`evals/aiews-09302/measurements.md`).
- [x] M4 Smart Routing rewritten (cheapest sufficient default, Opus only for named cases, load spread across Claude, Codex and Antigravity, fallback); Skill reference, `deployment/orca/smart-routing.md` and the SOUL block consistent; `evals/aiws-orchestration/validate.py` PASS.
- [x] M5a Isolated install from a fresh clone of the branch (real Claude, Codex, Antigravity, OpenCode detection, `--root`): install exit 0, structural verify all PASS except the human `/hooks` trust; upgrade 0.9.301 to 0.9.302 in an isolated root: exit 0, verify 0 FAIL and 0 MANUAL after trust; Claude keeps the old version folder, Codex deletes it (observed): `tools/retain_previous_plugins.py` wraps the install and puts the old Codex folders back within milliseconds (real upgrade in an isolated root: gaps of 9 ms and 4 ms, atomic rename restore, half-deleted folders repaired at the end; first review NO-GO on the restore-after-install gap, fixed this way); INSTALL.md documents it.
- [ ] M5b Live upgrade on this workstation: backup and rollback ready; retain the Codex 0.9.301 cache folders in both Codex homes for open sessions; `install --orca-bot punky`; `/hooks` trust in both Codex homes; `verify` and `verify --live`; open Claude and Codex sessions still run.
- [x] M6 Version 0.9.302, release note `distribution/RELEASE-0.9.302.md` with the install note (exact sentence, steps, needs, branch choice).
- [ ] M7 Independent review by Codex high (a different family from the author); findings fixed.
- [ ] M8 Push, PR open, CI green; Gate 2 to the Companion with the evidence; after GO: merge, tag, release as authorized; close this plan and `project/context.md`.

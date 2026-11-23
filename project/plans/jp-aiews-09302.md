# JP aiews-stable-2026-11-23 — AIEWS 0.9.302: stable, lean and installable on the work workstation

status: active
commits: authorized

Objective (Job Packet of the Strategic Companion, Human GO 2026-11-23): tomorrow the Human tells the agent on their work workstation "instalame aie-ws, la última versión" and it must just work. Before that: verify the installation, measure what AIEWS adds to each agent session and tool call, reduce it without losing benefits, improve Smart Routing, and remove the slow-hook warnings.

Hierarchy: Human → Strategic Companion (Punky, JP author, gate approver) → this Project Orchestrator (worker `task_b180d5a6d8b7`, branch `release/0.9.302`) → Workers. Reports go to the Companion through `ask` and `worker_done`.

Authorizations: change branch, commits, push of the branch, PR to `main`; installing the candidate on this workstation with a verified backup and rollback ready; Workers under the Human's quota rule (minimum agent, model and effort; Opus allowed only for a named critical step, with the reason in the report). Merge to `main`, tag and release are authorized only after the Companion answers GO to the evidence gate (checks green, isolated and live installs verified, independent Codex review with no open finding). No force-push, no history rewrite, no accounts or provider settings.

## Steps

- [x] M0 Branch `release/0.9.302` from `main` a8db0bf; baseline measurement with `tools/measure_overhead.py` (reproducible, offline): evidence in `evals/aiews-09302/measurements.md`.
- [ ] M1 Gate 1 to the Companion: baseline table and planned reductions (continue after 20 minutes without an answer).
- [ ] M2 Hooks: one process per event (`aiews_hook.py`), Codex `commandWindows` without a nested PowerShell, Agent Memory fast path and 3 s lock wait, no git on Stop when already reminded; tests green.
- [ ] M3 Tokens: Worker Core, Skill descriptions, memory recall trimmed without losing behavior; candidate measured against the baseline.
- [ ] M4 Smart Routing rewritten (cheapest sufficient default, Opus only for named cases, load spread across Claude, Codex and Antigravity, fallback); `deployment/orca`, the Skill reference and the SOUL block consistent.
- [ ] M5 Install: fresh clone of the branch into an isolated home (real CLIs, `--root`), then upgrade on this workstation with backup and rollback ready; Codex `/hooks` trust in each home; new Claude Code and Codex sessions load AIEWS.
- [ ] M6 Version 0.9.302, release note, install note for the work workstation (exact sentence, steps, needs, branch choice).
- [ ] M7 Independent review by Codex high (a different family from the author); findings fixed.
- [ ] M8 Push, PR open, CI green; Gate 2 to the Companion with the evidence; after GO: merge, tag, release as authorized; close this plan and `project/context.md`.

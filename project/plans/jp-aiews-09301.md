# JP-AIEWS-09301 — "Tell your agent to install it": AIEWS self-install, including the Orca bot

status: active
commits: authorized

Objective (the Human's words): "Any AIE member can take aie-ws, tell their agent to install it, and that leaves everything ready to work." An agent installs AIEWS end to end from a plain request on any member's machine; with Orca present it also makes the member's chosen Orca bot an AIEWS Strategic Companion.

Hierarchy: Human (CEO) → Strategic Companion (Punky; JP author, gate approver) → this Project Orchestrator → Workers. Reports go to the Companion through `ask` and `worker_done`.

Authorizations (from the JP, Human approval 2026-11-21, covers publication): branches, commits, pushes, PR, local installs with setup backups, Workers routed by the Orchestrator (Smart Routing), the marker conversion of Punky's SOUL.md (no other bot). Gate 1 (design) before code and Gate 2 (PR green + autonomy evidence + Punky SOUL diff) before fast-forward, tag and Release, both answered by the Companion. Never force-push, never purge memory, repository visibility stays private.

## Steps

- [ ] F0 Plan and context recorded; design sent to the Companion (Gate 1)
- [ ] F1 Setup engine: `install` command (plan → apply → verify for every detected agent and every Codex home, human-only steps at the end) and `orca-companion` component (`--orca-bot`, marked block, update in place, surgical rollback), with tests
- [ ] F2 Docs: root `AGENTS.md`/`CLAUDE.md` "Installing AIEWS", INSTALL, `deployment/orca/`, six READMEs "Install: tell your agent", access note (private repository)
- [ ] F3 Independent review of the diff by a different agent; fixes
- [ ] F4 Autonomy test: fresh clone under `scratch/`, isolated `--root`, fresh Worker of a different agent with the task "Install AIEWS from this folder"; record confusion points, fix docs; real workstation state unchanged (hashes before/after)
- [ ] F5 Punky: marker conversion through `install --orca-bot punky`; diff recorded
- [ ] F6 Release commit (version 0.9.301, release note), PR, CI Linux + Windows green; Gate 2 to the Companion
- [ ] F7 After Gate 2: fast-forward `main`, annotated tag `v0.9.301`, Release with assets verified after download, install from the tag on this workstation (all PASS including `orca-companion` on Punky), branch deleted locally and remotely
- [ ] F8 Close this plan and `project/context.md`

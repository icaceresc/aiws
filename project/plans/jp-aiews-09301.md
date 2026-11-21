# JP-AIEWS-09301 — "Tell your agent to install it": AIEWS self-install, including the Orca bot

status: active
commits: authorized

Objective (the Human's words): "Any AIE member can take aie-ws, tell their agent to install it, and that leaves everything ready to work." An agent installs AIEWS end to end from a plain request on any member's machine; with Orca present it also makes the member's chosen Orca bot an AIEWS Strategic Companion.

Hierarchy: Human (CEO) → Strategic Companion (Punky; JP author, gate approver) → this Project Orchestrator → Workers. Reports go to the Companion through `ask` and `worker_done`.

Authorizations (from the JP, Human approval 2026-11-21, covers publication): branches, commits, pushes, PR, local installs with setup backups, Workers routed by the Orchestrator (Smart Routing), the marker conversion of Punky's SOUL.md (no other bot). Gate 1 (design) before code and Gate 2 (PR green + autonomy evidence + Punky SOUL diff) before fast-forward, tag and Release, both answered by the Companion. Never force-push, never purge memory, repository visibility stays private.

## Steps

- [x] F0 Plan and context recorded; design sent to the Companion (Gate 1): plan 180b44f; Gate 1 APPROVED by the Companion (2026-11-21) with adjustments: use a native Orca way to edit a bot's SOUL if one exists (none in Orca 1.4.265: `orca bot --help` and `orca skills get orca-cli --reference bots` offer no SOUL edit, so temp file + `os.replace` with backup and fingerprint recheck); root AGENTS.md/CLAUDE.md install section short, applies only to install/update requests, development behavior unchanged; autonomy test falls back to Antigravity without asking if Codex has no quota, and the report names the agent
- Workers: W1 claude-opus-5-5 xhigh `ctx_6f541268adb5` (owns `deployment/setup/*`); W2 claude-sonnet-5-5 high `ctx_71d8e1d625d4` (owns AGENTS.md, CLAUDE.md, INSTALL.md, README*.md, deployment/orca/README.md, deployment/orca/companion/README.md); both `--worktree current`, disjoint files. Specs in `scratch/tmp-jp09301/` (ephemeral; summarized here). Next: W3 independent review (Codex high read-only, fallback a new claude-opus-5-5) and W4 autonomy test (Codex, fallback Antigravity)
- [ ] F1 Setup engine: `install` command (plan → apply → verify for every detected agent and every Codex home, human-only steps at the end) and `orca-companion` component (`--orca-bot`, marked block, update in place, surgical rollback), with tests
- [ ] F2 Docs: root `AGENTS.md`/`CLAUDE.md` "Installing AIEWS", INSTALL, `deployment/orca/`, six READMEs "Install: tell your agent", access note (private repository)
- [ ] F3 Independent review of the diff by a different agent; fixes
- [ ] F4 Autonomy test: fresh clone under `scratch/`, isolated `--root`, fresh Worker of a different agent with the task "Install AIEWS from this folder"; record confusion points, fix docs; real workstation state unchanged (hashes before/after)
- [ ] F5 Punky: marker conversion through `install --orca-bot punky`; diff recorded
- [ ] F6 Release commit (version 0.9.301, release note), PR, CI Linux + Windows green; Gate 2 to the Companion
- [ ] F7 After Gate 2: fast-forward `main`, annotated tag `v0.9.301`, Release with assets verified after download, install from the tag on this workstation (all PASS including `orca-companion` on Punky), branch deleted locally and remotely
- [ ] F8 Close this plan and `project/context.md`

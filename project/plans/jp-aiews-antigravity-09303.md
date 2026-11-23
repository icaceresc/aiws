# JP aiews-antigravity-2026-11-23 — AIEWS 0.9.303: Antigravity as a verified third channel

status: active
commits: authorized

Objective (Job Packet of the Strategic Companion, Human GO 2026-11-23): Antigravity works with AIEWS like Claude Code and Codex when the Human updates AIEWS on the work workstation; Claude Code and Codex behavior does not change. Authorized: change branch, commits, push, PR, fast-forward merge to `main`, annotated tag v0.9.303, GitHub Release with the v0.9.302 artifacts, live install on this PC with a backup first. Quota rule: minimum agent/model/effort; one independent review by Codex medium (one pass). Not authorized: force-push, history rewrite, account changes.

Finding: the setup engine already installed the Antigravity channel in 0.9.302 (core, `aiews`, `aiews-continuity`, live probe). 0.9.303 verifies it, documents it, and bumps the version.

## Steps

- [x] A0 Source check: `agy` 1.5.14/1.5.15, `agy plugin list`, installer components, Smart Routing slugs equal `agy models`.
- [x] A1 Evidence: `verify --live --agents antigravity,claude` both PASS (core quoted, ten Skills); a real `agy` session reported the Agent Memory block from the hook (no approval step).
- [x] A2 Isolated installs under `--root`: with agy install+verify PASS, rerun applied nothing, rollback UNDONE/RESTORED; with agy hidden install exit 0, Antigravity `UNAVAILABLE agy not found`, Claude/Codex/OpenCode PASS.
- [x] A3 Orca: `worker-start --agent antigravity --model gemini-3.8-flash-low` started and reported (task_235bb2e94727); earlier `runtimeNotInstalled` not reproduced, cause UNKNOWN, documented.
- [x] A4 Version 0.9.303 (plugin manifests, READMEs, hero), `distribution/RELEASE-0.9.303.md`, INSTALL.md Antigravity section, `deployment/antigravity/README.md`, Smart Routing note.
- [ ] A5 Local tests, push, PR, CI green.
- [ ] A6 One independent review (Codex medium); fix what is real.
- [ ] A7 Live install on this PC (backup first), `verify --live` Claude, Codex, Antigravity.
- [ ] A8 Ask the Companion (evidence); merge fast-forward, tag v0.9.303, Release, close this plan and `project/context.md`, delete the branch.

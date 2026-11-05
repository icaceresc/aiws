---
artifact_id: plan_aiws_081_autonomous_bootstrap
artifact_version: 3
artifact_type: plan
owner: aiws_orchestrator
status: ready-for-integration
baseline: f4a6fb894beee94d2a3eb7a7db5c3bb9578f4d0d
---

# AIWS 0.8.1 — Autonomous Bootstrap

## Objective

An authorized user opens a compatible agent, gives it access to the private repository and says
"Install A.I.W.S.". The agent detects the environment, asks only material questions, installs or
updates the Orchestrator distributions and Worker Cores through official mechanisms, verifies them
with real tests, and returns an understandable status, compatibility and recovery report.

Success: a repeatable, verifiable, recoverable and idempotent installation that never loses user
configuration.

## Human decisions (2026-11-05)

- GO for publishing 0.8.0, installing it on the creator's workstation and developing 0.8.1 on a
  separate branch from `main`. Publishing 0.8.1 is **not** authorized; the candidate goes to the
  Human Gate.
- No destructive changes, private-data exposure, security-policy changes or uncontrolled external
  effects. ChatGPT may need manual interaction; do not simulate automation without an API.

- 2026-11-05, JP-081-SHIP: GO to finalize 0.8.1 today. Ship the Autonomous Bootstrap as 0.8.1 and
  set `distribution/plugin.json` to `0.8.1`; accept the documented recovery boundary; keep ChatGPT
  a manual ZIP upload; defer non-essential features. The Human merges PR #13 and authorizes the
  release; the executor prepares the PR, assets, checksums, notes and the work-machine procedure.

## 0.8.0 publication and workstation evidence

- PR #12 merged as `f4a6fb8` after CI and independent Codex review (`JP-080-REL-REVIEW`: FAIL on
  the CRLF recovery recipe, corrected in `d969b73`, re-review PASS). Tag `v0.8.0` →
  `f4a6fb8`; GitHub release marked Latest with four archives and `SHA256SUMS.txt`; downloaded
  assets pass `sha256sum -c`. `v1.0.0`/`v1.0.1` unchanged.
- Fresh Windows clone of `f4a6fb8` and post-merge Linux CI produced identical hashes: OpenAI
  `2c85b84d…`, Claude `e8b650b4…`, OpenCode `d9e833c9…`, Antigravity `f93f29be…`.
- Workstation (Windows 11, Codex 0.166.0, Claude Code 2.1.317, Antigravity 1.4.8, Orca 1.4.249):
  backup `%LOCALAPPDATA%\AIWS\backups\2026-11-05-pre-0.8.0` (141 files, SHA-256 manifest).
  Claude plugin 0.7.1 → 0.8.0 and Codex plugin 0.7.1 → 0.8.0 through their CLIs; installed files
  equal the package. The Codex local catalog under `dist/openai/.agents` had been deleted by the
  executor's `dist/` cleanup and was recreated with the bootstrap's exact generator.
  `bootstrap.ps1 -Mode Verify -Agents Codex,Claude,Antigravity -CodexPlugin`: all PASS.
- Orca-managed Workers (A1 probes with unique nonces, fixtures verified by the coordinator and
  removed): Claude Code and Antigravity quoted the Worker Core A2 gate and stop condition 7 without
  file reads and wrote the exact fixture. Claude saw the five `ai-work-system:` Skills; Codex saw
  them as plugin 0.8.0. Antigravity saw no AIWS Skills (0.8.0 ships them only project-local).
  Codex wrote the fixture but its `worker_done` was never delivered from its `workspace-write`
  sandbox in the shared workspace (three attempts, no receipt); the same agent reported normally
  from a new Orca worktree during the release review. That dispatch remains open pending Human
  cancellation.
- ChatGPT: the account plugin observed through Codex's synced cache is `0.8.0-rc.1`; its Skill
  files equal 0.8.0 except CRLF line endings. Updating it needs the Human through ChatGPT's own
  upload mechanism. OpenCode was not installed at that point (see below).

## Verified facts that shape 0.8.1

- `claude plugin`, `codex plugin` and `agy plugin` work in isolated homes (`CLAUDE_CONFIG_DIR`,
  `CODEX_HOME`, `USERPROFILE`/`HOME`) without credentials and without touching the real home.
- Claude Code 2.1.317 loads a directory-marketplace plugin in place from its folder; the 0.8.0
  workstation plugin therefore reads `C:\Dev\ai-work-system\dist\claude`, so development rebuilds
  change the installed plugin. 0.8.1 installs from a stable AIWS-owned channel instead.
- `claude plugin marketplace remove` also uninstalls that marketplace's plugins; `codex plugin
  add` and `agy plugin install` are idempotent/replacing.
- `agy plugin validate --strict` accepts the OpenAI package (Agent Plugins 1.0.0 manifest, five
  Skills) as a native plugin: Antigravity gains a global Orchestrator install.
- OpenCode docs: global Skills `~/.config/opencode/skills/`, global rules
  `~/.config/opencode/AGENTS.md`; no documented home override. Verified on Windows with
  `opencode debug paths config`, which returns `C:\Users\<user>\.config\opencode`.
- `agy plugin uninstall --help` does not print help: it attempts to uninstall a plugin named
  `--help` (a no-op here). Use `agy plugin help`; never probe agy subcommands with `--help`.
- Worker Core content is unchanged since `v1.0.0`; earlier AIWS forms exist only in unreleased
  commits (`d7eeae2`, `60f4194`, `7679b0a`) and are recognized as AIWS-owned previous versions.

## Scope

1. `INSTALL.md`: the agent-facing runbook for "Install A.I.W.S.".
2. `deployment/setup/aiws_setup.py`: Python standard-library engine with `detect`, `plan`,
   `apply`, `verify`, `report`, `rollback`; `--root` runs everything in an isolated clean room.
3. Stable channel and state under `~/.aiws`: releases, marketplace roots, backups, state, reports.
4. Targets: Worker Core for Codex, Claude Code, Antigravity, OpenCode; plugins for Claude Code,
   Codex and Antigravity; OpenCode global Skills; Orca readiness; ChatGPT as an explicit manual
   step with indirect evidence.
5. Tests in CI (no agents required) plus clean-room and workstation evidence with real CLIs.

Out of scope: publishing 0.8.1, installing Orca, logins, ChatGPT automation, changing agent
permission modes. Human addition (2026-11-05): install and configure OpenCode 2 on this
workstation through the official procedure and test it as an Orca-managed Worker; the runbook
allows installing an agent product only when the user explicitly asks.

## Verification / DONE

- Clean-room install from empty homes with real CLIs; second `apply` is a no-op; `rollback`
  restores the prior state; report produced.
- Update over an existing installation, including this workstation, preserving user files.
- Real loading tests (fresh sessions) where credentials exist; unverifiable items are reported.
- A fresh Orca-managed agent follows `INSTALL.md` from the prompt "Install A.I.W.S.".
- CI and independent review pass; candidate presented to the Human Gate, not published.

## Candidate evidence (2026-11-05)

- **Independent review** (Codex in Orca, `ctx_e8eea43ad0a8`, A0): 11 rounds. Findings drove the
  redesign from an undo log to preflighted convergence (agent CLI state snapshots before and after,
  zero-change refusal on any later user change, resumable convergence, verification against the
  pre-apply state), plus ownership checks, fail-closed link, junction and traversal handling, and a
  separate `PENDING` guard. Round 11: PASS, no blocker. Accepted boundary, documented in
  `INSTALL.md`: no concurrent agent use or settings edits during apply or rollback; a crash between
  an agent CLI change and its record makes rollback refuse and name the state to restore by hand.
- **Tests:** 32 agent-free tests (stateful fake Codex CLI, real Windows junctions) pass on Python
  3.9.25 and 3.13.11 and in PR #13 CI (Linux, symlink variant).
- **Clean room with real CLIs** (`--root`; Codex 0.166.0, Claude Code 2.1.317, Antigravity 1.4.8,
  OpenCode 2.2.5): install from empty homes; second apply a no-op with identical AIWS bytes (only
  OpenCode's own log changes); rollback through official inverse CLI commands. User edits to Claude
  `settings.json` and Codex `config.toml` made after install survive rollback. A plugin the user
  disabled after install makes rollback refuse with no change; it completes once re-enabled. The
  same cycle passes with the engine on Python 3.9.25.
- **Upgrade scenario**: marketplaces on an old checkout, an older AIWS Core, custom `CLAUDE.md`
  and Antigravity rules. Plan: UPDATE, CONFLICT, REPOINT, MISSING; repoint only with consent; user
  files and old checkout byte-identical; two rollbacks return exactly to the original plan,
  re-adding the old marketplaces with their original path and reinstalling the plugin.
- **Fire test 1** (fresh Claude in Orca, prompt "Instalame A.I.W.S.", clean room): followed the
  runbook, asked only two questions in one message (agents, live checks), installed, verified and
  reported honestly (Codex and Claude live UNKNOWN without credentials in the isolated home,
  Antigravity live PASS).
- **Workstation update** (backup `20261105T094709139483Z`): Claude and Codex repointed from
  `C:\Dev\ai-work-system\dist` to `~/.aiws/channels`; Antigravity gained the global plugin;
  OpenCode received Core and Skills; `superpowers`, `claude-plugins-official`, Codex settings and
  Orca's OpenCode integration preserved; second apply a no-op. Package hashes equal the v0.8.0
  release. The first live run found a real bug (a helper process holding the probe directory),
  fixed in `fd1d480`.
- **Live verification on the real home**: fresh headless sessions of Codex, Claude Code,
  Antigravity and OpenCode 2 each quoted the Worker Core A2 gate and listed all five Skills
  without file reads: PASS for all four.
- **OpenCode 2**: installed with `npm install -g @opencode/cli@2.2.5` after backing up
  `~/.config/opencode`; the Human authenticated OpenCode Go in their own terminal (`auth list`:
  stored). Orca-managed A1 probe `ctx_b1f922fde2bc` (model `opencode-go/hy4`) quoted the Core with
  its path, saw five Skills, wrote the exact nonce fixture (verified and removed) and delivered
  `worker_done`.
- **Fire test 2** (fresh OpenCode 2 in Orca, `ctx_11dbff59677b`, prompt "Instalame A.I.W.S.", real
  workstation already installed): recognized an empty plan, applied nothing, asked only scope and
  live-check consent in one message, re-verified live PASS for all four agents (including
  Antigravity, which had auto-updated from 1.4.8 to 1.5.1 in the meantime) and wrote its report to
  `~/.aiws/reports/`. Coordinator check: no new backup, no `PENDING`, repository clean.
- **Ship (JP-081-SHIP)**: `distribution/plugin.json` set to `0.8.1` per the Human decision; Linux CI
  and Windows builds of `7303730` produce identical archives (openai `cc535041…`, claude `2705e0f7…`,
  opencode `d9e833c9…`, antigravity `f93f29be…`). Real-CLI clean room: 0.8.0 → 0.8.1 updates only the
  three plugins, re-apply is a no-op, rollback returns to 0.8.0. Final OpenCode 2 release review
  (`ctx_6fac1e397fd1`): one documentation blocker (this paragraph, then stale), corrected.
- **Open**: ChatGPT upload (Human). After merge: tag `v0.8.1` and publish the prepared assets. Codex
  managed workers cannot deliver `worker_done` from their `workspace-write` sandbox (dispatches
  `ctx_765e8c88ac08` and `ctx_e8eea43ad0a8` remain open).

## Stop conditions

Unknown user content would be overwritten; a CLI behaves differently from the verified facts;
credentials would be needed; a check fails; scope or authority would expand.

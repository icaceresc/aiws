---
artifact_id: plan_aiws_081_autonomous_bootstrap
artifact_version: 1
artifact_type: plan
owner: aiws_orchestrator
status: active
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
  upload mechanism. OpenCode is not installed on this workstation.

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
  `~/.config/opencode/AGENTS.md`; no documented home override. Unverified on this workstation.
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

Out of scope: publishing 0.8.1, installing agent products or Orca, logins, ChatGPT automation,
changing agent permission modes.

## Verification / DONE

- Clean-room install from empty homes with real CLIs; second `apply` is a no-op; `rollback`
  restores the prior state; report produced.
- Update over an existing installation, including this workstation, preserving user files.
- Real loading tests (fresh sessions) where credentials exist; unverifiable items are reported.
- A fresh Orca-managed agent follows `INSTALL.md` from the prompt "Install A.I.W.S.".
- CI and independent review pass; candidate presented to the Human Gate, not published.

## Stop conditions

Unknown user content would be overwritten; a CLI behaves differently from the verified facts;
credentials would be needed; a check fails; scope or authority would expand.

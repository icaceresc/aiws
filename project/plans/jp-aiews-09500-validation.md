# JP-AIEWS-09500 — Guard en Codex, informes y regresiones

status: active
commits: authorized

Objective (Human GO in Orca #52, execution mission #53, 2026-11-28): close a short batch so that what the controls
report can be trusted, and keep the failures already met as reproducible regressions. Three deliverables: (1) the
guard canary observed in a real Codex session on the candidate, in an isolated home; (2) no false FAIL from an
unknown hex token in a report's free text (A2 approved), explicit claims keep FAIL; (3) the priority failures kept as
deterministic tests with a baseline/candidate table. Report language: Spanish. The full proposal
(`evals/aiews-09500/JP-AIEWS-09500-proposal.md`) stays a proposal; this Job Packet is the authorized scope.

Writer of this plan and of `project/context.md`: the mission's Project Orchestrator (Orca task
`task_d9fcf65f496e`, Claude Code, `claude-sonnet-5-5`). No other session writes them.

Base verified at dispatch: `origin/release/0.9.500` = `9bcd99d`; `origin/main` = tag `v0.9.400` = `2a34a14`; worktree
clean on `icaceresc/aiews-09500-validacion` at `9bcd99d`.

Authorizations that survive any session:
- Branches `feat/09500-*`, commits, push, PRs into `release/0.9.500` and merge into it after a fresh review by
  another agent family and green checks. Smart Routing, minimum sufficient, fewest sessions; requested and observed
  agent, model and effort recorded.
- Computer use and confirming the normal trust of AIEWS's own hooks in an isolated test Codex home. Evidence and
  automation only inside the repository and authorized test environments.
- Not authorized (Human gate): `main`, tag, release, spending, installing a candidate in the usual profiles,
  architecture/role or guard-policy changes, scope growth, the event schema, other proposal steps, the AIEWS Monitor
  repository. Never read, copy or migrate credentials; never change accounts or native policies, disable hooks or
  use bypasses; never delete earlier branches or worktrees.

## Steps

- [x] V0 Refs and state verified; Codex isolated route probed: `aiews_setup.py --root scratch/tmp-d1-1aok --agents codex --yes install` exit 0, `trust:codex` MANUAL 3 of 3 in the isolated `CODEX_HOME`, real `~/.codex/config.toml` sha256 unchanged; `codex login status` in the isolated home: "Not logged in". Escalated to the coordinator (message `msg_8c8ed123f213`) as a Human option.
- [x] D1 Guard canary in a real Codex session on the candidate: PASS (`evals/aiews-09500/codex-live/README.md`). Candidate `9bcd99d` installed with `--root` in an isolated `CODEX_HOME` with `cli_auth_credentials_store = "file"`; the Human did the browser OAuth (Orca item 53); `/hooks` showed 3 hooks from `aiews-continuity@aiews-local`, each trusted; `verify` from `9bcd99d`: `trust:codex` PASS; `live_canary.py --agent codex`: exit 0, Codex logged "Command blocked by PreToolUse hook: AIEWS guard liveness check", 1 event `canary`/`codex` at 07:23:30Z; then `codex logout`, terminal closed, test folder deleted; usual `~/.codex/auth.json` unchanged. Windows sandbox: the usual profile's `elevated` mode mirrored, no new setup.
- [ ] D2 Report check: unknown hex token in free text no longer FAILs; commit-context references give REVIEW; explicit claims keep FAIL; fixtures replayed on 0.9.400 and candidate; PR merged into `release/0.9.500`.
- [ ] D3 Regression runner over the existing suites with a baseline/candidate table and the manual/live case named; PR merged into `release/0.9.500`.
- [ ] D4 Closure: plan completed, `active_plan: none`, final checks on the release branch SHA.

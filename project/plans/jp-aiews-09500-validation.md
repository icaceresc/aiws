# JP-AIEWS-09500 — Guard en Codex, informes y regresiones

status: completed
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
- [x] D1 Guard canary in a real Codex session on the candidate: PASS (`evals/aiews-09500/codex-live/README.md`). Candidate `9bcd99d` installed with `--root` in an isolated `CODEX_HOME` with `cli_auth_credentials_store = "file"`; the Human did the browser OAuth (Orca item 53); `/hooks` showed 3 hooks from `aiews-continuity@aiews-local`, each trusted; `verify` from `9bcd99d`: `trust:codex` PASS; `live_canary.py --agent codex`: exit 0, Codex logged "Command blocked by PreToolUse hook: AIEWS guard liveness check", 1 event `canary`/`codex` at 07:23:30Z; then `codex logout`, terminal closed, test folder deleted; usual `~/.codex/auth.json` kept its modification time (metadata only; the file was not read). Windows sandbox: the usual profile's `elevated` mode mirrored, no new setup.
- [x] D2 Report check: PR #44 merged into `release/0.9.500` as `04464db` (reviewed head `5f0d265`). A hex token in prose counts only after a commit word (inline, Markdown label, list under a `Commits:` heading); an absent one gives REVIEW with an explanation, never FAIL; other hex tokens (content-qualified SHAs, memory ids, `#N`) appear in no finding; `--commits`/`--pushed`/`--clean`/`--pr`/`--files`/`--test` keep FAIL; output format and exit codes unchanged; `orca-loop.md` step 6 passes declared commits with `--commits`. Replay (`evals/aiews-09500/report-check-fixtures/replay.py`, exit 0): pilot reports c1 and c2 FAIL on v0.9.400 → PASS on the candidate, c2-cycle1 PASS/PASS, valid `--commits 35b00be` PASS/PASS, false `--commits deadbeefdeadbeef` FAIL/FAIL, "Merged as 1234abc." and "**Commit:** `1234abc`" FAIL → REVIEW. `test_aiews_report.py` 23 OK. Review: Codex `gpt-6.2-sol` medium (requested; observed in Orca's worker record), 4 rounds: CHANGES REQUIRED at `f7c050d` (Markdown labels and list headings passed; recipe without `--commits`), at `ffe09da` (formatted content-SHA labels; `#N` numbers), at `e952f09` (content-SHA list heading); APPROVE at `5f0d265`. CI green (3 jobs) on `5f0d265` (run 46119826171) and on `04464db` (run 46120160631). First control: the installed 0.9.400 checker FAILed this delivery's own report falsely on the quoted fixture tokens; the candidate PASSed it.
- [x] D3 Regression set: PR #45 merged into `release/0.9.500` as `963358b` (reviewed head `78c8854`). `python -B evals/aiews-09500/regressions/run.py [--target v0.9.400]` names 15 tests of the setup, guard and report suites (no copied check; CI runs the suites) and classes each PASS/FAIL/ERROR/SKIP; candidate 15 PASS (29 s); v0.9.400 4 PASS (the controls), 9 FAIL, 2 ERROR (missing content-hash API, explained with the separate C1 evidence); manual/live cases named (Codex calling the hook, Codex accepting the approval). Review: Codex `gpt-6.2-sol` medium, 3 rounds: CHANGES REQUIRED at `12886a6` (errors and skips shown as FAIL/PASS, masked baseline rows), at `fd0751f` (runs with no test executed); APPROVE at `78c8854`. CI green (3 jobs) on `78c8854` (run 46121318238). First control: 0.9.400 and candidate report checks PASS on the delivery report.
- [x] D4 Closure: this plan completed and `active_plan: none` in `project/context.md`, with the D1 evidence, on `feat/09500-codex-live` through its own PR into `release/0.9.500` after a review by another family and green CI; the post-merge release SHA and its CI are reported in the mission's `worker_done`.

Requested and observed setup: Project Orchestrator Claude Code `claude-sonnet-5-5` (this session; effort not
observable). One reviewer session reused for every review: Orca worker on Codex, requested `gpt-6.2-sol` effort
medium, which Orca's start record echoed; the TUI of the test home showed GPT-6.2-Sol as Codex's default. Headroom
read before starting it (`orca account list --json`): Claude 3% of 5 hours, Codex 5%. No other Worker: the
implementation was small enough for the Orchestrator's own session.

Pending outside this mission's DONE (Human decisions, not steps): integrating `release/0.9.500` into `main` and the
tag; installing the candidate in the usual profiles, which then needs `/hooks` in every Codex home; the rest of the
proposal's steps. The reviewer worktree `09500-rev44` and the `feat/09500-*` branches stay for the Human to remove.

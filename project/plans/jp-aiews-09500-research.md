# JP-AIEWS-09500-R — AIEWS 0.9.500: research, dogfooding of 0.9.400 and first changes

status: completed
commits: authorized

Objective (Orca item #51, dispatched by the Strategic Companion Punky for the Human, 2026-11-27): find what must
change in the AIE harness after 0.9.400, propose a Job Packet 0.9.500 with prioritized steps and measurable
acceptance, and deliver the first changes whose benefit and risk can be shown. 0.9.400, installed on this
workstation, is the runtime under test during the mission.

Writer of this plan and of `project/context.md`: the mission's Project Orchestrator (Orca task
`task_39ee25e94661`, Claude Code, `claude-fable-5-2`). No other session writes them.

Hierarchy: Human → Strategic Companion (Punky: review and decision point) → this Project Orchestrator → Workers
and reviewers started through Orca.

Authorizations that survive any session:
- Research, design and coordination on Fable (`claude-fable-5-2`). Implementation and review follow Smart Routing
  (cheapest sufficient setup, observed headroom on Claude, Codex and Antigravity); every Worker starts through Orca;
  requested and observed agent, model and effort are recorded; every material review goes to a fresh session of
  another agent family.
- Change branches, commits, push of change branches, PRs into the candidate branch `release/0.9.500` (created from
  `main` `2a34a14`) and merge into it after green checks and a resolved independent review. Step branches are
  `feat/09500-*`. Tests, applicable computer use, live agent sessions and re-validating the legitimate trust of AIEWS
  hooks in Codex (`/hooks`) are authorized. Candidates are tried in an isolated environment; 0.9.400 stays the
  installed runtime.
- A2 inside the authorization: a first change needs a reproducible problem, a bounded proposal, acceptance evidence
  and an independent review. A material decision the contract leaves open goes to the Companion with evidence
  (`orchestration ask`), while independent work continues.
- A3 is the Human's: integrating into `main`, tag, release, spending, deep architecture, renaming roles, widening
  scope. Out of scope: other repositories (AIEWS Monitor included), foreign configuration, sensitive data, any
  identity or permission change to get past a control. No personal data, credentials or private transcripts in
  specs, items or reports.

Deliverables live in `evals/aiews-09500/`: `research.md` (primary sources, matrix), `dogfooding.md` (0.9.400 in
real use), `JP-AIEWS-09500-proposal.md` (the proposed Job Packet: a proposal, not an authorized plan; its future
steps are not steps of this mission).

## Steps

- [x] P0 Base verified and recorded: `main` = `origin/main` = `2a34a14` = tag `v0.9.400` (GitHub release Latest), tree clean, no open PR; candidate branch `release/0.9.500` pushed at `2a34a14`; this plan and `active_plan:` on `feat/09500-research`.
- [x] P1 Dogfooding of 0.9.400: installed version and active controls per channel; Guard, token meter, Evidence Loop and `aiews_report.py check` exercised (live observation apart from synthetic fixture); the four leads tested as hypotheses; result in `evals/aiews-09500/dogfooding.md`: 0.9.400 active on the three channels; live probe Claude Code PASS, Antigravity PASS, Codex 0 of 3 denials (the model refuses first) and a deny seen with a harmless command; token meter reads Claude Code (251 sessions) and Codex (399); live loop inactive in this repository, `test_live` 13 OK; report check run 9 times (2 false FAIL, 1 true REVIEW, 6 PASS); the four leads confirmed, one of them only outside Orca.
- [x] P2 Research of current primary sources (Anthropic, OpenAI, Google, Orca) with links and access date; matrix practice → 0.9.400 state → gap → option → impact/cost/risk and recommended order, in `evals/aiews-09500/research.md`: the sources of the four vendors listed in its section 4, consulted 2026-11-27, seven theme tables, five-step order; the Google part collected by an Antigravity worker and re-checked (14 of 16 sampled claims confirmed, 2 not stated).
- [x] P3 Proposed Job Packet 0.9.500 in `evals/aiews-09500/JP-AIEWS-09500-proposal.md`: prioritized steps, dependencies, owner, stop condition, baseline reference and measurable evidence per step; what can be done now apart from what needs the Human: nine steps, two decisions for the Companion and eight for the Human.
- [x] P4 First changes, each on its own `feat/09500-*` branch with a before/after signal or a regression control, the repository's checks, an independent review of another family (reviewed SHA recorded), CI and PR state:
  - [x] C1 `trust:codex` verifies the plugin content hash Codex binds hook approval to: PR #40 merged into `release/0.9.500` as `e5147b4`; author Codex `gpt-6.2-sol` medium (model observed in its rollout, effort not observable); before/after on a fixture with stale content: PASS → MANUAL, 3 of 3 hooks; the function equals the value Codex recorded in both real homes; review by Claude Code `claude-sonnet-5-5` high in three rounds (CHANGES REQUIRED at `51da768`: a false PASS when the home is reached through a junction or another drive-letter case, junctions hashed as directories, an uncreatable baseline; CHANGES REQUIRED at `b916979`: a false MANUAL for a linked `.hook-trust`; APPROVE at `caa2668`, the merged head); full setup suite 118 of 119, one Windows symlink skip; CI green (3 jobs) on `caa2668`; report check: FAIL on the first report (false: a hash prefix read as a commit id), PASS on cycles 1 and 2.
  - [x] C2 `aiews_report.py check --branch` resolves a branch that exists only on the remote: PR #39 merged into `release/0.9.500` as `ffcab5d`; author Claude Code `claude-sonnet-5-5` medium (model observed in its transcript, effort not observable); before/after exit 2 → PASS on the fixture; review by Codex `gpt-6.2-sol` in three rounds (CHANGES REQUIRED at `ce6c8f1` and `35b00be`: a false PASS of `--pushed` through a decoy ref that predates the PR, non-exact ref resolution, non-ASCII names; APPROVE at `4729dbd`, the merged head); `test_aiews_report.py` 19 OK; CI green (3 jobs) on `4729dbd`; report check: FAIL on the first report (false: hex tokens that are not commits), PASS on cycles 1 and 2.
  - [x] C3 Guard liveness canary: PR #42 merged into `release/0.9.500` as `cd9c231`; author Codex `gpt-6.2-sol` high (model observed, effort not observable); review by Claude Code `claude-opus-5-5` high in two rounds (CHANGES REQUIRED at `0bd56e7`: the part that denied hook-off launch flags lost 110 existing denials for Codex payloads, covered a fraction of the real switches and was quadratic, so the Orchestrator withdrew that part and moved it to the proposal as a decision; APPROVE at `0695a65`, the merged head: 7,747 comparisons with the base, 0 differences without the canary word); guard suite 30 OK; CI green (3 jobs) on `0695a65`; live canary at `0695a65`: Claude Code PASS, Antigravity PASS through a workspace hook in a fixture, Codex not run (needs the candidate installed and trusted); report check PASS on both reports.
- [x] P5 Research PR reviewed and merged, plan and context closed: PR #41 merged into `release/0.9.500` as `f3f2a65`; review by Antigravity `gemini-4-neon-medium` in two rounds (CHANGES REQUIRED at `1c37bea`: two contradictions in the proposal's steps, measurements cited but not recorded, four inaccurate citations, a single observation presented as general; APPROVE at `3311e00`, the merged head, with three wording notes answered in the closure commit); CI green (3 jobs) on `3311e00`; this plan set to completed and `active_plan: none` in the closure commit on `feat/09500-closure`, merged through its own PR after green CI (a control-only change: plan, context and the three wording notes).

After the closure commit the Orchestrator checks its own report with `aiews_report.py check` and sends one
`worker_done` to the Strategic Companion; both are outside the repository and are not steps.

Pending outside this mission's DONE (stated here, never as a step): the decisions listed in
`evals/aiews-09500/JP-AIEWS-09500-proposal.md` (two for the Companion, eight for the Human, among them a GO for the
proposed Job Packet and integrating `release/0.9.500` into `main` with a tag); the live canary on Codex, which
needs the candidate installed and its hooks trusted with `/hooks` by the Human; the worker worktrees
`09500-c1-codex-trust`, `09500-c2-report-branch` and `09500-c3-guard-canary` and the merged `feat/09500-*`
branches, left in place for the Human to remove.

Lessons: a report check that fails on any hex token trains orchestrators to ignore FAIL, so tell workers to write
hex only for real commits until the rule changes; a reviewer brief must say "delete nothing, your own fixtures
included"; a change to a parser shared by existing rules needs a differential against the base, because unit
tests and preserved traces did not see 110 lost denials; a candidate can be tried live without installing it on
Claude Code (`--plugin-dir`) and Antigravity (a workspace-level hook in a fixture), not on Codex.

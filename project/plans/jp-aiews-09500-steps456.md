# JP-AIEWS-09500 steps 4 to 6 — closure and start checks, local event record, reviewer brief

status: active
commits: authorized

**Objective.** Deliver steps 4, 5 and 6 of the Job Packet proposal `evals/aiews-09500/JP-AIEWS-09500-proposal.md`
(scope: only those steps) with reproducible evidence and a review by another agent family, on `feat/09500-*` branches
merged into `release/0.9.500`.

**Authority (Human GO, Orca item #54; single writer of this plan and the context: the Project Orchestrator of this
mission).** Branches `feat/09500-*`, commits, push, PRs into `release/0.9.500`, merge into it only after green CI and a
fresh review by another family with the reviewed head SHA recorded; reviewers dispatched as Orca workers with Smart
Routing (default one at a time). Step 5 needs the Companion's A2 approval of the event schema before code; a later
review does not replace it. Human gates: `main`, tag, publication, installing into the usual profiles, spending, steps
7 and 8, architecture changes, any change in AIEWS Monitor. No control is switched off to test it; no credentials are
read; no pre-existing branch or worktree is deleted.

**Baseline.** `release/0.9.500` = `f3acc7c94435bc87aead5da08d00d6bcfc576f27`; `main` = `v0.9.400` =
`2a34a14fcbfe535d362ef0452111cb7c1d3e3425`; no open PR at dispatch.

## Steps

- [x] S6 Reviewer brief: PR #47 merged into `release/0.9.500` as `642d061` (reviewed head `3a6b86c`). `deployment/orca/companion/reviewer-brief-template.md` (read-only, own scratch folder, exact SHA checked against HEAD and the PR head, Orchestrator's report check with `--commits --pushed --clean --pr` quoted plus the reviewer's own check with `--head <sha>`, verdict APPROVE/CHANGES REQUIRED, severities blocking/non-blocking/note, a new session per independent review), linked from the companion README. Review from the template itself: Codex `gpt-6.2-sol` medium (requested; observed in Orca's worker record), 2 rounds: CHANGES REQUIRED at `2bde865` (report check judged the branch, not the SHA; missing `--pushed/--clean`; session reuse), APPROVE at `3a6b86c`. CI green (3 jobs) on `3a6b86c` (run 46130495699). Report check on the PR body: PASS.
- [ ] S4 Closure and start checks: release-closure check in `aiews_continuity.py check` (fails on the v0.9.400 tree as tagged, passes on a released tree and on a repository without the files), session-start size test (60 steps of 300 characters under 10,000), `plan` lists OpenCode leftovers as an optional cleanup without writing; README `evals/aiews-09500/step4-closure/`.
- [ ] S5 Local event record: schema v1 approved by the Companion (A2), writers only, fixtures for every kind, exclusion test, schema in `deployment/continuity/README.md`, guard p50 before/after within 15%; README `evals/aiews-09500/step5-events/`.
- [ ] Closure: this plan completed with evidence, `active_plan: none`, through a reviewed PR into `release/0.9.500`.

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

**Extension (Human GO in Orca #54, event e766, relayed by the Strategic Companion).** Closure and release of 0.9.500:
proposal step 9 on the candidate (version, release note, six READMEs with the same content and a language selector,
the Head of Engineering role played by the Strategic Companion profile with the Orca bot's name as alias, `/hooks`
recurring per Codex home, plan and context closed, rollback rehearsed in an isolated root, the closure check shown on
a fixture carrying the tag); the final PR `release/0.9.500` -> `main`; a technical verification `ask` to the Companion
with PR, SHA, receipts and the pre-install result; after it, a merge commit into `main`, tag `v0.9.500` on the
integrated commit and a Latest release with assets built from it (never pushing or rewriting `main` directly, never
replacing tags or releases); fast-forward of the local clone of `main`; deleting only branches of this and earlier
batches proven integrated into `main`; installing the published version into this PC's homes with backups, the
official wrapper, `install --orca-bot punky`, `verify --live` on Claude Code, Codex and Antigravity, and `/hooks` in
each Codex home for the verified AIEWS package only. A critical FAIL after the install starts: official rollback to
0.9.400, verified, and report. Steps 7 and 8 and the other reserved decisions stay out and are listed as pending in
the release note. Claude Fable 5.2 may be consulted for a hard decision, a repeated review finding or the READMEs'
coherence, recording the query and the setup.

## Steps

- [x] S6 Reviewer brief: PR #47 merged into `release/0.9.500` as `642d061` (reviewed head `3a6b86c`). `deployment/orca/companion/reviewer-brief-template.md` (read-only, own scratch folder, exact SHA checked against HEAD and the PR head, Orchestrator's report check with `--commits --pushed --clean --pr` quoted plus the reviewer's own check with `--head <sha>`, verdict APPROVE/CHANGES REQUIRED, severities blocking/non-blocking/note, a new session per independent review), linked from the companion README. Review from the template itself: Codex `gpt-6.2-sol` medium (requested; observed in Orca's worker record), 2 rounds: CHANGES REQUIRED at `2bde865` (report check judged the branch, not the SHA; missing `--pushed/--clean`; session reuse), APPROVE at `3a6b86c`. CI green (3 jobs) on `3a6b86c` (run 46130495699). Report check on the PR body: PASS.
- [x] S4 Closure and start checks: PR #48 merged into `release/0.9.500` as `a4ac9e3` (reviewed head `d9cfc0a`). `aiews_continuity.py check` release-closure check (exactly one `Status:` line starting with released or published; the first line-start `Adopted version:` value equal to the version; local tag only; skipped without the files); the tree tagged `v0.9.400` gives PASS with the base check and FAIL (2 findings) with the new one; this repository PASS; 60 x 300 session-start sizes 2,456 / 2,457 / 8,489 (core) and 3,494 / 3,495 / 9,527 (merged, machine-dependent), all under 10,000; `plan` lists OpenCode leftovers (`state-entry`, `channel-folder`, `release-folder`) and changes nothing (whole-root snapshot). Review from the reviewer brief: Codex `gpt-6.2-sol` high (requested; observed in Orca's worker record), 5 rounds: CHANGES REQUIRED at `c537699`, `d87b8bd`, `fce407a`, `24c67c6` (false PASS cases of the status and adopted-version rules), APPROVE at `d9cfc0a` with one non-blocking note (a non-ASCII letter or digit right after the status word is not a boundary: `Status: releasedé` gives PASS; release notes use the English words). CI green (3 jobs) on `d9cfc0a` (run 46134347366). Report check PASS. Evidence: `evals/aiews-09500/step4-closure/README.md`.
- [ ] S5 Local event record: schema v1 approved by the Companion (A2), writers only, fixtures for every kind, exclusion test, schema in `deployment/continuity/README.md`, guard p50 before/after within 15%; README `evals/aiews-09500/step5-events/`.
- [ ] S9 Closure 0.9.500 on the candidate: version, release note, six READMEs, plan and context, rollback rehearsal in an isolated root, closure check on a tagged fixture, regression set; through a reviewed PR into `release/0.9.500`.
- [ ] Final PR `release/0.9.500` -> `main`: reviewed head (another family, the six READMEs compared with each other and with code and install, links, a GitHub-rendered README on the reviewed head), CI green, regressions green; technical verification `ask` to the Companion answered.
- [ ] Integration and release: merge commit into `main`, tag `v0.9.500` on it, Latest release with assets of that commit; main/tag/release relation and CI of the published commit verified.
- [ ] Local clone fast-forwarded to `main`; branches of this and earlier batches proven integrated into `main` deleted (blocked ones reported).
- [ ] Install on this PC: backups, official wrapper, `install --orca-bot punky`, `verify --live` on Claude Code, Codex and Antigravity, `/hooks` in each Codex home for the verified package, verify again; receipts recorded.

# AIEWS v0.9.500 — controls you can see working

**Human Driven · AI Powered · Evidence Verified.** Make it exist. Make it work. Make it better.

*Rigor, sin burocracia · Excelencia, sin perfección · Autonomía, sin irresponsabilidad.*

Status: **released** as [v0.9.500](https://github.com/icaceresc/aiws/releases/tag/v0.9.500) (2026-11-28 UTC),
integrated into `main` and tagged under the Human's GO (Orca item #54, JP-AIEWS-09500). The release-closure check of
this version (below) requires this line to say released once the tag exists.

0.9.400 made the controls act. In use, three of them could not be seen working: setup said Codex's hooks were trusted
when Codex would not run them, nothing proved the guard was running on a channel, and the report check failed honest
reports. 0.9.500 makes the controls show that they run and judge correctly, keeps the failures already met as a
regression set, and starts one local record of what the controls did. The way the Human works does not change.

## What changes

1. **Codex hook trust that is real** ([dogfooding](https://github.com/icaceresc/aiws/blob/archive/evals-2026-12/evals/aiws-09500/dogfooding.md)). `verify` row `trust:codex`
   compares the content hash Codex binds its hook approval to; a plugin file changed after trust now shows MANUAL
   instead of a false PASS. Codex asks for `/hooks` again **after every AIEWS update that changes a plugin file**, in
   every Codex home; this release changes them.
2. **Guard liveness canary** ([evidence](https://github.com/icaceresc/aiws/blob/archive/evals-2026-12/evals/aiws-09500/guard-canary/README.md),
   [Codex live](https://github.com/icaceresc/aiws/blob/archive/evals-2026-12/evals/aiws-09500/codex-live/README.md)). The reserved command `aiews-guard-canary` gets a liveness
   answer only when the pre-tool guard runs, independent of the model. Seen live on Claude Code, Antigravity and, in an
   isolated Codex home the Human authenticated, Codex.
3. **A report check that judges correctly** ([fixtures](https://github.com/icaceresc/aiws/blob/archive/evals-2026-12/evals/aiws-09500/report-check-fixtures/)).
   `aiews_report.py check --branch` resolves a remote-only branch by exact ref. A hex number in a report's free text no
   longer gives a false FAIL: a content hash or any number the prose does not call a commit passes, an unknown id the
   prose calls a commit gives REVIEW, and declared commits (`--commits`), push, clean tree, PR and tests keep FAIL.
4. **Regression set from real failures** ([runner](https://github.com/icaceresc/aiws/tree/archive/evals-2026-12/evals/aiws-09500/regressions)). `run.py` runs 15 tests of
   failures already met against `v0.9.400` and the candidate: stale or aliased Codex trust (3), remote-only, moved,
   unpushed, decoy and non-ASCII branches (5), the canary in each payload shape, in Codex argv and as data (3), and
   the report check's hex and pilot-report cases (4). The guard's general deny and allow lists stay in its own suite
   (`test_aiews_guard.py`), which CI runs.
5. **Closure and start checks** ([evidence](https://github.com/icaceresc/aiws/blob/archive/evals-2026-12/evals/aiws-09500/step4-closure/README.md)). `aiews_continuity.py
   check` fails when a tagged version's release note is not released or the context does not adopt it (the drift
   0.9.400 was tagged with); a test keeps the session-start text under Claude Code's 10,000 characters for a 60-step
   plan; `aiews_setup.py plan` lists OpenCode leftovers as an optional cleanup and changes nothing.
6. **Local event record** ([evidence](https://github.com/icaceresc/aiws/blob/archive/evals-2026-12/evals/aiws-09500/step5-events/README.md), schema in
   [deployment/continuity](../deployment/continuity/README.md#local-event-record-09500-schema-v1)). Guard deny,
   exposure and canary, report-check verdict, live-loop verdict and session start are appended to
   `~/.aiews/events/events-v1.jsonl` as closed metadata (kind, channel, version, verdict or count): no content,
   command, value, path, session or account. Guard events are taken from the guard's own log at turn end (or at the
   next session start), so no shell command pays for the record. Writers only; AIEWS Monitor would be its reader.
7. **Reviewer brief** ([template](../integrations/orca/companion/reviewer-brief-template.md)). Every independent review
   of this release was dispatched from it: read-only, own scratch folder, exact SHA, report check first, verdict and
   severities.

## Install or update

From an existing clone: `git fetch --tags`, `git checkout v0.9.500`, then
`python -B tools/retain_previous_plugins.py -- python -B deployment/setup/aiews_setup.py install --orca-bot none` (or your Orca bot's name, to make it your Head of Engineering; it sets up every detected agent, and Codex in every Codex home, the system one and Orca's),
or ask your agent: *"Install AIEWS"* ([INSTALL.md](../INSTALL.md)).

**Human steps after installing:**
- Codex: `/hooks` in every Codex home (the system one and each Orca-managed account), to trust the changed
  `aiews-continuity` hooks; `verify` shows `trust:codex` MANUAL until then. This step comes back after every update
  that changes a plugin file.
- Restart open agent sessions (Antigravity included).
- Optional: `plan` may list OpenCode leftovers; removing them by hand is your choice.

## Return to 0.9.400

`python -B deployment/setup/aiews_setup.py rollback --backup <id>` for every apply of this upgrade, in reverse
order, each with the `CODEX_HOME` that `install` printed for it, then `verify` from a checkout of `v0.9.400`
(rehearsed in an isolated root: [evidence](https://github.com/icaceresc/aiws/blob/archive/evals-2026-12/evals/aiws-09500/step9-closure/README.md)). The event record
`~/.aiews/events/` is left in place; 0.9.400 neither reads nor writes it.

## Not in 0.9.500 (pending decisions)

From the proposal (`archive/evals-2026-12:evals/aiws-09500/JP-AIWS-09500-proposal.md`), still open:
- Step 1, `verify --live` running the canary per channel. (`install` already ends by naming, per Codex home, the
  `/hooks` step or the other cause it found.)
- Step 2's comparison of a reviewed SHA with the PR head and the models seen per task in `token_meter.py tasks`.
- Step 7 (measure before designing: Codex's project budget, Skill listing per channel, Antigravity usage, paired runs)
  and step 8 (text for sandbox cases), both reserved to the Human.
- The Human's reserved decisions: native deny rules (G2), Codex managed hooks (I2), a project-declared check command
  for the live loop (V4), extending the bot hierarchy below the Head of Engineering role (specialist leads; the role
  itself is decided and played by the Strategic Companion profile), and which launch switches the guard should deny
  (G5).
- From step 5: a bounded wait for the event lock (simultaneous writers keep one event per burst today), the agent of a
  turn-end loop verdict, and a task id for Monitor.

## Known limits

Those of 0.9.400 still apply, plus:
- Codex runs the AIEWS hooks only after `/hooks` in each Codex home, again after every update that changes a plugin
  file. Until then the guard does not run there; `verify` says so.
- The event record drops an event when its lock is taken, the disk fails or the AIEWS home is missing; it is never
  read by AIEWS and never blocks a control. Guard events appear at turn end, not at the moment of the denial.
- The release-closure check reads local tags only: run `git fetch --tags` before relying on it.

# Job Packet (proposal) — JP-AIEWS-09500: controls you can see working

**This document is a proposal, version 1 (2026-11-27).** It authorizes nothing. It was written by the Project
Orchestrator of mission JP-AIEWS-09500-R for the Strategic Companion to review and the Human to decide. Its steps
are not steps of that mission and nobody may execute them from this file: a GO turns it into a dispatched Job
Packet with its own plan in `project/plans/`.

Language of the reports: Spanish (step READMEs in English, as the repository's evidence is). Evidence: [research.md](research.md) (sources and matrix; ids such as V2 or G1
below are its rows) and [dogfooding.md](dogfooding.md) (0.9.400 in real use).

## Objective

0.9.400 made the controls act. In use, three of them could not be seen working: the setup said Codex's hooks were
trusted when Codex would not run them, the guard's probe could not prove the guard on Codex, and the report check
failed honest reports. 0.9.500 makes every control show that it is running and judge correctly, on the three
channels, and turns the failures already met into a regression set, before anything larger is built.

Not in the objective: new layers of bots, a new coordinator, or savings claims. The evidence does not support
deciding them yet (research, sections 2.4 and 2.5).

## Context and source owners

- Repository `icaceresc/aie-ws`. Baseline for every measurement: `main` `2a34a14` = tag `v0.9.400`, installed on the
  personal PC (Claude Code 2.1.332, Codex CLI 0.172.0 with two homes, Antigravity CLI 1.5.18, Orca 1.4.280).
- Candidate branch `release/0.9.500` (created from `2a34a14`). It already holds, or has open PRs for, the pilot
  changes of the research mission (table below).
- Owners: setup engine `deployment/setup/aiews_setup.py`; guard, report check, continuity and memory under
  `deployment/continuity/aiews-continuity/hooks/`; Evidence Loop `deployment/evidence-loop/`; token meter
  `tools/token_meter.py`; Smart Routing `integrations/orca/smart-routing.md` and
  `skills/aiews-orchestration/references/worker-routing.md`; Worker Core `worker/aiews-worker.md`; CI
  `.github/workflows/aiews-checks.yml`.
- Verified facts and their limits are in `dogfooding.md`. The S2 cost baseline of 0.9.400 describes the work
  workstation (662 Claude Code sessions, one month, mixed work); it is not a baseline for this packet's steps.

## Already delivered by the research mission (pilot)

| Change | Problem it closes | State |
|---|---|---|
| C1 `trust:codex` verifies Codex's plugin content hash | False PASS while Codex runs no AIEWS hook | PR #40 merged as `e5147b4`; reviewed head `caa2668` (Claude Sonnet, three rounds); CI green |
| C2 `aiews_report.py check --branch`: remote-only branch, exact refs, exact `ls-remote` match | Exit 2 on a reviewer's clone; a false PASS on a stale branch found in review | PR #39 merged as `ffcab5d`; reviewed head `4729dbd` (Codex, three rounds); CI green |
| C3 guard: liveness canary | No model-independent proof that the guard runs on a channel | PR #42 merged as `cd9c231`; reviewed head `0695a65` (Claude Opus, two rounds); CI green; live PASS on Claude Code and Antigravity, Codex pending the Human's install. The second half first attempted in C3, denying launch flags that switch hooks off, was withdrawn after review and is decision 8 below |
| Docs: release status of 0.9.400, headroom command in Smart Routing, state of ORCA-4, recurring Codex trust | Closure drift; quota treated as UNKNOWN though Orca reports it | research PR #41 |

Details, costs and the review findings are in `dogfooding.md`, sections 6 and 7.

## Scope

- **In:** the steps below, on `feat/09500-*` branches with PRs into `release/0.9.500`.
- **Out:** `main`, tags and releases; AIEWS Monitor's repository (this packet only defines the record it would
  read, step 5); Orca itself (requests stay in `integrations/orca/orca-requests.md`); the user's own agent settings,
  credentials and homes; the work workstation.
- **Prohibited:** installing a candidate into the real homes (use an isolated root or a fixture); any flag,
  setting or identity change that switches a control off; personal data, credentials or transcripts in specs,
  items, reports or the event record.

## Steps

Order is by evidence and by what later steps need. Owner of every step: the Project Orchestrator of the 0.9.500
mission, with an implementing Worker and a reviewer of another agent family chosen by Smart Routing; the Companion
is the A2 gate, the Human the A3 gate. Each step is done when its acceptance line is shown with commands and
outputs in a step README under `evals/aiews-09500/`, its PR has green CI and an independent review with nothing
open.

How a candidate is exercised live without installing it (shown in the pilot): Claude Code loads the candidate
plugin with `--plugin-dir`; Antigravity loads a workspace-level hook from a disposable repository
(`.agents/hooks.json`); Codex has no such route, because its hooks need the Human's `/hooks` trust, so a live Codex
check of a candidate happens only after the Human installs it (the validation before integration). No step asks
anyone to switch a control off: "the guard is not running" is tested with a fixture whose guard log has no canary
event, never by pausing a real guard.

| # | Step | Depends on | Baseline (0.9.400) | Measurable acceptance | Stop condition |
|---|---|---|---|---|---|
| 1 | **Trust and liveness after install.** `verify --live` runs the canary on each detected channel and reports it per channel; `install` ends by naming every Codex home that needs `/hooks` and why (rows G1, I1) | C1, C3 merged | `trust:codex` PASS with stale content; live probe on Codex 0 of 3 denials (`dogfooding.md` sections 2 and 3) | (a) In an isolated root where one plugin file changed after trust, `verify` says 3 of 3 hooks need `/hooks` (was PASS). (b) A unit test of the live check: a fixture log with a `canary` event for a channel gives "live", a log without one gives "not live". (c) With the candidate loaded by the routes above, one `canary` event each for Claude Code and Antigravity, 2 of 2. (d) Codex: the exact command and the expected line are in the step README as a Human validation item, not as a result | The canary cannot run on a channel without bypassing a trust or permission step: stop, report that channel as MANUAL |
| 2 | **Report check that judges correctly.** A `--reviewed-sha` claim is compared with the PR head (V1); `token_meter.py tasks` prints the models seen per task so a report quotes observation, not self-report (C-2); and, only if the Companion decides so below, an unknown hex id in prose gives REVIEW instead of FAIL (V2) | C2 merged; V2 on its decision | 2 of 3 first delivery reports falsely FAILed, 4 tokens (`dogfooding.md` section 5); the observed model is available only through a separate `summary` call | A review of an older SHA than the PR head gives FAIL; `tasks --task <id>` shows the model column for a Claude Code and a Codex task. With V2: the report texts in `evals/aiews-09500/report-check-fixtures/` give 0 false FAIL, and a fabricated id passed with `--commits` still gives FAIL | The decision on V2 is "keep FAIL": that part is dropped, the rest stands |
| 3 | **Regression set from real failures.** One scripted offline case per failure already met, each with a deterministic grader (V3): stale Codex trust (content hash, canonical home path); remote-only branch, decoy ref and non-ASCII branch name; the canary answered in each agent's payload shape and absent when the guard is paused in a fixture; the guard's expected-deny and expected-allow lists, with the three false positives met in the pilot recorded as they are today (G4); an unreported guard denial gives REVIEW; the fire test's exposure. With V2, the hex-id reports | C1, C2, C3 merged | No such set; each failure was rediscovered by hand | At least 7 offline cases under one runner in CI, each shown failing on a `v0.9.400` checkout and passing on the candidate (a table of cases × 2 results); the runner finishes in under 5 minutes on the CI's Ubuntu job | A case cannot be made deterministic: keep it as a documented manual check, not a flaky test |
| 4 | **Closure and start checks.** A release-closure check in `aiews_continuity.py check`: when the repository has `distribution/RELEASE-<version>.md` for the version in `distribution/plugin.json` and a Git tag `v<version>` exists locally, that release note must not say candidate and `project/context.md` must name the version as adopted; without those files the check is skipped (S2). A test that the continuity text stays under Claude Code's 10,000-character cap for a fixture with a 60-step plan whose steps are 300 characters each (S3). `plan` lists leftovers of removed channels as an optional cleanup (I3) | — | Context and release note said "candidate" after the release and the check passed; no size test; OpenCode entries still in `state.json` | The closure fixture (tag present, "candidate" release note) fails the check (was PASS) and a repository without those files still passes; the measured size for the stated fixture is in the README and under the cap; `plan` on a state file with OpenCode entries lists them and changes nothing | A check would need the network or `gh` at session time: keep it local (tags already fetched) or leave it to CI |
| 5 | **One local record of what the controls did.** An append-only event file under the AIEWS home with a versioned schema: guard deny, exposure and canary; report-check verdict; live-loop verdict; session start with channel and version. Writers only; no reader, no transcript text, no command, no value (S4). This is the contract AIEWS Monitor would consume | 1; the Companion's decision on the schema | Three unrelated outputs; allows and starts leave no trace | A scripted fixture produces at least one event of each kind; a test proves no event holds a command, an output or a credential value; the schema is one page in `deployment/continuity/README.md` with a version field; `evals/aiews-09400/s1-guards/bench_guard.py`, run before and after on the same machine, shows the guard's subprocess p50 within 15% | The record would need content to be useful: stop and bring the question to the Human |
| 6 | **Reviewer brief.** A template beside the Job Packet template with the rules every review of the pilot had to restate: read-only, one uniquely named scratch folder, never delete, reviewed SHA recorded, test strings in files, verdict and severities (V5) | — | Rewritten by hand for each of the pilot's reviews | The template exists and the reviews of this mission's later steps are dispatched from it (their packets cite it) | A rule in the template conflicts with the orchestration Skill's validator: keep the Skill's wording |
| 7 | **Measure before designing.** Four small experiments, no product change: (M1) does Codex count the global `AGENTS.md` toward its 32 KiB project budget; (M2) are all ten AIEWS Skill descriptions listed on each channel with the usual plugins; (C-1) do Antigravity's headless output and transcript carry usage a meter can read; (C-4, only with the Human's decision) five paired runs of one small task on two setups, with cost and review outcome | 2 (models per task) for C-4 | UNKNOWN for all four | A results table with a yes/no or a number for each, the command that produced it, and one line each: act (with a proposed step) or leave | C-4 would exceed a fifth of a provider's 5-hour window: split it across windows or stop |
| 8 | **Text for the cases the sandboxes create** (only with the Human's decision). When a runtime denies `.git`, the Worker leaves the tree and reports the exact error, and the Orchestrator commits by path after its checks (Worker Core); a headless Antigravity run is judged by its artifacts, never by exit code 0 (Orca loop reference) (G3) | Human's decision below | Met in the 0.9.400 validation, handled from memory | Both paragraphs exist in their owner files; the Worker Core's size after the change is reported against 12,934 bytes; `evals/aiws-orchestration/validate.py` passes; one fixture run on Codex `workspace-write` ends with the tree left and the error reported | The Human prefers another rule: follow it |
| 9 | **Closure 0.9.500.** Version, release note with the `/hooks` step stated as recurring for Codex, the places that still say `/hooks` "once" (six READMEs, `INSTALL.md`), plan and context closed; final PR `release/0.9.500` → `main` opened and not merged | 1 to 6 (7 and 8 as decided) | — | All CI jobs green on the final PR; `aiews_continuity.py check` PASS; the closure check of step 4 demonstrated on a fixture carrying this version (the real tag does not exist before integration); a rollback rehearsal in an isolated root | A CI job fails on the final PR: fix it or report it, never present the PR as ready |

Steps 1, 2 (V1 and C-2), 3, 4 and 6 can start at GO with no further decision (C1, C2 and C3, which steps 1 to 3
build on, are merged into the candidate branch). Step 5 needs the Companion's approval of the schema. C-4 in step 7 and all of step 8 wait for the Human.

## Decisions requested

**From the Companion (A2).**
1. V2: an unknown hex id in a report's prose gives REVIEW instead of FAIL. Evidence: 2 false FAILs in 3 reports
   of the pilot; explicit `--commits` keep FAIL. Recommendation: yes.
2. The schema of the event record of step 5, before code.

**From the Human (A3).** Each has its evidence in `research.md`; none is assumed.
1. Integrating `release/0.9.500` into `main`, and the tag.
2. C-4, paired runs: it spends quota to buy the first measured routing evidence (about ten extra small tasks).
3. A paragraph in the Worker Core for the `.git` case (step 8). The Worker Core is loaded in every session of
   every agent.
4. Native deny rules as optional hardening (G2): Claude Code runs unsandboxed on native Windows and the vendor's
   documented place for a hard deny is the permission system, which lives in the user's own settings. Options:
   document them for the Human to apply; let setup write them with consent; leave as is.
5. Codex managed hooks (I2): machine policy would end the `/hooks` step after every release, and moves trust from a
   per-user review to an administrator's configuration. Options: keep manual trust; adopt on machines the owner
   administers.
6. A project-declared check command for the turn-end loop (V4), so the Evidence Loop can act in repositories that
   do not follow its fixture layout, AIEWS's own included. It changes what the loop trusts.
7. The bot hierarchy (Head of Engineering, specialist leads). The sources price each layer ("over 20x" for a full planner/generator/evaluator harness in Anthropic's one
   comparison; here, 51,280 to 55,050 tokens read at the first call of each of four Claude Code sessions, a figure
   not available for Codex or Antigravity) and support an independent verifier role more directly than a relay role. A decision would need,
   per role, the failure it prevents and how that is measured. Not recommended as decided either way.
8. Which launch switches that start an agent without its hooks the guard should deny (G5). The pilot's first
   attempt showed the list is longer than it looks (Codex: the hook-trust bypass flag, `features.hooks` and
   `features.plugins` overrides, a disable-feature option, ignoring the user config; Claude Code: the
   `disableAllHooks` setting, bare mode, safe mode and their variables; AIEWS's own `AIEWS_GUARD` and
   `AIEWS_LIVE_LOOP` switches; any of them inside `orca terminal create --command` or behind a package launcher)
   and that some of these are ordinary options for scripted runs. Options: deny the whole list for agents; deny
   only what removes AIEWS's own controls; leave it to prose and to the trace check. Whatever is chosen is
   implemented as a separate rule with a base-parity test, never by changing how existing rules read a command.

## Authority (as proposed)

- **Autonomy:** A1 inside each step; A2 through `ask` to the Companion; A3 to the Human.
- **Authorized at GO:** change branches, commits, push of change branches, PRs into `release/0.9.500` and merge
  into it after green CI and a resolved independent review of another family; tests, live sessions on the three
  channels with fake fixtures, re-validating AIEWS's own hook trust in Codex with `/hooks`; Workers through Orca
  with Smart Routing, requested and observed setup recorded.
- **Not authorized without a new GO:** `main`, tag, release, installing a candidate into the real homes, changing
  user settings, anything in the Human's list above.

## Stop conditions

Those of the Job Packet template, plus: a control would have to be switched off to test another; a step's
acceptance cannot be measured as written (bring the measurement problem, do not relax the line); a provider below
a fifth of its 5-hour window with no sufficient alternative.

## Report

One `worker_done` per step and one at closure, three sentences each, with the step README as the detailed
record: changes by file, checks and results, skipped checks and why,
verified versus expected, requested versus observed setup, cost of the step from the token meter, open issues,
repository state.

## Dependencies outside this repository (listed, not started)

- **AIEWS Monitor:** would read the event record of step 5 (schema version, file location, rotation) and the token
  meter's JSON output; it needs the canary kind to show "guard live per channel", and a stable task id in events
  (the Orca task id already present in a worker's first prompt). Nothing in Monitor's repository is edited by this
  packet.
- **Orca:** ORCA-1 (credential in the worker's environment) still open and still the structural fix for the
  exposure class; ORCA-3 (usage on the task) open; ORCA-4 delivered for Claude and Codex, open for Antigravity and
  as a quota-only command; ORCA-5 and ORCA-6 not re-tested.

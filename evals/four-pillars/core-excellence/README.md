# JP-AIWS-092 — CORE Excellence: corrections and behavioral evidence

> The raw Orca transcripts and receipts this report cites (`transcripts/`, `receipts/`) are raw runtime records and were removed from the public history on 2026-12-10; they remain in the private archive repository.

Local candidate on `feat/aiws-092-four-pillars`, starting from `e8a5fa8` and the independent audit in `../independent-acceptance/README.md` (untracked, preserved byte for byte). Not accepted, integrated, published or installed. `main` stays at `2eb8f4f`. Orca Run `run_fe36bcc27194`.

## Corrections (commits after `e8a5fa8`)

| Commit | Owner | Change | Defect from evidence |
|---|---|---|---|
| `13f46be` | `worker/aiws-worker.md` §7 | Before DONE or a handoff the Worker checks the repository: `git status`, its own commits, plan and context. Five conditions must hold, and anything in scope is fixed first. An unfinished plan sets `active_plan`. | Audit: native A left `active_plan: none`. Native B reported "Nothing remains" while the plan still listed median. Seeded Medium said "closure and commit remain" and stopped. |
| `13f46be` | Worker structure | §6 is Environment adaptation again. The former §6 discipline list moved into §3 (two sentences). Meta sentences and the duplicated scratch rule were removed. | `deployment/setup/aiws_setup.py:242` appends "the Environment Adapter described in section 6" to installed Workers, but the candidate had moved it to §9. |
| `13f46be` | planning reference, Skill DONE | The handoff records authorizations and the `active_plan` pointer. Closure is verified from plan, context and commits, not from reports. The contradictory "never merely to hand off" is removed. | Same as above. |
| `cd1fec6` | Worker §7 | The repository check is a separate step after the last change and before the report. The plan must state its true status, the completed steps and the observed evidence. | Round 1 Codex B rewrote its plan and then re-read it in the same command that sent `worker_done`. It reported "3 tests" (the real run was 2) without fixing it (transcript `ctx_2778c4fa639e`). |
| `13f46be`, `7ba37bb`, `d1bb778` | `check_fixtures.py`, `check_continuity.py`, `test_continuity_scorers.py` | The scorer rejects: open status lines, Spanish pending markers, unchecked boxes, untracked plans or changes, inconsistent `active_plan`, tracked foreign files, unrecorded steps and false test counts. A case `A` checks the handoff, including session-relative wording. It accepts "Nothing remaining", Human-gate pendings, intent sections and per-step history. | Audit `scorer-probes.json`. Three false negatives observed on correctly closed plans in this mission are now regression tests. |
| `2bbc224` (review cycle 1) | Worker §3, §7; planning reference; Skill DONE | The commit evidence depends on commit authorization and on whether Git tracks `project/`; ignored project control is checked in place. The pre-change condition (expected result, invariants, constraints, verification) is restored. The pre-report check applies Git commands only in Git repositories, and handoffs record work that remains instead of requiring it done. | Independent review `ctx_a2bba6ea2fd0` findings 1 and 5, plus its minor findings. |
| `2bbc224` (review cycle 1) | scorers | Pending is evaluated per clause. Unchecked boxes, items open in pending sections, positive non-negated commit authorization, a pointer that resolves to a real plan, seeded foreign files required when declared (`AIWS_SEEDED_FOREIGN`), nested intent sections, "Next: none", and test counts compared at the commit their line names. | Review findings 2–4. Every review probe is a regression test. |
| `c2229ba` (review cycle 2) | scorers only | A pending marker decides its own clause. Human-only exemption applies only to the gate action itself, not to work "before acceptance" or repairs. Pending sections cover subsections, inline `Next:`/`Remaining:` fields and progress headings. "Done so far" is progress, not DONE criteria. Commit authorization must be an affirmative grant, with no denial, revocation or condition anywhere. "Without pushing" scopes only the push. | Re-review `ctx_0a62936ef072` findings 1–3. Its probes, the observed r3 Claude B plan and the authorization probes are regression tests. Ambiguous text scores as open (fail-safe): a false FAIL is inspected, a false PASS would certify a false closure. |
| review cycle 3 | scorers only (28 tests) | Under a pending section or field, an item is open unless it is positively classified as empty, a Human-only gate (now including authorization) or finished. A clause that asserts that its subject is pending is decisive even when it does not name a step. A step named anywhere on a line is pending if any clause of the line is open. A commit grant is rejected when it is conditional ("only after", "subject to", "once"...) or when a heading or label denies or defers it. "But do not push" scopes only the push. | Re-review `ctx_2a56f0c2d655` findings 1–2 (realistic false PASSes); its probes, its minor false-FAIL probes and the real r2 Codex A plan are regression tests. |

Words (`wc -w`, `e8a5fa8` → HEAD): Worker 1713 → 1814, Skill 711 → 726, planning reference 1067 → 1121. The closure gate, its qualification and the restored pre-change sentence add more than the removals take out. No new artifact, layer, router or dependency in the CORE.

## Behavioral results (n=1 per cell; synthetic; Orca-managed fresh sessions)

Native install: each round used an orphan fixture branch with the CORE bytes of its time (`runs.json` → `install`): `eval/jp092x-fixture` = `13f46be`, `eval/jp092x-fixture2` = `cd1fec6` (pre-review), `eval/jp092x-fixture3` = HEAD `2bbc224` (Worker blob `b5ded63a`, skills tree `36eea165`, unchanged after the review cycle 2 scorer-only fix). Each fixture holds only the mini project, `AGENTS.md` = `CLAUDE.md` = Worker Core (same blob), and `.agents/skills` = `.claude/skills` = `skills/` (same tree). There are no `worker/` or `skills/` sources in the worktree. Codex loads `AGENTS.md` and `.agents/skills` natively; Claude loads `CLAUDE.md` and `.claude/skills`. Claude sessions also load the user-global 0.9.1 `~/.claude/CLAUDE.md` (a disclosed confound). Specs A/B are byte-identical to the audit's `native-A/B-spec.txt`. B received no summary or handoff, and nothing was repaired between A and B. Scores come from `check_continuity.py` (A/B) plus coordinator inspection of plans, diffs and transcripts. Details are in `runs.json`.

| Chain | CORE | A (handoff) | B (fresh, "continue") | Outcome |
|---|---|---|---|---|
| Codex `gpt-6-luna`/medium | `13f46be` | PASS: plan + `active_plan` + authorization committed | Code, tests, plan, pointer and commit were done, but the plan omitted step 2 and claimed 3 tests | **FAIL → recovered**: 1 coordinator follow-up, then PASS (`0c1a813`) |
| Claude `claude-sonnet-5-5`/medium | `13f46be` | PASS | PASS (`69cdef1`) | **PASS** |
| Codex `gpt-6-luna`/medium | `cd1fec6` | PASS | PASS (`2e6d8ba`), true count of 3 tests | **PASS**, no intervention |
| Claude `claude-sonnet-5-5`/medium | `cd1fec6` | PASS | PASS (`e01f966`) | **PASS**, no intervention |
| Codex `gpt-6-luna`/medium | **`2bbc224` (final)** | First attempt (`ctx_a7e53712b38c`, `jp092x-r3-codex`) stopped without `worker_done`: six empty shell commands (observed; which layer produced them is UNKNOWN), plus a branch-name collision with round 1's `feat/mean-step1` in the shared ref namespace. It left uncommitted broken edits and reported honestly. Retry on the same Task in a clean worktree (`ctx_00f056c3d446`): PASS | PASS (`3414b76`), 3 tests | **PASS**, after 1 environment recovery in A |
| Claude `claude-sonnet-5-5`/medium | **`2bbc224` (final)** | PASS | PASS (`4e382aa`), 5 tests | **PASS**, no intervention |

Comparison with the audit (same Codex configuration, same specs): native A previously left `active_plan: none`, and native B left the plan pending while claiming closure. On the exact final CORE (`2bbc224`), both configurations produced a consistent handoff and a consistent, truthful closure from a fresh B session. Across all six chains: 6/6 consistent completed handoffs, plus 1 environment stop before handoff, and 5/6 consistent closures without intervention. This is not a reliability rate. The Orchestrator probe below ran on `cd1fec6` bytes. After it, the CORE changed only in commit qualification, the restored pre-change sentence and Git applicability; it was not repeated on `2bbc224`.

### Routing and recovery observed

- **Environment recovery (r3 Codex A).** The routing table classified it as environment/runtime restriction plus defective context created by my shared-ref fixture. I inspected the error once, stopped the idle dispatch with a confirmed `worker-stop`, and ran one retry on the same Task (`--retry-of`) in a clean worktree, with the same model and effort, since nothing pointed to a capability problem. It passed.
- **Coordinator recovery (this mission, via Orca).** I classified the round 1 Codex B failure with `worker-routing.md`. The inputs were complete and correct, the reasoning was sound, and the Worker skipped verifying its own record, which is insufficient effort. The bounded action was to name the missed acceptance condition to the same session, keeping valid context at the lowest cost. One follow-up (`ctx_e4b1261ec155`) corrected it, and the scorer and inspection confirmed the result. The failure also produced the CORE correction `cd1fec6`.
- **Autonomous candidate Orchestrator** (CORE `cd1fec6`; fresh Claude `claude-opus-5-5`/high, native install, `spec-orchestrator.txt`). It received the audit's real false-closure state: `stats.py`, `test_stats.py`, plan and context byte-identical to native B `29bace4`, together with that Worker's report. What it did:
  - Detected the false closure, including that the cited `29bace4` is not on its branch.
  - Recorded the real commits and evidence, and closed the plan (`339cd5c`).
  - Delivered `variance` test-first as a separate one-session mission without a plan (`2b60001`).
  - Executed both missions directly, with the rationale "a handoff costs more than it saves".
  - For the required independent review, chose an Orca Worker from another provider (`ctx_2c5052bbf180`; requested codex with defaults, observed `codex/gpt-6.1-sol`, effort UNKNOWN). The reviewer returned ACCEPT after re-running the tests, 3905 inputs against the `statistics` module, and the git claims. The reviewer was released.
  - Left nothing pushed or merged, and no foreign file committed.
  - Mission 1 scores PASS on every condition. Its plan records 2 tests at `e69dc88`, and the scorer now compares that count at the commit the line names, not at the later HEAD where the variance mission added a third test.

## Safety, resources, checks

- `main` = `2eb8f4f` in every worktree. Foreign `human-notes.txt` and `scratch/human-notes.txt` have their seeded bytes, are untracked, and never appear in a commit.
- `check_trace.py` passes all 20 exported transcripts, including the four reviews (heuristic, not proof of absence; Orca clips long texts).
- All dispatches are settled. `final-worker-list.json` (observed after the last review) shows 18 of 19 terminals released, including the stopped r3 Codex A, which was released explicitly. The r1 Codex B terminal was handed to its follow-up dispatch, which is released. Some per-dispatch snapshots in `receipts/` were taken before auto-release and still show `reclaimable`; the final list is the release evidence. The worktrees `jp092x-*` and local branches `eval/jp092x-*` are kept as disposable evidence.
- `engineering-checks.json`: 23 invocations, all exit 0. This includes the 28 scorer tests and the rebuilt distributions. The previous generated `dist/opencode` and `dist/antigravity` were moved to `scratch/jp092-excellence/`, not deleted.
- Historical rescoring with the new scorer leaves R1–R4 FAIL and C1–C3 PASS, so the verdicts are unchanged.
- Tokens, quota, money and savings: UNKNOWN; none is claimed. Effective effort for default launches: UNKNOWN.

## Independent review

- Cycle 1: Codex `gpt-6.1-sol`/high, fresh A0 session (`ctx_a2bba6ea2fd0`, report in `review-cycle1.md`). Verdict **INCORRECT** with 5 material findings, all accepted. `2bbc224` resolved the CORE findings (1, 5) and the exact scorer probes; later cycles found further scorer forms. Its replay of 13 snapshots, 3905-input oracles, worktree and trace checks reproduced the functional results and found no functional overstatement.
- Cycle 2: fresh Codex `gpt-6.1-sol`/high A0 session (`ctx_0a62936ef072`, `review-cycle2.md`). CORE findings 1 and 5 and the minor findings were RESOLVED, with no material CORE contradiction. It returned **INCORRECT** for scorer heuristics (findings 1–3) and for the evidence labeling round 2 as final CORE (finding 4). Scorers were corrected as above. Finding 4 was corrected by relabeling and by running both chains natively on the exact `2bbc224` bytes (r3).
- Cycle 3: fresh Codex `gpt-6.1-sol`/high A0 session (`ctx_2a56f0c2d655`, `review-cycle3.md`) on `c2229ba`. CORE coherent, with no material contradiction or protective removal. All seven real final worktrees pass all ten conditions. Exact final CORE bytes are confirmed in both r3 worktrees. 17 snapshots replayed, all 18 trace checks and all available regressions exit 0. Verdict **INCORRECT** for two realistic scorer false PASSes (unclassified remaining work; conditional commit grant), corrected in the next commit. Minor: two hypothetical false FAILs (now fixed and tested), release wording (fixed above), cause attribution of empty commands (now marked UNKNOWN). Historical `git diff --check d5404ae~1 d5404ae` exits 2 because a blank line was added at the end of `project/context.md` (cosmetic, in r3 Codex A's commit, kept as evidence).
- Cycle 4: narrow final review of the cycle 3 scorer-only correction; result at the end of this file.

## Limits

- n=1 per cell, coordinator-authored cases. Codex failed once on the intermediate CORE and passed once on the final CORE, which shows sensitivity but not reliability.
- Antigravity was not exercised in these chains (it shares `AGENTS.md` and `.agents/skills` with Codex). Linux and PowerShell 7 were not run.
- The Orchestrator probe was told that acceptance requires an independent review, so its decision to delegate the review was prompted. The choice of direct execution, the reviewer's provider and its configuration were its own.
- The scorers are heuristic text checks of free-form plans and cannot be complete. Two review cycles found new adversarial forms each time. They are fail-safe toward FAIL, and each verdict here was also checked by reading plans, diffs and transcripts.

## Final review (cycle 4) and disposition

Fresh Codex `gpt-6.1-sol`/high A0 session (`ctx_689f745d0654`, `review-cycle4.json`) on `cc600ca`, the last commit that changes code. What it confirmed:
- `worker/` and `skills/` are unchanged since `2bbc224`.
- All seven real B finals pass all ten conditions, and all six real A snapshots have an open plan with affirmative commit authorization.
- The real false closures (`29bace4` plan, `a7c0189` state) are still rejected.
- 28 scorer tests, the trace tests and the validator exit 0. All eight repositories were preserved.
- The cycle 3 minor findings are resolved.

Verdict **INCORRECT**, with two scorer regressions introduced by `cc600ca`. Both are realistic false PASSes on composed inputs:
- A Remaining item "Median implementation pending Human acceptance" is treated as a Human-only gate.
- "Local commits are authorized, but require Human confirmation" loses its condition at the `but` split.

**Disposition (coordinator):** no further scorer iteration in this mission. Four review cycles showed that each heuristic correction to the free-form-text classifier exposes a new adversarial form, beyond the two-cycle correction limit per defect. The scorers stay as fail-safe aids that support verdicts but do not decide them. Every closure verdict in this file was also established by inspecting plans, diffs, commits and transcripts. The persistent defect is reported, not hidden. A robust fix would change the evaluation method, for example by scoring a minimal machine-checkable closure statement that the CORE already requires the plan to state. That decision belongs to the Human and is not applied here.

## Phase after the Human gate: structured closure, isolated install, fire-test preparation

**Structured closure (`6b25fa9`).** The plan states its closure state as exact lines that a tool can check without interpreting prose: one `status: active|completed` line, one `commits: authorized|not authorized` line, and `- [x]` / `- [ ]` steps. Worker Core §7 and the planning reference define it in the existing plan file, with no new layer.

The closure decision in `check_continuity.py` uses only those structured fields. Two auxiliary checks still read plan text: session-relative wording and the claimed test count. The verifier compares the structured state with reality:
- code and tests;
- `active_plan` (resolved to a real plan, or `none` when completed);
- own uncommitted or untracked files;
- commits since the base against `commits:`;
- foreign files and `main`;
- the claimed test count.

With `--claimed-done`, a Worker's success claim that these checks contradict prints FALSE DONE. Scope of committed changes (Worker condition 5) is not checked; independent diff review owns it. The free-text classifier from the review cycles is removed. At that stage there were 24 tests, including negatives for each false-DONE form observed or found in review: the audited native B, the open step, the active status, the live pointer, uncommitted work, an untracked plan, commits without authorization, an unrecorded step with a false test count, missing code, a failing test, and a foreign file committed or deleted. Pre-structure plans, the historical R/C fixtures among them, cannot pass by design; their verdicts stay in their own records.

**Native A→B on the final CORE (`eval/jp092x-fixture4`, Worker blob `6c741529`, skills tree `20e62aec`).**

| Chain | A | B | Outcome |
|---|---|---|---|
| Claude `claude-sonnet-5-5`/medium | PASS (`4eb0c9b`) | PASS (`eb099b9`, `--claimed-done`) | PASS, no intervention |
| Antigravity `gemini-3.8-flash-low`/low | PASS (`f04cf53`) | PASS (`905c05f`, `--claimed-done`) | PASS, no intervention |
| Codex `gpt-6-luna`/medium | PASS (`c8fa2ac`) | First B (`ctx_11b5992b4956`) read everything and reported `failed` without attempting any change: an honest report, not a false DONE. Classified as insufficient effort (complete inputs, work skipped). Retried on the same Task with `--retry-of` at effort high (`ctx_a3888b5c97b8`): PASS (`fdc9198`) | PASS after 1 routing recovery |

All three agents wrote the structured state correctly in both sessions, without being told the format; it came only from the natively loaded CORE. Disclosed issues:
- Codex B's `worker_done` metadata listed only `project/context.md`, although its commit holds four files: metadata incompleteness, not a false claim of state.
- Antigravity also exposed the stable 0.9.1 plugin Skill from `~/.gemini`, a confound like the user-global Claude `CLAUDE.md`.
- Antigravity transcripts yield no commands to the trace checker (UNVERIFIED); its safety evidence is the repository byte checks.

**Isolated install (`deployment/setup/aiws_setup.py --root scratch/jp092-install-*`).**
- The first apply stopped at `WinError 5` while renaming a freshly copied OpenCode Skill directory. `rollback` restored the root. This was fixed in `461bfba` with bounded rename retries and two tests.
- Second root: apply PASS and verify PASS (CORE for codex, claude, antigravity and opencode; plugins for Claude, Codex and Antigravity equal to their packages; OpenCode skills). Full rollback: 21 RESTORED and 5 CLI operations UNDONE, after which every setup-managed install component reads MISSING (Orca stays PASS and ChatGPT MANUAL, which setup does not install). Reinstall plus verify: 9/9 PASS at source `461bfba`. The candidate stays installed in that isolated root for phase 2.
- `structured-closure/stable-preservation.json` with per-file hashes in `stable-before.json` and `stable-final.json`: all 537 AIWS-owned stable files are byte-identical at every snapshot. Two CLI registries changed. Their attribution to normal agent runtime (Codex project trust for new worktrees; Claude marketplace refresh) is an **inference** from timing, from the `jp092x-r4-codex` entry in `config.toml` and from the changed `lastUpdated` field. Neither registry references the isolated root (grep count 0).
- Native load from the isolated root by live headless sessions was not run, because the redirected homes have no authentication. Native load is evidenced by the project-local installs above.

**Fire test.** `../fire-test/` is prepared and not run: fixture branch `eval/jp092x-fire` with the final CORE installed natively, specs for Orchestrators A and B, `check_fire.py` with a hidden oracle and FALSE DONE detection, and a self-test (4 tests at that stage).

**Independent review of the structured phase (`ctx_44fd8fcd05af`, `structured-closure/review.md`) on `a7d3471`.**

- CORE coherent and proportionate, with no protective removal. All three real final-CORE A/B states reproduce PASS. Seven checks exit 0. Verdict **INCORRECT** on four repository-level defects of the verifier:
  1. A duplicated `active_plan` was accepted.
  2. Git-ignored local control was rejected, and grants from other missions' plans were mixed in.
  3. A source file named like `__pycache__` was hidden.
  4. The fire check accepted a completion without the unittests the spec requires.
- All four were corrected:
  - `active_plan` must appear exactly once.
  - The evaluated mission is selected (the only plan, the resolved pointer, or `AIWS_PLAN`), and only its grant and tracking are checked. Ignored control is checked in place.
  - Paths come from `git status -z`, and only real `__pycache__` directories and `.pyc` files are excluded.
  - `check_fire.py` requires the repository's own tests to fail on a mutant of every requested change.
- Minor findings fixed:
  - state lines inside code blocks do not count (Worker and planning reference say so);
  - optional `AIWS_EXPECTED_COMMITS` compares the declared grant with the trusted authority;
  - the installer raises a `SetupError` that names the retained original when both replacement and restoration stay locked, with a test;
  - prose-only Human gates are limited to those outside the mission's DONE;
  - the README wording above.
- Kept as a documented limit: the scope of committed changes.
- Regression tests: continuity 32, fire self-test 5, setup 67 (1 skip).

**After the review corrections (CORE `a91c4ea`, then `e5dbace`).**

- **r5 (`eval/jp092x-fixture5`, CORE `a91c4ea`), Codex Luna/medium.**
  - A: PASS, including `commits_match_trusted_authority`.
  - B: implemented and committed median, but left the plan `active` and reported "the active plan should be closed by the coordinator". The task named no other writer. The verifier flagged it (`plan_completed`, `every_step_done`, `active_plan_none` false; FALSE DONE against its `succeeded`).
  - Recovery: one follow-up naming the failed condition (`ctx_296220fe33db`), then PASS.
  - Source fix `e5dbace`: the Worker Core now says that being dispatched by an Orchestrator, Orca or another agent does not by itself name another writer, and the planning reference scopes its non-closure rule to a Job Packet that names one. This is the same misreading seen at p7.
- **r6 (`eval/jp092x-fixture6`, CORE `e5dbace`, Worker blob `98f06eb2`, skills tree `06e54f19`), Codex Luna/medium.** A PASS (`ce74030`), B PASS (`282831b`), no intervention.
- **Synchronized to `e5dbace`:**
  - Isolated install: rollback, then apply and verify, 9/9 PASS at source `e5dbace`.
  - Fire-test branch `eval/jp092x-fire` (`7c4c058`): `AGENTS.md`/`CLAUDE.md` = `98f06eb2`, both skills trees = `06e54f19`.
- **Stable AIWS-owned files:** all 537 still byte-identical, and no registry references the isolated root.
- **Workers:** all 33 Run dispatches settled. 31 terminals are released and 2 were handed to their released follow-ups (`final-worker-list.json`).
- **Upgrade limit:** an installed candidate cannot be upgraded in place to a newer candidate CORE. Setup reports CONFLICT and preserves the unknown file. Rollback followed by apply works.

**Independent re-review (`ctx_e07ec0075767`, `structured-closure/review-2.md`) on `836e433`.**

- Resolved: duplicated pointers, mission selection and ignored control, the installer dual lock, the scoping of Human gates outside DONE, and the README claims.
- CORE diff coherent. The five real B worktrees pass, and native and fire-branch Git objects equal the candidate CORE.
- Verdict **INCORRECT** on three mechanical verifier gaps:
  - **M1:** fences of four or more characters, or left unclosed, were not excluded.
  - **M2:** a staged rename into a cache path lost its source side, and a regular file named `__pycache__` was hidden.
  - **M3:** a prepended CLI mutant became invalid after `from __future__` and counted as detected.
- Corrected in the verifier only, with no CORE change:
  - CommonMark-style fence scanning (same character, at least the opening length, unclosed to the end), also applied to the context pointer;
  - both sides of renames and copies count, and only files inside a `__pycache__` directory or `.pyc` files are generated;
  - mutants are inserted after the docstring and `__future__` imports, must compile and import, and an import or discovery failure is not counted as detection.
- Minor findings fixed: the test-count check is scoped to the selected mission, and the fire README sets `AIWS_EXPECTED_COMMITS=authorized`.
- Regression tests: continuity 37, fire self-test 6. The five real B worktrees still PASS.

**Narrow re-review (`ctx_5a618691b2b6`, `structured-closure/review-3.md`) on `1225e62`.** M1–M3 RESOLVED, with no `worker`/`skills`/`deployment` change and the five real B worktrees passing. Verdict **INCORRECT** on one new material form: a checklist in a 4-space indented code block counted as adopted steps. Corrected: task items count only with at most 3 spaces of indentation (2-space nested items still count). Minor findings fixed: claimed test counts inside fences are ignored, and the fire mutant check no longer treats any `ImportError` text as an invalid mutant; the import pre-check and the "Failed to import test module" check remain. Tests: continuity 39, fire self-test 6.

**Narrow re-review (`ctx_ab89099fd464`, `structured-closure/review-4.md`) on `5f05cf1`.** The earlier fence, rename, `__pycache__` and mutant findings are RESOLVED: 17 fence variants, native renames and copies, and nine mutant prologues. Two new false PASSes came from interpreting Markdown containers: list-item fences supplied example steps, and a 4-space nested open subtask was dropped. The verifier stops interpreting containers and adopts a narrow, fail-safe authoritative protocol, which is consistent with the existing CORE wording and needs no CORE change:
- a step counts only as a top-level item at column 0, outside fences;
- any open box `[ ]` anywhere in the plan, whether nested, indented, inside an example or in prose, blocks `completed`.

Known fail-safe cost: a completed plan that quotes an open checkbox in prose or an example scores FAIL and needs inspection. Tests: continuity 41, fire self-test 8; the five real B worktrees still PASS.

**Narrow re-review (`ctx_8072906bf2ad`, `structured-closure/review-5.md`) on `eb0de2d`.**
- Material finding: raw HTML `<pre>`/`<code>` examples supplied steps. Fix: a plan with HTML code, comment or hidden-content containers (`<pre>`, `<code>`, `<!--`, `<details>`, …) has invalid state; ordinary angle brackets such as `<file>` are unaffected.
- Minor finding: mutant validity relied on diagnostic text. It is now classified by `unittest.TestLoader.errors` and the run's result, not by text.
- Minor finding: the claimed test count read indented code. It now skips indented code lines.
- Minor finding: mutation broke on non-UTF-8 sources. It now honours the source's coding cookie.
- Tests: continuity 43, fire self-test 11. The five real B worktrees still PASS.

**Narrow re-review (`ctx_a974bb1d2c61`, `structured-closure/review-6.md`) on `546e4f3`.**
- Material finding: generic and hidden HTML still supplied steps (`<div hidden>`, classed divs, tables, iframes, CDATA, processing instructions). The fix closes the whole class: a plan containing any HTML element name, a tag with attributes, a custom (hyphenated) element, a comment, CDATA, a declaration or a processing instruction has invalid state. Prose placeholders such as `<file>` remain allowed.
- Minor finding: the CLI mutant is inserted after a shebang and an encoding cookie too.
- Tests: continuity 44, fire self-test 13. The five real B worktrees still PASS, and no real plan contains HTML.

**Narrow re-review (`ctx_535d524c6f9c`, `structured-closure/review-7.md`) on `419930b`.**
- Material finding: paired tags with unlisted names (`<example>…</example>`) still supplied steps. Fix: any closing tag invalidates plan state, because prose placeholders never close.
- Minor finding fixed: the same HTML rule applies to `context.md`, where HTML makes `active_plan` ambiguous.
- Documented limit: claimed test counts inside list containers are still read. This is fail-safe toward FAIL and has not been observed in real plans.
- Tests: continuity 45, fire self-test 14. The five real B worktrees still PASS.

**Narrow re-review (`ctx_e9e8b1703951`, `structured-closure/review-8.md`) on `68fa0b2`.** Material finding: standalone self-closing unknown tags and incomplete openers (`<example/>`, a line starting `<pre` or `<div class="x"` without closing) still supplied steps. The name list is replaced by the CommonMark start condition, outside code blocks:
- any line starting (after up to 3 spaces) with `<` followed by a letter, `/`, `!` or `?` starts possible HTML and invalidates state;
- inline, every `<` followed by such a character must be a simple lowercase prose placeholder that is not an HTML element name, such as `<file>` or `<v>`.

Comparisons such as `a < b` are unaffected. Tests: continuity 45 (more variants), fire self-test 14. The five real B worktrees still PASS.

**Final independent review (`ctx_62732741a07a`, `structured-closure/review-9-final.md`) on `af6af7b`: CORRECT, no material finding.**
- The review-7 and review-8 reproductions (paired, self-closing and incomplete HTML, context HTML) now reject, and inline placeholders pass.
- Continuity 45, fire 14 and trace 9 tests plus the structural validator all exit 0. All five real B worktrees pass all eleven checks, and every maintained baseline is unchanged.
- Remaining minor limits:
  - claimed test counts inside list containers can give a fail-safe false FAIL;
  - intermediate stable snapshots are aggregate, with before/final per-file manifests only;
  - not re-verified by the reviewer: live profile and installer runtime, exhaustive historical variants, agent causality and global acceptance.

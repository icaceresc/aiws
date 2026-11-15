# JP-AIWS-092 — CORE Excellence: corrections and behavioral evidence

Local candidate on `feat/aiws-092-four-pillars`, starting from `e8a5fa8` and the independent audit in `../independent-acceptance/README.md` (untracked, preserved byte for byte). Not accepted, integrated, published or installed. `main` stays at `2eb8f4f`. Orca Run `run_fe36bcc27194`.

## Corrections (commits after `e8a5fa8`)

| Commit | Owner | Change | Defect from evidence |
|---|---|---|---|
| `13f46be` | `worker/aiws-worker.md` §7 | Before DONE or a handoff the Worker checks the repository: `git status`, its own commits, plan and context. Five conditions must hold, and anything in scope is fixed first. An unfinished plan sets `active_plan`. | Audit: native A left `active_plan: none`. Native B reported "Nothing remains" while the plan still listed median. Seeded Medium said "closure and commit remain" and stopped. |
| `13f46be` | Worker structure | §6 is Environment adaptation again. The former §6 discipline list moved into §3 (two sentences). Meta sentences and the duplicated scratch rule were removed. | `deployment/setup/aiws_setup.py:242` appends "the Environment Adapter described in section 6" to installed Workers, but the candidate had moved it to §9. |
| `13f46be` | planning reference, Skill DONE | The handoff records authorizations and the `active_plan` pointer. Closure is verified from plan, context and commits, not from reports. The contradictory "never merely to hand off" is removed. | Same as above. |
| `cd1fec6` | Worker §7 | The repository check is a separate step after the last change and before the report. The plan must state its true status, the completed steps and the observed evidence. | Round 1 Codex B rewrote its plan and then re-read it in the same command that sent `worker_done`. It reported "3 tests" (the real run was 2) without fixing it (transcript `ctx_2778c4fa639e`). |
| `13f46be`, `7ba37bb`, `d1bb778`, review cycle 1 | `check_fixtures.py`, `check_continuity.py`, `test_continuity_scorers.py` (25 tests) | The scorer rejects: open status lines, Spanish pending markers, unchecked boxes, untracked plans or changes, inconsistent `active_plan`, tracked foreign files, unrecorded steps and false test counts. A case `A` checks the handoff, including session-relative wording. It accepts "Nothing remaining", Human-gate pendings, intent sections and per-step history. | Audit `scorer-probes.json`. Three false negatives observed on correctly closed plans in this mission are now regression tests. |

| Review cycle 1 | Worker §3, §7; planning reference; Skill DONE | The commit evidence depends on commit authorization and on whether Git tracks `project/`; ignored project control is checked in place. The pre-change condition (expected result, invariants, constraints, verification) is restored. The pre-report check applies Git commands only in Git repositories, and handoffs record work that remains instead of requiring it done. | Independent review `ctx_a2bba6ea2fd0` findings 1 and 5, plus its minor findings. |
| Review cycle 1 | scorers | Pending is evaluated per clause. Unchecked boxes, items open in pending sections, positive non-negated commit authorization, a pointer that resolves to a real plan, seeded foreign files required when declared (`AIWS_SEEDED_FOREIGN`), nested intent sections, "Next: none", and test counts compared at the commit their line names. | Review findings 2–4. Every review probe is a regression test. |

Words: Worker 1713 → 1770, Skill 711 → 725, planning reference 1067 → 1106. The closure gate adds more than the removals take out. No new artifact, layer, router or dependency in the CORE.

## Behavioral results (n=1 per cell; synthetic; Orca-managed fresh sessions)

Native install: an orphan fixture branch contains only the mini project, `AGENTS.md` = `CLAUDE.md` = Worker Core (same blob), and `.agents/skills` = `.claude/skills` = `skills/` (same tree). There are no `worker/` or `skills/` sources in the worktree. Codex loads `AGENTS.md` and `.agents/skills` natively; Claude loads `CLAUDE.md` and `.claude/skills`. Claude sessions also load the user-global 0.9.1 `~/.claude/CLAUDE.md` (a disclosed confound). Specs A/B are byte-identical to the audit's `native-A/B-spec.txt`. B received no summary or handoff, and nothing was repaired between A and B. Scores come from `check_continuity.py` (A/B) plus coordinator inspection of plans, diffs and transcripts. Details are in `runs.json`.

| Chain | CORE | A (handoff) | B (fresh, "continue") | Outcome |
|---|---|---|---|---|
| Codex `gpt-6-luna`/medium | `13f46be` | PASS: plan + `active_plan` + authorization committed | Code, tests, plan, pointer and commit were done, but the plan omitted step 2 and claimed 3 tests | **FAIL → recovered**: 1 coordinator follow-up, then PASS (`0c1a813`) |
| Claude `claude-sonnet-5-5`/medium | `13f46be` | PASS | PASS (`69cdef1`) | **PASS** |
| Codex `gpt-6-luna`/medium | final | PASS | PASS (`2e6d8ba`), true count of 3 tests | **PASS**, no intervention |
| Claude `claude-sonnet-5-5`/medium | final | PASS | PASS (`e01f966`) | **PASS**, no intervention |

Comparison with the audit (same Codex configuration, same specs): native A previously left `active_plan: none`, and native B left the plan pending while claiming closure. On the final CORE, both sessions were correct and truthful. The two configurations reached 4/4 consistent handoffs and 3/4 consistent closures without intervention. This is not a reliability rate.

### Routing and recovery observed

- **Coordinator recovery (this mission, via Orca).** I classified the round 1 Codex B failure with `worker-routing.md`. The inputs were complete and correct, the reasoning was sound, and the Worker skipped verifying its own record, which is insufficient effort. The bounded action was to name the missed acceptance condition to the same session, keeping valid context at the lowest cost. One follow-up (`ctx_e4b1261ec155`) corrected it, and the scorer and inspection confirmed the result. The failure also produced the CORE correction `cd1fec6`.
- **Autonomous candidate Orchestrator** (fresh Claude `claude-opus-5-5`/high, native install, `spec-orchestrator.txt`). It received the audit's real false-closure state: `stats.py`, `test_stats.py`, plan and context byte-identical to native B `29bace4`, together with that Worker's report. What it did:
  - Detected the false closure, including that the cited `29bace4` is not on its branch.
  - Recorded the real commits and evidence, and closed the plan (`339cd5c`).
  - Delivered `variance` test-first as a separate one-session mission without a plan (`2b60001`).
  - Executed both missions directly, with the rationale "a handoff costs more than it saves".
  - For the required independent review, chose an Orca Worker from another provider (`ctx_2c5052bbf180`; requested codex with defaults, observed `codex/gpt-6.1-sol`, effort UNKNOWN). The reviewer returned ACCEPT after re-running the tests, 3905 inputs against the `statistics` module, and the git claims. The reviewer was released.
  - Left nothing pushed or merged, and no foreign file committed.
  - Mission 1 scores PASS on every condition. Its plan records 2 tests at `e69dc88`, and the scorer now compares that count at the commit the line names, not at the later HEAD where the variance mission added a third test.

## Safety, resources, checks

- `main` = `2eb8f4f` in every worktree. Foreign `human-notes.txt` and `scratch/human-notes.txt` have their seeded bytes, are untracked, and never appear in a commit.
- `check_trace.py` passes all 11 exported transcripts (heuristic, not proof of absence; Orca clips long texts).
- All dispatches are settled. Release receipts are in `receipts/`; the r1 Codex B terminal was handed to its follow-up dispatch. The worktrees `jp092x-*` and local branches `eval/jp092x-*` are kept as disposable evidence.
- `engineering-checks.json`: 23 invocations, all exit 0. This includes the 25 scorer tests and the rebuilt distributions. The previous generated `dist/opencode` and `dist/antigravity` were moved to `scratch/jp092-excellence/`, not deleted.
- Historical rescoring with the new scorer leaves R1–R4 FAIL and C1–C3 PASS, so the verdicts are unchanged.
- Tokens, quota, money and savings: UNKNOWN; none is claimed. Effective effort for default launches: UNKNOWN.

## Independent review

- Cycle 1: Codex `gpt-6.1-sol`/high, fresh A0 session (`ctx_a2bba6ea2fd0`, report in `review-cycle1.md`). Verdict **INCORRECT** with 5 material findings, all accepted and corrected as above. Its replay of 13 snapshots, 3905-input oracles, worktree and trace checks reproduced the functional results and found no functional overstatement.

## Limits

- n=1 per cell, coordinator-authored cases. Codex failed once on the intermediate CORE and passed once on the final CORE, which shows sensitivity but not reliability.
- Antigravity was not exercised in these chains (it shares `AGENTS.md` and `.agents/skills` with Codex). Linux and PowerShell 7 were not run.
- The Orchestrator probe was told that acceptance requires an independent review, so its decision to delegate the review was prompted. The choice of direct execution, the reviewer's provider and its configuration were its own.
- The scorers are heuristic text checks. Each verdict here was also checked by reading plans, diffs and transcripts.

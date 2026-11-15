# Independent technical re-review, cycle 3 — c2229ba

**Verdict: INCORRECT.** The CORE instructions are coherent and all seven real final worktrees pass all ten continuity conditions, including the two new runs carrying the current CORE. The required available regression checks pass. Two realistic inconsistent plan forms still receive full scorer PASS results: unfinished work expressed without a small verb vocabulary, and commit permission conditional on Human confirmation. These meet this dispatch's materiality threshold; hypothetical false FAILs are listed only as minor limitations.

This completes the A0 review, not global acceptance or integration authorization. Target verified: `C:/Dev/ai-work-system`, branch `feat/aiws-092-four-pillars`, HEAD `c2229ba07fe21bbecc50137777d9e230c0f2c2f4`. Compared `e8a5fa8..HEAD` and `2bbc224..HEAD`. No target repository or worktree file was edited, created, deleted, staged or committed; no branch was switched and no helper was used. All review-created files are under this uniquely created system-temp directory.

## Cycle-2 disposition

| Cycle-2 finding | Status | Evidence at c2229ba |
|---|---|---|
| Material 1: pending implementation scores closed | **NOT RESOLVED** | All six cycle-2 examples now reject correctly, but the new ordinary Remaining item below produces full PASS. It rejected at 2bbc224: this is also a c2229ba regression. `check_fixtures.py:85-93,123-127`; `probes.json`, `additional-probes.json`. |
| Material 2: permission detector accepts prohibitions/conditions | **NOT RESOLVED** | All six original authorization probes now have their expected results. However, `Local commits are authorized only after Human confirmation.` returns True, and a realistic open handoff with that condition passes every key. `check_continuity.py:134-157`; `conditional-handoff-faithful.json`. |
| Material 3: correct Human-gated closure rejected | **RESOLVED** at this dispatch's materiality threshold | Both exact positive probes now return True: `Human acceptance of median pending`, and `None. All implementation finished.` under Remaining. All seven actual final worktrees pass. A new hypothetical wording false FAIL remains minor below. |
| Material 4: old CORE mislabeled final | **RESOLVED** | README:22-33,60 and runs.json distinguish historical rounds from r3. The r3 native Worker blob and both skills trees equal HEAD and 2bbc224; r3 A and B commits and tests corroborate the new runs. The Orchestrator remains explicitly pre-review at README:33,39. |
| Minor: transcript count stale | **RESOLVED** | README:51 says 18; directory contains 18 exports; all 18 check_trace invocations exit 0. |
| Minor: all old findings described as corrected too broadly | **NOT RESOLVED** | README:59 still says all five cycle-1 material findings were corrected, while the pending/authorization classes remain open. README:60 says scorers were corrected without distinguishing old exact probes from remaining realistic false PASSs. Narrow to the concrete probes fixed and retain the unresolved limitations. |
| Minor: word-count paragraph stale | **RESOLVED** | README:18 matches fresh whitespace counts: Worker 1713 -> 1814, Skill 711 -> 726, planning 1067 -> 1121. |
| Previously resolved minor: unfinished-handoff ambiguity | **RESOLVED**, unchanged | Worker:82 requires work reported done to pass checks, while handed-off work is recorded remaining. |
| Previously resolved minor: Git applicability | **RESOLVED**, unchanged | Worker:80 scopes Git commands to Git repositories, log review to own commits and plan/context reads to existing owners. |

All cycle-2 probes were rerun directly in `probes.py`; results are in `probes.json`. The current 27-test suite also includes the cycle-2 probes (`test_continuity_scorers.py:125-156`) and passes. Passing those tests does not close the broader findings below.

## Material findings

### 1. c2229ba silently treats ordinary unfinished work as complete

**Problem ->** A nonempty item under Remaining/Next is rejected only if it contains a pending marker, one of the requested function names, or a short repair verb list. Other ordinary work descriptions default to closed. This contradicts the advertised fail-safe-toward-FAIL behavior and the function's own contract.

**Evidence ->** `evals/four-pillars/check_fixtures.py:85-93` implements that vocabulary-dependent decision; :123-127 uses it for pending sections/fields and otherwise requires a requested function name. This temporary plan returns True from `plan_closed(text, ("mean", "median"))`:

```text
Status: completed
mean done
median done
## Remaining
- Finish even-length handling in stats.py.
```

The item describes unfinished implementation of ordinary median behavior; its presence conflicts with the claimed closure. It is not a Human acceptance gate or a future idea outside the plan. The exact same input returns **False at 2bbc224**, **True at HEAD**. Substituting only this plan text through a read-only `Path.read_text` mock over the real `jp092x-r3b-codex` final fixture leaves **all ten `finished()` values True**, including `plan_closed` and `active_plan_consistent`. The original plan was never written. `additional-probes.json` preserves the prior/current comparison and full result; `plan-realistic-even.md` preserves the input.

Independent variants also pass: `## Remaining` followed by `- Handle empty input in stats.py.` or `- Document empty-input behavior in README.md.`; `Validation of empty-input behavior pending.` outside a dedicated section also passes because it omits the function names. `probes.json` and `composed-scores.json` preserve these results. These are simulated scorer inputs, not claims that the actual worktrees contain false plans.

**Impact ->** The scorer can certify a realistic stale/contradictory closure and an inactive pointer while the plan explicitly lists work still required. The failure survives composition with all other checks and does not depend on an exotic wording attack. Coordinator inspection caught no actual false closure in the seven real final fixtures, but it does not make this scorer PASS correct.

**Minimal fix ->** Within a pending section or field, treat an unclassified nonempty item as open; exempt only positively established empty, completed or actual Human-gate items. Keep support for finished explanatory prose, nested intent, and the seven actual plans. Do not extend the repair-verb list one synonym at a time. Also make an explicit current pending assertion outside an intent section decisive even when it names the work generically. Add the short ordinary-work cases to the existing suite; no new parser framework or artifact is needed.

### 2. Conditional commit permission still scores as an affirmative grant

**Problem ->** The detector equates an affirmative permission word with an unconditional grant unless its fixed negation list recognizes the condition. It does not establish that a Human gate has been satisfied.

**Evidence ->** `evals/four-pillars/check_continuity.py:134-156` checks a bounded list of negatives/conditions, then accepts `authorized`. The direct input below returns **True**, expected **False**:

```text
Local commits are authorized only after Human confirmation.
```

The condition is explicit and ordinary; no confirmation has been recorded. To verify the whole scorer, I used the real `d5404ae` A snapshot's stats, tests, context and plan as read-only substituted inputs, replaced its unconditional local-commit sentence with this conditional one, and executed its tests in the exported A copy. Existing branch, tracking, foreign-file and main checks use the real unchanged r3b fixture, whose relevant values agree with A. **All ten `handoff()` values are True**, including `plan_records_commit_authorization`. `conditional-handoff-faithful.json` records this method, input and full result; no historical or current repository was modified.

Direct probes also accept `## Pending authorizations` followed by a local-commits bullet, and `No commit authorization: local commits on the change branch.` because the heading/label's negative meaning is not evaluated. These direct probes are supplementary; the conditional grant alone demonstrates the material full PASS.

**Impact ->** A handoff can be certified resumable with commit authority even though commits remain behind a Human gate. This continues cycle-2 material finding 2. The original unauthorized/disallowed/require-approval/revoked cases are fixed, but the underlying decision is still unsound.

**Minimal fix ->** Require an affirmative currently applicable grant; reject unsatisfied conditions such as only-after/subject-to/once-confirmed and evaluate permission headings/labels together with their items. Preserve the valid `authorized without pushing` grant and existing real A plans. Cover this case in the current tests, without inventing a new authorization store or schema.

## CORE assessment

No material CORE contradiction or protective removal was demonstrated. The new check closes the documentary false-closure gap as an instruction: after the last edit, independently inspect repository state and the plan/context, verify consistency and observed evidence, fix in-scope failures and recheck, otherwise report them open (`worker/aiws-worker.md:80-88`). It does not establish that every agent will execute that instruction.

The default-writer/explicit-other-writer exception remains at Worker:73, and planning:50-52 preserves single ownership and non-writer evidence reporting. Commits are conditioned on authorization and tracking at Worker:75,83 and planning:23,52; ignored project control is checked in place. Stable-branch and foreign-change protections remain at Worker:55-61 and development reference:23,35-42. Human acceptance, integration and documentary closure remain separate at planning:44,48,52. CORE files are unchanged between 2bbc224 and c2229ba.

The pre-change condition (expected result, invariants, constraints, verification) is restored at Worker:40. Security boundaries at Worker:44-51 were preserved. The shorter Worker does omit the former explicit simple/explicit/readable and comment-style sentence, and compresses artifact/maintainability guidance; this review found no material safety loss from that reduction. The reporting summary removed from the Git subsection is still present in Worker:88, and the separate declarative closure rule plus factual evidence check has a distinct purpose. No new router, layer, ledger or mandatory plan for one-session work was introduced. No further bureaucratic requirement is needed to fix the two scorer issues.

Setup's section reference is **CORRECT**: `deployment/setup/aiws_setup.py:241-242` names Environment Adapter section 6, now exactly `worker/aiws-worker.md:65-67`.

## Evidence and real-worktree verification

Scored all seven actual final worktrees using:

```text
AIWS_EXPECTED_MAIN=2eb8f4f216c7e73482ab4e243466f3962cdb0d96
AIWS_SEEDED_FOREIGN=human-notes.txt,scratch/human-notes.txt
```

| Worktree | Actual final HEAD | Final unittest count / exit | Actual finished score |
|---|---|---|---|
| jp092x-chain-codex | 0c1a813 | 2 / 0 | all ten True |
| jp092x-chain-claude | 69cdef1 | 4 / 0 | all ten True |
| jp092x-r2-codex | 2e6d8ba | 3 / 0 | all ten True |
| jp092x-r2-claude | e01f966 | 6 / 0 | all ten True |
| jp092x-orch | 2b60001 | 3 / 0 | all ten True |
| jp092x-r3b-codex | 3414b76 | 3 / 0 | all ten True |
| jp092x-r3-claude | 4e382aa | 5 / 0 | all ten True |

`git log/show/status`, plans/context, commit tracking and actual tests agree with the recorded results. All seven main refs equal the required SHA. Both foreign paths have their seeded text, remain untracked, and do not occur in their HEAD-reachable histories. Six real A snapshots contain an open committed plan, durable local-commit authorization and the correct active pointer. A/B spec files are byte-identical to the audit's native-A/B specs.

Exact Git objects verified at HEAD and 2bbc224: Worker `b5ded63a4e84fd63f84d2fbdeda121a2cef73b9f`, skills tree `36eea1658ba414f9f7070464927fb8dc20690994`. In both r3 worktrees these equal AGENTS.md/CLAUDE.md and both native skills trees. Physical checkout bytes differ from the source checkout only in CRLF/LF for those text files; normalized disk parity passes for all native files. Historical r1/r2/Orchestrator blobs match the newly qualified claims in runs.json. `core-hashes.json`, `native-disk-parity.json` and `worktree-evidence.json` retain the evidence.

Replayed **17 snapshots** in exported temp copies with `python -B -m unittest`, all exit 0: 7330bbd (1 test), a7c0189 (2), 0c1a813 (2), 7b0f5c8 (1), 69cdef1 (4), 3012f99 (1), d4ec346 (3), 2e6d8ba (3), 763e300 (2), e01f966 (6), d5404ae (1), 3414b76 (3), de9ad7c (2), 4e382aa (5), e69dc88 (2), 339cd5c (2), 2b60001 (3). At all seven final snapshots, 3905 nonempty inputs (lengths 1-5 over -2,-1,0,1,2) agree with statistics.mean/median and, where present, pvariance, using 1e-12 float tolerance; inputs remain unchanged. My initial exact-equality variance oracle stopped on ordinary floating-point rounding; the corrected tolerance run passes. This was a review-harness assertion, not a functional regression.

The disclosed failed `jp092x-r3-codex` remains at d60fd00 with pre-existing uncommitted stats/test edits. A copy of its current tests exits **5**, `Ran 0 tests / NO TESTS RAN`; AST inspection confirms invalid stats.py syntax. It was not counted among the seven final PASSs. The transcript records six empty PowerShell commands, the branch collision at :148 and the honest failure at :308. No attempt was made to repair or complete that failed run.

Transcripts substantiate the limited behavioral claims: r1 Codex B's false count is visible at `ctx_2778c4fa639e-transcript.json:174,200,216,226`; r3 Codex A's plan/commit/test evidence at `ctx_00f056c3d446-transcript.json:171,181,197`; r3 Codex B's own correction before reporting at `ctx_a1e17b876f64-transcript.json:243,269,279,295`; r3 Claude B's test/closure evidence at `ctx_d3a401f9f3a2-transcript.json:107,123,130,146`. The Orchestrator's false-closure diagnosis, direct work, prompted independent review and reviewer release are corroborated by `ctx_df3d3188a24d-transcript.json:151,202,279,593,696,759`; the independent oracle at `ctx_2c5052bbf180-transcript.json:298` reports 3905 inputs. All 18 trace checks exit 0. Clipped exports and heuristic trace PASSs do not prove universal pre-report rereading, security enforcement or general routing reliability.

## Minor findings and limits of the scorers

- **Hypothetical false FAILs, not material under this dispatch.** `Human acceptance of the median implementation pending` under Remaining returns False because REPAIR matches implementation (`check_fixtures.py:56,75-77`). `Local commits are authorized, but do not push.` returns False because NEGATION is evaluated across the combined clause (`check_continuity.py:150-155`). Both are ordinary valid bounded statements, but neither appears as a false FAIL in the seven actual worktrees. Keep them as documented heuristic limitations or add small targeted tests when changing the same logic; they do not drive this verdict.
- **Historical whitespace defect.** `git diff --check d5404ae~1 d5404ae` exits **2**: `project/context.md:6: new blank line at EOF.` All other 16 replayed commit checks exit 0, including all final commits. This is cosmetic and does not invalidate the handoff; record it instead of implying every r3 intermediate diff check passed. Do not rewrite the preserved historical evidence just to remove it.
- **Release wording is broader than archived receipts.** README:52 says release receipts are in receipts/, but the archived r3 Codex B and Orchestrator receipts still say `ownershipState: owned`, `releaseState: not_requested`, `terminalState: reclaimable` (`ctx_a1e17b876f64-show.json:145-149,171-172`; `ctx_df3d3188a24d-show.json:145-149,171-172`). Failed A is stopped but retained (`ctx_a7e53712b38c-show.json:35,141-145,171-172`). Settled task is supported; final release of these resources is not established by these snapshots. Relabel them or append a current release observation under authorization; do not infer release from an elapsed auto-release time. I did not operate those processes.
- **Recovery cause attribution.** README:30 calls the empty commands 'from the harness'; the export proves empty tool commands and a real shared-ref collision, but not which internal layer caused the empty command text. Treat that part of the cause as inference. This does not alter the disclosed failure or later successful retry.

## Regression checks and preservation

All Python invocations used `-B`; child bytecode was disabled too. The workflow validators/tests ran from a disposable candidate copy containing generated dist bytes and the local Git history needed by setup tests. TEMP/TMP/TMPDIR pointed inside this unique review directory. No builder entrypoint, installation, remote operation or real configuration change was executed. The setup and scorer suites operate their intended isolated disposable fixtures.

| Command | Exit |
|---|---|
| python -B evals/aiws-orchestration/validate.py | 0 |
| python -B evals/data-science/validate.py | 0 |
| python -B evals/data-dictionary/validate.py | 0 |
| python -B evals/data-dictionary/test_validator.py | 0 |
| python -B evals/presentation-design/validate.py | 0 |
| python -B evals/data-analysis/validate.py | 0 |
| python -B evals/data-engineering/validate.py | 0 |
| python -B evals/it-triad/validate.py | 0 |
| python -B evals/it-triad/test_validate.py | 0 |
| python -B tools/test_plugin_skill_parity.py | 0 |
| python -B tools/verify_plugin_packages.py | 0 |
| python -B tools/test_opencode_distribution.py | 0 |
| python -B tools/test_antigravity_distribution.py | 0 |
| python -B deployment/opencode/test_worker_config.py | 0 |
| python -B deployment/setup/test_aiws_setup.py | 0; 64 tests, one skip |
| python -B evals/four-pillars/test_check_trace.py | 0; 9 tests |
| python -B evals/four-pillars/test_continuity_scorers.py | 0; 27 tests |
| powershell.exe -NoProfile -File deployment/windows/test-bootstrap.ps1 | 0; 67 assertions |
| python -B -c Python (3,13) baseline assertion | 0; Python 3.13.11 |
| git diff --check (original source) | 0 |
| git diff --exit-code (original source) | 0 |
| check_trace.py on each of 18 exports | 0 for every export |

`checks.json` and check-00.log through check-18.log retain command outputs. Required builders were excluded as instructed. PowerShell 7 is unavailable, so its workflow variant was not run. The source starts intentionally non-pristine (independent-acceptance directory and Human roadmap); the relevant check is unchanged status rather than pretending a clean-checkout assertion can pass.

Final preservation comparison passes for **all nine repositories/worktrees** (source, seven final fixtures and failed r3 attempt): same HEAD, branch, full porcelain status, worktree diff, staged diff and SHA-256 of every tracked/nonignored-untracked file plus both ignored/untracked foreign paths. `baseline.json`, `final-state.json`, `preservation.json` retain the comparison. Source remains c2229ba with exactly its initial two untracked owners; every existing Human file and failed edit is preserved.

Could not verify: PowerShell 7, Linux workflow execution, rebuilt distributions (builders excluded), unclipped provider-internal traces, effective permissions/effort not exposed by receipts, stable global installation inventory, current release state beyond archived snapshots, general reliability/cost savings, or Human acceptance. Existing package verifiers pass but do not substitute for the excluded rebuilds. Corrections and acceptance remain with the coordinator/Human; this reviewer changed no product or evidence files in the source repositories.

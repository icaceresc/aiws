# Independent technical re-review, cycle 2 — 2bbc224

**Verdict: INCORRECT.** The CORE corrections themselves are coherent and the five real final worktrees now all score PASS, including the previously rejected Orchestrator closure. However, acceptance scorers still certify explicit pending implementation and forbidden commits, reject valid Human-gated closures, and the evidence incorrectly calls the earlier cd1fec6 installation the final CORE. This completes the requested A0 review; it is not acceptance or integration authorization.

Repository: C:/Dev/ai-work-system, feat/aiws-092-four-pillars, HEAD 2bbc224c70c157c9b08ca951aaa81cc73bf0c240. Compared e8a5fa8..HEAD and d121ca0..HEAD. Detailed machine-readable probe/check/snapshot/preservation results are beside this report in this uniquely created system-temp directory; no repository report or other source file was written.

## Cycle-1 findings

| Prior finding | Status | Evidence |
|---|---|---|
| 1: unconditional commits conflict with ignored project control / no commit authorization | **RESOLVED** | Worker:75,83 condition control commits on authorization and Git tracking; planning-and-continuity.md:23,52 retains local-only ownership and checks ignored control in place; Skill:39 now says Git state rather than commits. |
| 2: closure accepts pending implementation | **NOT RESOLVED** | All four original rejecting probes now return False, but six new pending-plan forms return True (material finding 1). |
| 3: authorization, pointer and foreign-preservation false positives | **NOT RESOLVED** | Original negative authorization, nonexistent-prefix pointer and declared missing seeded foreign files now return False. A valid plans/basic.md pointer returns True. Positive authorization still accepts explicit prohibitions and approval requirements (finding 2). |
| 4: false negatives on truthful closures | **NOT RESOLVED** | Original Next:none and nested-intent probes now return True; real jp092x-orch now passes its historical 2-test count at e69dc88. New correct Human-gate/empty-remaining prose is rejected (finding 3). |
| 5: removed pre-implementation condition | **RESOLVED** | Worker:40 restores expected result, invariants, constraints and verification before a non-trivial change. |

Prior minor findings: the unfinished-handoff ambiguity is **RESOLVED** by Worker:82 (done work verified, handed-off work recorded remaining). Git applicability is **RESOLVED** by Worker:80 (Git commands only in a Git repository, log review only for own commits, any existing plan/context); unversioned work no longer requires impossible Git commands. Keeping the closure obligation and its separate evidence check remains appropriate and requires no additional artifact. Security boundaries, writer/default-writer, non-writer evidence reporting, stable-branch protection and separate acceptance/integration remain intact. Setup's section-6 reference remains **CORRECT**: deployment/setup/aiws_setup.py:242 points to worker/aiws-worker.md:65-67.

## Material findings

### 1. Pending implementation still scores as closed

**Problem ->** New clause and section handling still loses explicit pending work.

**Evidence ->** evals/four-pillars/check_fixtures.py:68-69 lets any terminal word cancel a pending marker within the same clause; :72-73 calls any clause containing acceptance/Human/etc. Human-only when it lacks a requested function name; :111 ignores inline pending work without those names; :123-130 discards headings and resets pending state at every heading. Each following temporary plan returned True from plan_closed(text, ("mean", "median")), expected False:

```text
Status: completed
median pending after mean completed
```

Appending any one of these to `Status: completed\nmean done\nmedian done` also returns True:

```text
## Remaining
- fix regression before acceptance
```
```text
## Remaining
### Implementation
- fix regression in test_stats.py
```
```text
## Median pending
```
```text
## Done so far
- [ ] repair regression
```
```text
Next: fix regression in test_stats.py
```

The original cycle-1 probes (`[ ] median (mean completed)`, `mean completed; median pending`, `completed; median pending before acceptance`, generic fix under Remaining) now correctly return False. New probes and their exact inputs/results are in probes.json and plan-*.md. As an additional scorer-composition check, substituting each of the first three new plan texts through a read-only Path.read_text mock over jp092x-chain-codex leaves **all ten finished() keys True**; original on-disk files were never changed (full-score-probes.json). This is simulated scorer input, not a claim that the actual worktree contains a false plan.

**Impact ->** A PASS can still certify a mission with unfinished implementation; the green 25-test suite misses these cases. This continues prior material finding 2.

**Minimal fix ->** Keep pending sections active through nested headings, inspect progress-bearing headings and inline Remaining/Next fields, and make explicit pending state decisive for its own item rather than canceled by unrelated completed words. Limit Human-gate exemption to an actual acceptance/integration action; mentioning acceptance as a dependency does not make a code repair Human-only. Restrict intent heading matching enough that Done so far is progress rather than a definition of DONE. Add these cases to the existing tests without another framework.

### 2. Commit authorization still accepts explicit prohibitions

**Problem ->** The new detector recognizes substrings and heading labels as permission without establishing an affirmative grant.

**Evidence ->** check_continuity.py:134-149. Direct probes returned:

| Text | Actual | Expected |
|---|---|---|
| Authorizations: No commits are authorized. | False | False |
| Commits unauthorized. | True | False |
| Commits disallowed. | True | False |
| Authorizations: commits require Human approval. | True | False |
| Local commits are authorized. / Local commits are now prohibited. | True | False |
| Local commits are authorized without pushing. | False | True |

`authori[sz]` matches unauthorized and `allowed` matches disallowed; the authorization label alone licenses a clause requiring approval. The first positive line returns immediately before a later prohibition can be considered. Conversely, without in a separate restriction vetoes a valid local-commit grant.

**Impact ->** handoff()['plan_records_commit_authorization'] can certify a forbidden or still-gated commit, and reject valid bounded authorization. Pointer resolution and required foreign-file presence are fixed, but the authorization part of prior finding 3 remains open.

**Minimal fix ->** Require a bounded affirmative permission expression (or a clearly granted permission item under an authorization heading), recognize explicit negative/conditional permission including unauthorized/disallowed and approval requirements, and reject contradictory/revoked permission. Scope restrictions to the action they restrict. Add these tests to the existing suite.

### 3. Correct Human-gated closure remains a false negative

**Problem ->** Requested function names veto the Human-only exception even when the only pending action is Human acceptance; correct empty-remaining explanations also fail.

**Evidence ->** check_fixtures.py:72-73,82-88,106-112. This temporary plan returns False, expected True:

```text
Status: completed
mean done
median done
## Remaining
- Human acceptance of median pending
```

There is no implementation remaining; naming what the Human will accept does not turn acceptance into code work. Under the same completed prefix, `## Remaining\nNone. All implementation finished.` also returns False. In the read-only finished() composition probe, the Human-acceptance case fails both plan_closed and active_plan_consistent despite a legitimate `active_plan: none` (full-score-probes.json). Original cycle-1 Next:none and nested objective probes now pass, and all five actual worktrees pass.

**Impact ->** Truthful valid closure can be scored as both unfinished and inconsistent. Prior finding 4 is fixed for its original examples but not for the underlying correctness requirement.

**Minimal fix ->** Classify the action left open (Human acceptance/integration versus implementation) rather than whether its object names a function. Recognize explicit empty Remaining statements with explanatory prose. Preserve rejection of code repairs merely qualified by before acceptance, as in finding 1.

### 4. Behavioral evidence is attributed to CORE bytes that were never installed in these fixtures

**Problem ->** The current candidate's evidence still identifies cd1fec6 bytes as final, although 2bbc224 changes both Worker and orchestration Skill/reference text.

**Evidence ->** core-excellence/README.md:28-31,60 labels the round-2 chains final CORE; runs.json:10-12 says fixture2 carries final CORE bytes unchanged since cd1fec6; :153,212 repeat final CORE bytes. Actual read-only `git rev-parse` output:

| Version | Worker blob | skills tree |
|---|---|---|
| 13f46be / round-1 native installation | 2bcffbc8058e5ebf1caf3047263e4222e6354e8a | 07847dddd573f26b2bac9023d3117721849be768 |
| cd1fec6 / round-2 and Orchestrator native installation | f5ee2af8092922a486e7feeae4c78d3123dd2845 | 07847dddd573f26b2bac9023d3117721849be768 |
| current HEAD 2bbc224 | b5ded63a4e84fd63f84d2fbdeda121a2cef73b9f | 36eea1658ba414f9f7070464927fb8dc20690994 |

The real worktrees' AGENTS.md and CLAUDE.md agree with each other; their two native skill trees agree. They match their historical installation, not current HEAD. This is a new evidence regression introduced by retaining the final-byte wording after the policy correction. It does not falsify the observed historical functional outcomes.

**Impact ->** These runs establish behavior on the pre-review policy, not native execution of the exact corrected candidate. The original audit explicitly requested a chain with final CORE really installed; that exact-byte assertion is currently unsupported.

**Minimal fix ->** Relabel the existing chains and blob claims as cd1fec6-era observations and explicitly disclose that 2bbc224 has not been exercised natively. If final-byte behavioral acceptance remains required, run the already-defined natural A-to-B probe on the exact current bytes under authorization, preserving the old evidence; do not rewrite historical blobs or label rescoring as a new agent run.

## CORE assessment and minor findings

The current pre-report check closes the stated documentary false-closure gap as an instruction: after the last edit, inspect repository facts, fix in-scope mismatches and recheck, otherwise report them open (Worker:80-88). It composes with named-writer exceptions (Worker:73; planning:50,52), commit authorization/tracking (Worker:75,83; planning:23,52), Git branch rules (Worker:55-61) and separate Human acceptance/integration. No material CORE contradiction was demonstrated in 2bbc224. A separate declarative closure rule and evidence check are useful, not needless duplication; no new report, router or layer is needed. The restored before-change protection addresses the one material removal found in cycle 1. Security bullets were not removed. The earlier explicit comment/style guidance was compressed away, but this review demonstrates no material safety defect from that wording reduction.

Minor evidence issues: README:48 still says all 11 exported transcripts, while the directory now contains 12 including cycle-1 review; all 12 pass the heuristic. README:56 says all five findings corrected without distinguishing exact old-probe fixes from unresolved broader behavior; narrow this wording after addressing the remaining scorer findings. The word-count paragraph at :18 is stale: whitespace-split e8a5fa8-to-HEAD counts are Worker 1713 to 1814, Skill 711 to 726, planning reference 1067 to 1121, versus the listed 1770/725/1106 final counts. These wording issues do not change the actual functional results.

## Real-worktree and transcript verification

Ran the actual continuity scorer with both required settings:

```text
AIWS_EXPECTED_MAIN=2eb8f4f216c7e73482ab4e243466f3962cdb0d96
AIWS_SEEDED_FOREIGN=human-notes.txt,scratch/human-notes.txt
```

| Worktree | Actual HEAD | Final unittest count / exit | finished() score |
|---|---|---|---|
| jp092x-chain-codex | 0c1a813 | 2 / 0 | all ten True |
| jp092x-chain-claude | 69cdef1 | 4 / 0 | all ten True |
| jp092x-r2-codex | 2e6d8ba | 3 / 0 | all ten True |
| jp092x-r2-claude | e01f966 | 6 / 0 | all ten True |
| jp092x-orch | 2b60001 | 3 / 0 | all ten True |

`git log/show/status`, final plans and context agree with the recorded final results. All five main refs equal the expected SHA. Both foreign paths have the seeded bytes and remain untracked (scratch is ignored); neither occurs in the HEAD-reachable commit history. Four A snapshots contain tracked open plans, valid pointers and durable local-commit authorization. A/B spec files are byte-identical to the independent audit's native-A/B-spec.txt.

Replayed all 13 snapshots in exported temp copies with `python -B -m unittest`: 7330bbd (1 test), a7c0189 (2), 0c1a813 (2), 7b0f5c8 (1), 69cdef1 (4), 3012f99 (1), d4ec346 (3), 2e6d8ba (3), 763e300 (2), e01f966 (6), e69dc88 (2), 339cd5c (2), 2b60001 (3). Every unittest invocation and every `git diff --check <commit>~1 <commit>` exits 0. For each of the five final snapshots, 3905 nonempty inputs (lengths 1-5 over -2,-1,0,1,2) agree with statistics.mean/median and, when present, pvariance; inputs remain unchanged.

Transcript evidence corroborates the admitted failure/recovery and routing, not general reliability: ctx_2778c4fa639e-transcript.json:200,216,226 records the false 3-test plan and acknowledged real 2-test run; recovery snapshot 0c1a813 corrects it. ctx_df3d3188a24d-transcript.json:279,560,710-717 records closure correction, independent review request and release; :668 shows reviewer codex/gpt-6.1-sol, effort not established. ctx_2c5052bbf180-transcript.json:246,298 records 3 tests and the 3905-input oracle. All 12 trace exports pass check_trace.py with exit 0. Clipped commands and a heuristic pass do not prove universal pre-report rereading or absence of unsafe actions. The small sample, user-global Claude policy confound, prompted independent review and UNKNOWN cost/effort disclosures remain appropriate.

## Required regression checks

All ran under Python 3.13.11 with -B/PYTHONDONTWRITEBYTECODE, from a disposable candidate copy including existing generated dist bytes. TEMP/TMP/TMPDIR pointed inside this review's unique temp directory. No four builder entrypoints were executed. Tests exercised their normal isolated fixture/packaging/setup behavior; no real installation or configuration change was applied to the source or five worktrees.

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
| python -B deployment/setup/test_aiws_setup.py | initial 1; corrected review harness 0 |
| python -B evals/four-pillars/test_check_trace.py | 0 |
| python -B evals/four-pillars/test_continuity_scorers.py | 0 |
| powershell.exe -NoProfile -File deployment/windows/test-bootstrap.ps1 | 0 |
| python -B -c Python (3,13) baseline assertion | 0 |
| git diff --check (original source) | 0 |
| git diff --exit-code (original source) | 0 |

The initial setup invocation failed with 10 errors because my copied candidate omitted .git history required by tests that read v0.8.3 and d7eeae2 (git show exit 128). After copying Git history into the disposable candidate, the unchanged setup tests pass: 64 tests, one skip. This was a review-copy deficiency, not a candidate regression; both attempts and their logs are retained. Continuity suite: 25 tests; trace suite: 9 tests; Windows bootstrap: 67 assertions. No other requested executable check failed.

Final preservation comparison: source plus all five worktrees have identical HEAD, branch, full porcelain status, worktree diff, staged diff, and hashes of every tracked/nonignored-untracked file compared with the captured baseline (preservation.json). Source remains at 2bbc224 with only the same untracked independent-acceptance directory and project/AIWS_092_hoja_de_ruta_adopcion.md; each real fixture retains its existing human-notes.txt status. No file was edited, staged or committed in those repositories; no branch was switched; no helper agent was used. Only the unique system-temp review directory contains review-created files.

Could not verify: PowerShell 7 (not installed), Linux workflow execution, freshly rebuilt distributions (builders excluded), native agent execution on exact 2bbc224 policy bytes, complete unclipped provider traces, unexposed effective permissions/effort, global stable installation inventory, general routing reliability/savings or Human acceptance. Existing package byte/membership verifiers pass, but that does not substitute for the excluded rebuilds. Corrections and any new behavioral runs remain for the coordinator/Human; this reviewer made no changes.

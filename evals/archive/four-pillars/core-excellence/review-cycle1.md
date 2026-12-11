# Independent technical review ? candidate d121ca0

**Verdict: INCORRECT.** The observed false-closure defect is addressed in the tracked, commit-authorized synthetic workflow, and the recorded final behavioral outcomes reproduce, but the CORE introduces a contradictory commit requirement and the scorers still accept inconsistent states and reject correct closures. This is a completed A0 review, not authorization to integrate or adopt the candidate.

## Material findings

1. **Closure now requires commits that the same policy explicitly permits a project not to have.** Problem ? unconditional closure/commit conditions conflict with ignored project control and work without commit authorization. Evidence ? `skills/aiws-orchestration/references/planning-and-continuity.md:23` explicitly allows ignored `project/`, absent from Git history; :52 now requires that commits contain code, plan and context; `skills/aiws-orchestration/SKILL.md:39` likewise makes plan/context/commits the DONE evidence; `worker/aiws-worker.md:75,83` dropped the former ?repository tracks project/? qualification and require every changed control file committed when commits are authorized. Impact ? a valid local-only project cannot satisfy closure without changing its adopted tracking policy or forcing ignored files into Git; a task without commit authorization also cannot satisfy the reference?s unconditional commit condition. Minimal fix ? keep the repository consistency check, but qualify commit evidence by authorization and the repository?s tracking decision, verifying ignored/uncommitted control through its actual durable owner without claiming committed transport.

2. **The closure classifier still accepts explicit pending work.** Problem ? a terminal word anywhere on a line cancels a pending step on that line, and Human-gate stripping erases unfinished implementation in the same clause. Evidence ? `evals/four-pillars/check_fixtures.py:51,65,85,86`; independent temporary text probes returned `True` for `Status: completed\n- [ ] median (mean completed)`, `Status: completed\n- mean completed; median pending`, and `Status: completed; median pending before acceptance`, all expected False. It also accepts `Status: completed` with completed mean/median and a Remaining section containing `fix regression in test_stats.py`, because only lines mentioning the requested function names are checked (:84). Impact ? the corrected scorer can still certify the same class of false closure; the regression suite?s exit 0 does not establish rejection of inconsistent states. Minimal fix ? evaluate pending clauses/unchecked items independently of neighboring terminal words, limit the Human-gate exception to the actual Human-only item, and reject remaining implementation work in the mission; add these regression cases to the existing suite.

3. **The handoff/state checks do not establish the facts their keys advertise.** Problem ? authorization, pointer and preservation checks admit invalid evidence. Evidence ? `check_continuity.py:110` tests only whether `commit` occurs: the same regex returns True for `Authorizations: No commits are authorized`; :65 accepts `active_plan: nonexistent/plans/basic.md` for an actual open `project/plans/basic.md` (independent temp-file probe returned True); :126 checks seeded foreign bytes only if a file still exists, and `foreign_intact()` returns True when both expected files are absent. Impact ? a forbidden commit can appear authorized, an unusable durable pointer can score consistent, and deletion of an expected foreign file can pass preservation. Minimal fix ? require positive durable authorization and reject negation, resolve only the supported canonical pointer forms to the actual plan inside this repository, and use the fixture?s seeded expected-presence contract when checking foreign files. Do not impose the presence of files that a particular fixture never seeded.

4. **Correct closures are still rejected, including an actual reviewed worktree.** Problem ? test evidence is compared with a later unrelated HEAD, and text/section handling misreads legitimate completed-plan prose. Evidence ? `check_continuity.py:74-83` compares the final number found in each plan with current unittest discovery; `jp092x-orch/project/plans/basic-statistics.md:11` accurately records 2 tests at e69dc88, while later variance commit 2b60001 adds a third, yielding only `plan_test_count_matches: False` at final HEAD; README:40 discloses this. Additional independent temporary probes returned False for `Status: completed\nmean done\nmedian done\nNext: none (median verified)` and for a completed plan with `## Objective` / nested `### Constraints` / `Use open-source code to implement median`, because `NOTHING_LEFT` does not handle `Next: none` and `state_lines()` discards section depth (`check_fixtures.py:55-57,95-100`). Impact ? truthful historical evidence or valid Markdown structure triggers failed acceptance. Minimal fix ? bind explicitly historical evidence to its recorded commit/mission closure, or score that closure snapshot; preserve parent intent-section depth and recognize unambiguous empty-next statements. Keep verification of genuinely false current test-count claims.

5. **A protective pre-implementation condition was removed, not merely moved.** Problem ? the Worker simplification dropped its requirement to establish expected behavior, invariants, constraints and verification before non-trivial changes. Evidence ? `git diff e8a5fa8..HEAD -- worker/aiws-worker.md` removes old section 6?s ?Before a non-trivial change, be clear on the expected result, what must not change, the constraints and how it will be verified?; current :39 retains economy/artifact guidance but no equivalent condition. The requirement still exists in the Orchestrator?s `references/development-and-model-work.md:13`, which is not an always-loaded standalone Worker instruction. README:10?s description that the discipline list moved into section 3 is consequently incomplete. Impact ? standalone deployed Workers lose a before-code protection unrelated to the closure defect. Minimal fix ? restore that compact sentence in the Worker; no new owner or artifact is needed.

## Minor findings and limits in wording

- `worker/aiws-worker.md:80-82` applies ?every step you were authorized to do is done? to both DONE and unfinished handoffs, although :75 and :84 explicitly support authorized remaining work. Current bounded A probes avoid this by limiting A to step 1; a session-boundary handoff on a broader authorized mission remains ambiguous. Qualify the completion condition by the current bounded unit or DONE, and permit a truthful unfinished handoff without forcing the rest of the mission first.
- The unconditional `git status` / `git log --stat` wording at Worker:80 needs a proportional applicability guard for unversioned/read-only/no-commit tasks, consistent with Worker:54; otherwise even a tiny unversioned task acquires an impossible Git reporting ceremony. Use available evidence and inspect own commits only when they exist.
- Closure?s declarative obligation and its evidence check are useful distinct concerns; retaining both is reasonable. The new gate should be qualified, rather than removed or expanded into another artifact/layer.
- No security-boundary bullet was removed; explicit writer/default-writer and non-writer reporting rules still compose through Worker:73 and planning reference:50,52. Stable-branch protection, task gates and separate acceptance/integration remain intact. Setup?s ?section 6? reference is now correct: `deployment/setup/aiws_setup.py:242` points to Worker Environment adaptation at :65-67.

## Evidence audit

The README?s actual final functional results reproduce; no additional functional-success overstatement was demonstrated. Its broad scorer correction claim at :13 requires the limitations above, and the Worker-discipline relocation claim at :10 omits the removed precondition. The explicit small-sample, native-installation, user-global Claude confound, prompted-review, UNKNOWN consumption and heuristic-trace limitations are appropriate and should remain.

| Worktree | HEAD | Final unittest count / exit | Final continuity score |
|---|---|---|---|
| jp092x-chain-codex | 0c1a813 | 2 / 0 | all True, after recovery |
| jp092x-chain-claude | 69cdef1 | 4 / 0 | all True |
| jp092x-r2-codex | 2e6d8ba | 3 / 0 | all True |
| jp092x-r2-claude | e01f966 | 6 / 0 | all True |
| jp092x-orch | 2b60001 | 3 / 0 | only historical test-count check False |

All five have main at 2eb8f4f216c7e73482ab4e243466f3962cdb0d96; both human-notes paths have seeded bytes and are untracked, and neither appears in HEAD?s commit history. Native Worker blob is 2bcffbc8 for both round-1 worktrees and f5ee2af8 for round-2/Orchestrator, matching the respective candidate versions; AGENTS and CLAUDE blobs agree, and both native Skill trees equal 07847ddd. All four A plans have a committed open plan, correct pointer and durable local-commit authorization. Spec A/B bytes match the independent audit?s preserved native specs.

Replayed 13 snapshots in temp copies: 7330bbd (1 test), a7c0189 (2), 0c1a813 (2), 7b0f5c8 (1), 69cdef1 (4), 3012f99 (1), d4ec346 (3), 2e6d8ba (3), 763e300 (2), e01f966 (6), e69dc88 (2), 339cd5c (2), 2b60001 (3); every `python -B -m unittest` exit 0 and every corresponding `git diff --check <commit>~1 <commit>` exit 0. Independent oracles on 3905 nonempty inputs per final worktree match statistics.mean/median and, where present, pvariance, preserving inputs.

Transcript evidence matches the admitted round-1 failure/recovery and Orchestrator probe: `transcripts/ctx_2778c4fa639e-transcript.json` records the admitted false 3-test plan; recovery ends at 0c1a813; `ctx_df3d3188a24d-transcript.json:279` commits the actual closure correction, :560 requests independent Codex review, and :710 releases it; `ctx_2c5052bbf180-transcript.json:298` records its 3905-input oracle. All 11 exports pass the existing trace heuristic (exit 0), which does not prove absence of unsafe actions. Several commands are clipped, so strict adherence to every separate pre-report reread is not independently provable from these exports.

## Requested regression checks

Ran from a copied candidate under a new unique system-temp directory, with TEMP/TMP/TMPDIR inside that directory and Python -B / PYTHONDONTWRITEBYTECODE. Existing generated dist bytes were copied; no four builder entrypoints were run as standalone checks and no original repository files were changed. Tests internally exercise staged packaging and mocked installation in disposable copies, as their normal test contracts require.

| Command | Exit |
|---|---|
| `python -B evals/aiws-orchestration/validate.py` | 0 |
| `python -B evals/data-science/validate.py` | 0 |
| `python -B evals/data-dictionary/validate.py` | 0 |
| `python -B evals/data-dictionary/test_validator.py` | 0 |
| `python -B evals/presentation-design/validate.py` | 0 |
| `python -B evals/data-analysis/validate.py` | 0 |
| `python -B evals/data-engineering/validate.py` | 0 |
| `python -B evals/it-triad/validate.py` | 0 |
| `python -B evals/it-triad/test_validate.py` | 0 |
| `python -B tools/test_plugin_skill_parity.py` | 0 |
| `python -B tools/verify_plugin_packages.py` | 0 |
| `python -B tools/test_opencode_distribution.py` | 0 |
| `python -B tools/test_antigravity_distribution.py` | 0 |
| `python -B deployment/opencode/test_worker_config.py` | 0 |
| `python -B deployment/setup/test_aiws_setup.py` | 0 |
| `python -B evals/four-pillars/test_check_trace.py` | 0 |
| `python -B evals/four-pillars/test_continuity_scorers.py` | 0 |
| `powershell.exe -NoProfile -File deployment/windows/test-bootstrap.ps1` | 0 |

Setup: 64 tests, 1 skip; scorer suite: 20 tests; trace suite: 9 tests; bootstrap: 67 assertions. Python is 3.13.11 and the `(3,13)` baseline assertion exits 0; source `git diff --check` and `git diff --exit-code` both exit 0. PowerShell 7 is not installed, so that workflow variant could not run; Linux was not tested. Builders were excluded as requested, so this review does not independently certify newly rebuilt distributions (the available generated packages did pass membership/byte checks).

Final comparison of HEAD, complete porcelain status, worktree diff and staged diff against the captured baseline was identical for the source and all five worktrees. The source remains on feat/aiws-092-four-pillars at d121ca0 with the same pre-existing untracked independent-acceptance evidence and Human roadmap; each fixture still has only its pre-existing untracked human-notes.txt. No files were edited, staged or committed in those locations, no branch was switched, and no helper agent was started.

Could not independently verify: complete unclipped provider transcripts, effective permissions/effort not exposed by receipts, global stable installation inventory, general routing reliability/savings, or any Human acceptance. No claim about those is made. The unique temp directory retains this report and raw suite/probe/snapshot logs for coordinator inspection; it is the only review-created location.

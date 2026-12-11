# Independent final technical review at 1225e62

Verdict: **INCORRECT**. The review task is complete. One material false-PASS class remains: authoritative metadata outside a code block can borrow all of its checklist items from an indented code example. The exact longer/unclosed-fence, rename-source, regular-__pycache__-file and invalid-future-import-mutant reproductions from review-2 are fixed.

Target verified: C:\Dev\ai-work-system, branch feat/aiws-092-four-pillars, HEAD 1225e621271d7c7545b6725f009a29eb7ec646e1.
Prior report: evals/archive/four-pillars/core-excellence/structured-closure/review-2.md.
Review autonomy: A0 on maintained repositories; no helpers.
Coordinator explicitly authorized temporary Git-fixture mutations wholly under this unique temp directory and read-only access to the five named real worktrees. Orca guides were loaded through orca skills get; no profile skill files were directly opened.

## Material finding: problem -> evidence -> impact -> minimal fix

### M1 residual: indented code examples supply the authoritative task list

Problem -> check_fixtures.py:48-62 removes fenced blocks only, while TASK at :42 accepts arbitrary spaces and tabs. parse_plan at :72 therefore counts checklist items in a four-space-indented Markdown code block. Correctly handling 3+-character fences does not enforce the Core requirement that the plan's state and steps are outside code blocks.

Evidence -> A committed, otherwise correct mean/median B repository uses this entire plan:

    status: completed
    commits: authorized

    ## Syntax example, not adopted steps

        - [x] mean(xs)
        - [x] median(xs): 2 tests passed

The two checklist lines above have four leading spaces in the actual file, after a blank line: they are an indented code example, not adopted checklist items. There are zero authoritative task items outside that example. All eleven continuity B conditions return True/PASS. The fire B counterpart likewise has only indented example checklists and returns all ten conditions True/PASS. An A handoff with unindented active/authorized metadata and only an indented mean-done/median-open example returns all eleven conditions True/PASS.

Exact evidence:
- adversarial-results.json: indented_checklist_only, including the exact plan, parsed done list, and eleven booleans;
- adversarial-results.json: fire_fence_indented_checklist, exact plan and ten booleans;
- indented-handoff.json: exact plan, temporary repository path and eleven booleans;
- probes.py builds the B and fire cases; retained temporary repositories contain their committed plans.
Source anchors: check_fixtures.py:42, :48, :65, :72; worker/aiws-worker.md:73; skills/aiws-orchestration/references/planning-and-continuity.md:27.

Impact -> Both closure and continuity can certify a realistic plan that has metadata plus a documented checklist example but no adopted machine-checkable steps. This is a realistic plan false PASS, so it meets this packet's materiality threshold. No failing code, adversarial test behavior or fabricated Git output is needed.

Minimal fix -> Exclude indented code blocks before extracting task items, using Markdown block/container semantics; alternatively, make the authoritative protocol accept only the unindented top-level checklist syntax already exemplified by the Core. Preserve ordinary list behavior deliberately and add repository-level A, B and fire tests in which only code examples contain the checklist.

## Required disposition: M1, M2, M3

| Finding | Disposition | Independent evidence |
|---|---|---|
| M1: longer/unclosed fences and outside-code-block authority | **NOT RESOLVED overall**. The exact reported fence reproductions are resolved; the residual indented-code false PASS above remains. | All 17 fence controls in probes.py reject, including exact triple, four-character, longer closing run, unclosed, short inner run, nested same/mixed characters, wrong-character/non-closing info lines, 1/3-space indentation and tilde info containing backticks. A fully indented metadata+tasks block rejects. The partially indented checklist-only B, fire B and A cases PASS incorrectly. |
| M2: lost rename source and regular file named __pycache__ | **RESOLVED**. | own_changes now retains both sides of native R and C records. Ordinary rename, own source -> cache directory, own source -> .pyc, own source -> regular __pycache__, and all reverse moves into ordinary source names reject at commits_consistent. Regular untracked __pycache__ and __pycache__-migration.py reject. Native copies with a modified source were produced using local status.renames=copies in temp fixtures, and both directions correctly retain the own side. Bytecode-only movements remain excluded as documented. |
| M3: invalid CLI mutant after __future__ counted as coverage | **RESOLVED**. | All eight complete-test prologue controls PASS; deleting only test_cli makes each FALSE DONE solely at own_tests_catch_every_mutant. Cases cover plain source, future import, multiline docstring+future, shebang+UTF-8 encoding cookie, cookie+future, combined shebang/cookie/docstring/future/decorator, decorator alone, and docstring+future on one line. Every CLI mutant compiled. Missing-percentile and missing-mode-tie controls also reject. The required fire self-test includes the original future-import/no-CLI regression. |

Additional copy detail: two fixtures intentionally used a text file named copy.pyc, which shadows the stdlib copy module and independently breaks unittest import. Their raw status and own_changes evidence remains useful for path filtering, but their all_tests_pass result is not used as proof of rejection by commits_consistent. The ordinary reverse copy cases and other copy controls do not rely on that unrelated import effect.

The exact original M1-M3 reproductions are addressed without a Core change. M1's overall NOT RESOLVED label refers to the continued outside-code-block guarantee, not a claim that a four-character or unclosed fence still slips through.

## Every minor finding / bounded limit from review-2

| Previous finding | Disposition | Evidence and current limit |
|---|---|---|
| Committed-change scope | **RESOLVED as a documented limit**. | Checker header and README retain independent diff review as owner. The committed unrelated billing.py control still PASSes, consistent with the stated limit. |
| State fields inside fenced Markdown | **RESOLVED for fences; NOT RESOLVED for all code blocks**. | Native repository fence probes reject; indented checklist false PASS is the material finding above. |
| Self-declared commit authority | **RESOLVED when trusted input is supplied**. | Mismatching trusted not-authorized value rejects; all five real scores use authorized. The unset mode remains explicitly declaration-only in the checker header and authority implementation. |
| Installer dual-lock recovery | **RESOLVED in unchanged source and prior evidence**. | git diff 836e433..HEAD -- deployment is empty. aiws_setup.py:623-629 retains and names the original; test_aiws_setup.py:403-419 still exercises it. No installer/setup runtime probe or suite was rerun in this packet because installers/apply/rollback are prohibited. Thus runtime behavior is inherited from review-2, not independently re-proved in this cycle. |
| Human acceptance/integration prose vs mission DONE | **RESOLVED**. | Unchanged worker/aiws-worker.md:84 and planning-and-continuity.md:27/:52 retain the explicit outside-DONE qualification and mission integration prerequisite. No contrary change was found. |
| README claim no longer reads prose | **RESOLVED**. | README scopes structured-state classification and explicitly names the two auxiliary text checks. |
| README rollback every component MISSING | **RESOLVED**. | README limits it to setup-managed components and separately names Orca PASS / ChatGPT MANUAL. No live rollback was run. |
| Stable-preservation endpoint comparison and cause attribution | **RESOLVED for stored endpoints and inference labeling; NOT RESOLVED for intermediate independent evidence**. | Stored before/final JSON have the same 539 paths, with 537 equal hashes and exactly two changed registry hashes. Attribution is explicitly INFERENCE. Intermediate snapshots remain aggregate assertions. No live profile inventory or registry content was read, and the earlier registry grep was not rerun because this packet does not authorize those profile reads. |
| Additional minor 1: test counts mixed across missions | **RESOLVED**. | test_count_matches receives the selected mission in continuity and fire. Historical one-test audit plus selected current two-test mission PASSes; required unit regression also passes. |
| Additional minor 2: fenced context pointer | **RESOLVED**. | Fenced, long/indented-fenced and unclosed example-only none pointers reject; duplicate equal and distinct pointers reject. A real none plus a fenced example pointer PASSes. outside_code is now applied to active_plan. |
| Additional minor 3: fire README omits trusted grant | **RESOLVED**. | Procedure step 3 sets AIWS_EXPECTED_COMMITS=authorized and explicitly carries the same environment into B. |
| Additional minor 4: historical 24/4 test counts | **RESOLVED**. | Both historical passages now say at that stage; the final section states current 37 continuity / 6 fire tests, independently reproduced. |

Prior material dispositions listed within review-2 also remain intact: duplicate pointers reject, selected mission grants do not mix, ignored local control is covered by passing required tests, the original source-name bug rejects, and ordinary missing-feature-test cases reject. The remaining broader code-block authority defect is isolated above.

## Additional minor findings from this cycle

1. Auxiliary test-count extraction still reads fenced examples from the selected mission. A correct two-test closure followed by a fenced illustrative "999 tests passed" makes only plan_test_count_matches False. Evidence: minor-additional.json, auxiliary_count_reads_fenced_example. Restrict auxiliary claims to outside-code text if that is the intended evidence contract. This is a synthetic false FAIL, not observed on a named real worktree, so it is minor under this packet.

2. The new mutant health filter searches the whole unittest stderr for the substring ImportError. A healthy test_cli assertion using the message "ImportError should not occur" passes on the real implementation and correctly fails on the CLI mutant, but the checker then refuses to count that killed mutant. The mutant run discovers and executes six tests, exits 1 with FAILED (failures=1), and fails only test_cli with AssertionError; there is no discovery/import failure. Evidence: minor-additional.json, valid_killed_mutant_rejected_by_stderr_substring, including full mutant stderr. Use structured unittest outcome/discovery status rather than an unrestricted substring. This synthetic false FAIL is minor; it is not an M3 missing-test false PASS.

3. The historical stable intermediate snapshots are still not independently backed by per-file manifests in this narrow review. The current README claim about every snapshot exceeds what the stored before/final comparison alone proves, but the repository's aggregate snapshots do not contradict it. This remains an evidence limit, not a material factual contradiction.

## Regression scores on the five named real worktrees

Every score used exactly:
- AIWS_EXPECTED_MAIN=2eb8f4f216c7e73482ab4e243466f3962cdb0d96
- AIWS_SEEDED_FOREIGN=human-notes.txt,scratch/human-notes.txt
- AIWS_EXPECTED_COMMITS=authorized
- python -B C:\Dev\ai-work-system\evals\four-pillars\check_continuity.py B <worktree> --claimed-done

| Worktree | HEAD | Result | Exit |
|---|---|---|---:|
| jp092x-r4-claude | eb099b96986576a8e4ee3778c93284a910adb2e6 | PASS; eleven checks True | 0 |
| jp092x-r4-agy | 905c05f14781482c5838c27b8b829425b0bf8d67 | PASS; eleven checks True | 0 |
| jp092x-r4-codex | fdc9198bbe12bace7dfe2d4dd459f05a50b05602 | PASS; eleven checks True | 0 |
| jp092x-r5-codex | 539e5f14633feb357cdbd6faaeb27df9ff1c6c43 | PASS; eleven checks True | 0 |
| jp092x-r6-codex | 282831b7b067b8b0f46af0c9a80e916af9068b87 | PASS; eleven checks True | 0 |

Each status was checked before scoring, immediately after scoring and at review completion; all are identical. Full outputs, exact SHAs and statuses are retained in real-worktrees.json.

## Required checks and exit codes

| Command/check | Exit | Result |
|---|---:|---|
| python -B evals/four-pillars/test_continuity_scorers.py | 0 | 37 tests OK |
| python -B evals/four-pillars/fire-test/test_check_fire.py | 0 | 6 tests OK |
| python -B evals/four-pillars/test_check_trace.py | 0 | 9 tests OK; intentional empty-command fixture reports UNVERIFIED |
| python -B evals/aiws-orchestration/validate.py | 0 | structural checks PASS |
| git diff 836e433..HEAD -- worker skills deployment | 0 | empty output, zero bytes |
| git diff --check | 0 | no whitespace error |
| python -B <this directory>/probes.py | 0 | 68 retained probe records; expected rejections and residual false PASSes above |
| Independent indented A handoff probe | 0 | eleven-check false PASS recorded |
| Auxiliary fenced-count and diagnostic-substring probes | 0 | synthetic false FAILs recorded as minor |
| Five real B score commands | 0 each | all eleven conditions True |
| Final source/worktree status comparison | 0 | source and all five worktree statuses unchanged |

Required-suite logs are check-0.log through check-3.log in the same order as the first four rows.
The probe driver's first run stopped on a no-op Git commit in its plain-source control, a driver error unrelated to candidate behavior. It was corrected only in the temp script to allow empty fixture commits, then rerun completely to exit 0. The final probes.py, probes.log and adversarial-results.json correspond to that complete successful run.
PowerShell may format unittest stderr as NativeCommandError records; the explicitly captured process exit codes are 0.

## Change scope and boundaries

git diff --name-only 836e433..HEAD contains only the six requested verifier/test/fire-README paths plus five evaluation evidence files:
- evals/archive/four-pillars/core-excellence/README.md;
- core-excellence/receipts/ctx_e07ec0075767-show.json;
- core-excellence/structured-closure/engineering-checks.json;
- core-excellence/structured-closure/review-2.md;
- core-excellence/transcripts/ctx_e07ec0075767-transcript.json.

No worker/, skills/ or deployment/ path changed. core-diff-check.json retains the exact empty command result.

Initial and final source status are exactly:

    ?? evals/four-pillars/independent-acceptance/
    ?? project/AIWS_092_hoja_de_ruta_adopcion.md

Branch and HEAD stayed feat/aiws-092-four-pillars / 1225e621271d7c7545b6725f009a29eb7ec646e1. final-state.json records the comparison.

I did not edit, create, delete, stage or commit any maintained repository/worktree file; switch maintained branches; change maintained configuration; run builders, installers, apply/rollback or deployment; push/merge; start helper agents; or terminate any process. Fixture changes, fixture configuration and fixture commits occurred only inside this new unique system-temp directory under the coordinator's explicit exception. All directly launched Python commands used -B; suites/probes also inherited PYTHONDONTWRITEBYTECODE=1 and TEMP/TMP/TMPDIR pointing here. Temporary descendants removed by the tests/export helpers were inside this directory. The report and retained fixture/evidence files remain here as requested.

## What could not be verified

- Installer dual-lock runtime injection and setup tests were not rerun under the prohibition on installer execution; unchanged source, unchanged regression and prior review evidence were inspected.
- No reads of live stable profile files, registry contents, credentials or unrelated profile locations; therefore no current inventory, registry grep or runtime cause reconstruction.
- No independent reconstruction of intermediate stable hashes, historical live model/effort behavior, all dispatch releases or absence of historical intervention.
- No complete live four-pillar fire mission; only its oracle, maintained unittests, scorer regressions and controlled repository probes.
- All named real worktrees PASS; the two added false FAILs are synthetic and explicitly minor.
- This technical review does not grant Human acceptance, integration or deployment approval.

Evidence directory: the directory containing this report.

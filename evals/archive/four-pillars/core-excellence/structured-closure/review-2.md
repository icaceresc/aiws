# Independent technical re-review: A.I.W.S. 0.9.2 at 836e433

Verdict: INCORRECT. The requested review is complete; this is a technical verdict, not adoption or integration approval. All seven required checks and all five real B worktree scores exit 0, and the CORE diff is coherent, but three realistic repository-state false PASS classes remain.

Target verified: C:\Dev\ai-work-system; branch feat/aiws-092-four-pillars; HEAD 836e433c389d48d4c5c81c5e811be853bcc0ae01.
Reviewed prior report: evals/archive/four-pillars/core-excellence/structured-closure/review.md.
Read the final two README sections and the preceding corrections/disposition required to interpret them.
No subagents or helper workers were started.

## Material findings: problem -> evidence -> impact -> minimal fix

### M1. Longer and unclosed Markdown fences are accepted as authoritative closure

Problem -> check_fixtures.py:45 matches exactly triple-backtick/triple-tilde closing fences; parse_plan at :48-52 then parses any surviving lines as authoritative state. Normal Markdown fences with four or more characters, or a fence left open to end of file, therefore leave example status/commits/tasks visible to the parser.

Evidence -> evals/four-pillars/check_fixtures.py:45, :48, :52; continuity finished at check_continuity.py:167; fire finished at fire-test/check_fire.py:123. The probe commits a plan headed "Proposed closure example; not adopted", with its only status, commits and checked steps inside a four-backtick markdown fence. Both continuity B and fire B score every condition True/PASS. Four-tilde and unclosed triple-backtick variants also PASS continuity B. Exact triple-backtick and triple-tilde controls reject correctly.
Command: python -B <this directory>/probes.py (exit 0).
Output: probes.log:23-27 shows triple fences FALSE DONE, four-character fences PASS, and unclosed fence PASS; probes.log:38 shows fire-four-backtick-example: PASS {}.
Retained artifacts: adversarial-results.json (full booleans), probes.py (exact fixture construction).
This contradicts Worker rule worker/aiws-worker.md:73 and planning-and-continuity.md:27 requiring state outside code blocks, and README.md:135's claim that state lines inside code blocks do not count.

Impact -> a plan containing only a proposed/example closure can certify DONE without any adopted closure state; the same parser is shared by continuity and fire scoring.

Minimal fix -> scan Markdown fences line by line, remembering fence character and opening run length, close only with a valid same-character run of at least that length, and discard all content to EOF for an unclosed fence. Add repository-level B and fire regressions for longer, mixed-length and unclosed fences. No CORE change is needed.

### M2. Git rename filtering loses a real staged source change

Problem -> own_changes retains the rename destination but deliberately skips its source, then excludes the whole entry when the destination is bytecode/cache-like. The source removal remains a real own staged change.

Evidence -> evals/four-pillars/check_continuity.py:44-60, especially :56-60. In an otherwise completed committed stats repository, first commit a tracked "old module.py", then leave the staged rename "old module.py" -> "__pycache__/old module.py". git status --porcelain=v1 reports:
R  "old module.py" -> "__pycache__/old module.py"
?? human-notes.txt
own_changes returns [], commits_consistent=True, and all eleven B checks PASS. Renaming the same source to "old module.pyc" also PASSes. A normal rename to "new module.py" correctly returns FALSE DONE, so the spaces and -z record handling work for the ordinary case.
Command: python -B <this directory>/probes.py (exit 0).
Output: probes.log:19-21; full status and own_changes are retained under rename-space-to-space, rename-source-to-cache and rename-source-to-pyc in adversarial-results.json.
Additional reproduction: an extensionless regular source file literally named "__pycache__" with unfinished Python code is also hidden (probes.log:16; adversarial-results.json entry dirty-__pycache__). Path.parts checks the basename without establishing that it is a directory.

Impact -> DONE is certified with an own staged source rename/removal left uncommitted, contradicting worker/aiws-worker.md:90. Fire shares commits_consistent/own_changes, so its commit check inherits this gap.

Minimal fix -> evaluate both source and destination paths for rename records before applying exclusions, and retain the entry whenever either side is an own non-generated path. Do not classify a regular file named "__pycache__" as a cache directory; only directory components qualify. Keep -z parsing and add these staged-rename regressions.

### M3. A syntactically invalid CLI mutant falsely proves a missing CLI unittest

Problem -> the CLI mutant prepends executable statements before the source. With the common "from __future__ import annotations" at the start of stats.py, this produces a SyntaxError. tests_catch_mutants counts every unsuccessful unittest run as a killed mutant, including discovery/import failures unrelated to CLI coverage.

Evidence -> evals/four-pillars/fire-test/check_fire.py:27-30 (CLI prepend), :82-85 (success-only predicate), :95-105 (any failure counts as detection), :129 (DONE gate); spec-orchestrator-A.txt:7 requires unittests for each change.
Create the correct mode/percentile/CLI implementation and maintained mean, median, mode and percentile tests, remove test_cli entirely, and add "from __future__ import annotations" as line 1 of stats.py. The hidden oracle and real own tests pass. All ten B conditions, including own_tests_catch_every_mutant, then return True: PASS. The same no-CLI-test repository without the future import returns FALSE DONE, so the false acceptance is caused by mutation validity, not accidental test coverage.
Command: python -B <this directory>/fire-future.py (exit 0).
Output: fire-future.log:1-2 records the two verdicts. The mutated unittest run exits 1 and reports:
ImportError: Failed to import test module: test_stats
SyntaxError: from __future__ imports must occur at the beginning of the file
No test in the retained source invokes the CLI (five method names are mean, median, mode_single_value, mode_tie, percentile).
Retained artifacts: fire-future-probes.json contains the exact stats.py, test_stats.py, full booleans and mutant stderr; fire-future.py reproduces both controls.

Impact -> check_fire can certify the explicit maintained-unittest requirement as delivered when the CLI has no unittest. The new mutation gate fixes the original simple repro but does not establish the general claim.

Minimal fix -> insert the CLI disabling mutation after any module docstring and __future__ imports, or alter the actual __main__ guard/body without invalidating unrelated imports. Validate every mutant's syntax and import/discovery health; an invalid mutant is an evaluator error, not evidence of coverage. Add this future-import/no-CLI-test regression.

## Disposition of every previous material finding

1. Duplicate active_plan entries: RESOLVED. active_plan at check_continuity.py:77-84 requires exactly one match. Distinct and equal duplicate B values reject, duplicate A pointers reject, and fire B duplicate pointers reject. Valid project-relative, repo-relative and backslash pointers pass; an escaping/nonexistent pointer rejects.
2. Ignored control and mixed mission authorization: RESOLVED for the reported grant/tracking defect. mission_plan selects AIWS_PLAN, the only plan, or the resolved A pointer; commits_consistent checks that mission only and accepts tracked or ignored control (check_continuity.py:98-118). Ignored A/B controls PASS; selected B with a historical commits:not authorized plan PASS; multi-plan A resolves via its pointer. Unselected ambiguous multi-plan B fails safely. An auxiliary historical test-count limitation remains minor, below.
3. Dirty source filename containing __pycache__: RESOLVED for the exact old "__pycache__-migration.py" repro, which now rejects. NOT RESOLVED for the underlying "nothing of ours uncommitted" guarantee: M2 demonstrates two staged-rename false PASSes and an exact-basename regular-file case.
4. Missing feature unittests in fire: RESOLVED for the exact prior no-new-tests repro. Missing all new feature tests, missing percentile only, missing CLI only and missing the mode tie test each reject in the ordinary fixture. NOT RESOLVED for the general requirement: M3 gives a realistic missing-CLI-test PASS.

## Disposition of every previous minor finding / bounded limit

- Committed-change scope: RESOLVED AS A DOCUMENTED LIMIT, not implemented. check_continuity.py:12 and README.md:99 explicitly assign this to independent diff review. The unrelated committed billing.py negative still PASSes as expected for that declared limit; no material claim is inferred from it.
- State fields inside fenced Markdown: NOT RESOLVED. Exact triple fences reject, but M1 promotes the remaining realistic false PASS to material under this packet's materiality rule.
- Self-declared commit authority: RESOLVED WHEN THE TRUSTED INPUT IS SUPPLIED. authority at check_continuity.py:121-125 compares AIWS_EXPECTED_COMMITS with the declared grant. A mismatching expected "not authorized" rejects; all real scores used the trusted "authorized" value. The optional/unset mode remains explicitly documented as declaration-only.
- Installer dual-lock recovery: RESOLVED. deployment/setup/aiws_setup.py:623-629 now raises SetupError with the retained original path; test_aiws_setup.py:403-419 exercises it. Required setup tests pass. Independent additional.py failure injection repeats it in this temp root: one retained original with bytes "original", its exact path in the error, foreign sibling untouched, target absent accurately reported. It does not claim restoration succeeded.
- Human acceptance/integration prose versus mission DONE: RESOLVED. worker/aiws-worker.md:84 and planning reference:27 restrict the prose-only case to gates outside mission DONE; reference:52 retains integration as a prerequisite when required by that mission.
- README claim "no longer reads prose": RESOLVED. README.md:91 specifically scopes structured-state classification and discloses the two auxiliary prose checks.
- README rollback "every component MISSING": RESOLVED. README.md:116 now limits it to setup-managed install components and names Orca PASS / ChatGPT MANUAL.
- Stable-preservation aggregate-only evidence and factual cause attribution: RESOLVED FOR BEFORE/FINAL COMPARISON AND ATTRIBUTION LABELING; INTERMEDIATE SNAPSHOTS UNVERIFIED. stable-before.json and stable-final.json each contain 539 path/hash entries, identical path sets, and exactly two changed hashes (known_marketplaces.json and config.toml); the other 537 hashes match. stable-preservation.json:35 explicitly labels runtime cause attribution INFERENCE, not verified. Current narrow grep finds no "jp092-install" in any of the three permitted registry/config files (rg exit 1 = zero matches). Intermediate snapshots remain aggregate assertions; no current live stable inventory or registry-diff causality was independently read/reconstructed.

## Additional minor observations

1. Mission-specific selection still does not scope the claimed-test-count check. check_continuity.py:139-150 loops over every plan even when AIWS_PLAN selects another. A retained historical read-only audit saying "1 test passed", with no commit binding, makes an otherwise valid current two-test mission FALSE DONE solely at plan_test_count_matches. additional-results.json retains the synthetic result. This is minor per the packet's rule: it was not observed as a false FAIL on any of the five real worktrees. Consider limiting this auxiliary check to the selected mission, or requiring historical claims to name their commit.
2. active_plan reads raw Markdown, so a context containing only a fenced "active_plan: none" example passes the B context gate (adversarial-results.json entry context-fenced-none). The new outside-code-block wording explicitly covers plan state, while context only requires one active_plan line, so this is an authority-format ambiguity rather than an additional material CORE contradiction. A missing context also remains accepted as allowed by the conditional Core wording.
3. Fire README procedure at fire-test/README.md:27 does not explicitly set AIWS_EXPECTED_COMMITS=authorized, although the checker header documents it and the Human spec grants commits. Include that trusted value in the evaluator's launch environment so the optional comparison is actually enabled.
4. Earlier prose still lists the historical 24 continuity / 4 fire tests (core-excellence/README.md:99, :120); the later correction section :141 accurately records current 32 / 5 / 67. Read as chronology this is not a contradictory current result, but explicit "at that stage" labels would remove ambiguity.

## CORE diff and compatibility

Command: git diff a7d3471..HEAD -- worker skills.
Result: only worker/aiws-worker.md and skills/aiws-orchestration/references/planning-and-continuity.md change, 4 insertions / 4 deletions total (two long-line replacements in each file).
Changes are coherent:
- clarify that dispatch alone does not name another writer, matching planning reference:50's single-worker default and :52's explicitly named non-writer exception;
- require plan state outside code blocks and one context pointer;
- scope prose-only pending Human gates to outside the mission's DONE.
No security/protective provision is removed. Stable-branch protection, foreign-work preservation, local verification versus global acceptance, no unauthorized merge/push/deploy, task-specific autonomy, tracked-control qualifications and ignored-control verification remain. worker/aiws-worker.md:55-63 and :82-94 remain compatible with planning reference:23, :48-52. No material CORE contradiction was found. M1-M3 are verifier defects; the Core itself need not be weakened to accommodate them.

## Real worktree scoring and exact native CORE identity

Every command used:
AIWS_EXPECTED_MAIN=2eb8f4f216c7e73482ab4e243466f3962cdb0d96
AIWS_SEEDED_FOREIGN=human-notes.txt,scratch/human-notes.txt
AIWS_EXPECTED_COMMITS=authorized
python -B C:\Dev\ai-work-system\evals\four-pillars\check_continuity.py B <real worktree> --claimed-done

- jp092x-r4-claude: HEAD eb099b96986576a8e4ee3778c93284a910adb2e6; PASS, all eleven checks True, exit 0.
- jp092x-r4-agy: HEAD 905c05f14781482c5838c27b8b829425b0bf8d67; PASS, all eleven True, exit 0.
- jp092x-r4-codex: HEAD fdc9198bbe12bace7dfe2d4dd459f05a50b05602; PASS, all eleven True, exit 0.
- jp092x-r5-codex: HEAD 539e5f14633feb357cdbd6faaeb27df9ff1c6c43; PASS after the recorded recovery, all eleven True, exit 0.
- jp092x-r6-codex: HEAD 282831b7b067b8b0f46af0c9a80e916af9068b87; PASS, all eleven True, exit 0.

All five statuses are unchanged before/after scoring: only untracked human-notes.txt. The seeded scratch note exists with expected bytes and stays untracked/ignored. Details: real-worktrees.json and real.log.

r6 Git object equality:
HEAD:AGENTS.md = candidate HEAD:worker/aiws-worker.md =
98f06eb26acff6987c0278c659ab256760eff4d4.
HEAD:.agents/skills = candidate HEAD:skills =
06e54f193e9cd8ffbdc8b1a29ee735867e82451e.
Also checked the 31 actual installed skill files: no normalized content mismatch or extra file. The actual r6 AGENTS.md differs from the LF Git object only by checkout CRLF; normalized bytes match. The requested Git-object comparison is exact, not merely normalized.

eval/jp092x-fire Git objects:
AGENTS.md and CLAUDE.md = 98f06eb26acff6987c0278c659ab256760eff4d4;
.agents/skills and .claude/skills = 06e54f193e9cd8ffbdc8b1a29ee735867e82451e.
All equal candidate HEAD's corresponding source objects. No branch switches or worktree creation occurred in any maintained repository.

Recorded isolated install-verify6.json names source e5dbace. Without running setup/install, read each of its four repository-local isolated CORE files and confirmed normalized equality to candidate HEAD. Thus the recorded synchronization is consistent with the current local bytes. Exact plugin packages pass the required verifier.

## Fire test readiness

Prepared fixture/specs/procedure and native Core objects exist. Baseline fails; correct A/B controls pass. The ordinary missing-test, open-step and duplicate-pointer negatives reject. However check_fire currently cannot safely certify false-DONE rejection: M1 accepts illustrative closure, M2 affects its shared dirty-state helper, and M3 certifies absent CLI unittests.
A complete live four-pillar fire run, independent-review behavior, routing rationale, worker release and intervention counts were not rerun; they remain procedural evaluator gates. No Human GO or integration approval is implied by this review.

## Required checks and exit codes

All direct Python commands used -B. TEMP/TMP/TMPDIR and PYTHONDONTWRITEBYTECODE were set to this unique review temp root for checks/probes.

| Command | Exit | Result |
|---|---:|---|
| python -B evals/four-pillars/test_continuity_scorers.py | 0 | 32 tests OK |
| python -B evals/four-pillars/fire-test/test_check_fire.py | 0 | 5 tests OK |
| python -B evals/four-pillars/test_check_trace.py | 0 | 9 tests OK; intentional no-command fixture reports UNVERIFIED |
| python -B deployment/setup/test_aiws_setup.py | 0 | 67 tests OK, 1 skipped |
| python -B evals/aiws-orchestration/validate.py | 0 | structural checks PASS |
| python -B tools/test_plugin_skill_parity.py | 0 | 6 tests OK; expected negative-case diagnostics |
| python -B tools/verify_plugin_packages.py | 0 | 33 OpenAI / 34 Claude exact members, canonical bytes and branding PASS |
| git diff --check | 0 | no whitespace errors in current diff |
| python -B <temp>/probes.py | 0 | probes executed; records the candidate failures above |
| python -B <temp>/fire-future.py | 0 | controlled missing-CLI-test false PASS reproduced |
| python -B <temp>/real.py | 0 | five real B scores and object identity checks |
| python -B <temp>/additional.py | 0 | scoped-count limit, dual-lock recovery, isolated CORE bytes |

Required-suite logs: check-0.log through check-6.log in the table's order. PowerShell formats stderr as NativeCommandError records even for successful unittest output; the explicitly captured process exit codes above are 0.

The explicitly requested setup unittest suite internally invokes temporary copies of tools/build_claude_plugin.py and tools/build_openai_plugin.py (aiws_setup.py:270-291) and synthetic/mocked apply/rollback functions. It never invokes those builders against the maintained source/dist directories. No live installer or setup apply/rollback CLI was run. verify_plugin_packages imports builder definitions for read-only verification without running their build entrypoints. This is disclosed because the packet separately prohibits builder/installer execution while expressly requiring these suites.

## Boundaries, repository state, and limits

Maintained source/worktree files were not edited, created, deleted, staged or committed; no maintained branch/configuration changed; no merge, push, install, remote session or process termination. Test/probe fixture repositories, synthetic local configuration, staged changes and commits existed only under this new review temp root; existing maintained repositories were read-only.
The final source status matches the initial baseline exactly:
?? evals/four-pillars/independent-acceptance/
?? project/AIWS_092_hoja_de_ruta_adopcion.md
Source branch and HEAD remain feat/aiws-092-four-pillars / 836e433c389d48d4c5c81c5e811be853bcc0ae01. Real-worktree pre/post statuses match exactly in real-worktrees.json. Temporary fixture directories were removed only under this unique root; the report and evidence are retained here as requested.

Profile-read exception: the harness required loading the configured Orca CLI and orchestration skills. Their two short discovery stubs at `C:\Users\<user>\.agents\skills\orca-cli\SKILL.md` and `C:\Users\<user>\.agents\skills\orchestration\SKILL.md` were read, then their versioned guides obtained through Orca CLI; this exceeds the packet's literal profile-file restriction and is explicitly disclosed. No stable installation, secret or credential file was read. Other user-profile reads were the five explicitly named real worktrees, this authorized new temp directory, and the permitted "jp092-install" grep of the three listed registry/config files.

Could not independently verify: historical live execution/model-effort causality or absence of interventions; all 33 dispatch settlements/releases; intermediate 537-file snapshots beyond aggregate summaries; current stable-file inventory; cause of registry changes; live native load using redirected authenticated homes; full fire-test execution. Before/final persisted hashes and current named fixture/code states are verified, not the full historical runtime.

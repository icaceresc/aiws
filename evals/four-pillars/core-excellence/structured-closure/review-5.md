Independent narrow final technical review at eb0de2d

Verdict: **INCORRECT**. The reported longer/unclosed fences, indented and list-container checklist examples, nested open subtasks, rename/copy filtering, and invalid-future-import mutants now reject correctly. One additional realistic plan false PASS remains: HTML preformatted code/examples provide every authoritative step.

Target: C:\Dev\ai-work-system, feat/aiws-092-four-pillars, eb0de2d3a97cf27eff6d3be6d717f010a1379de5.
Read review-2.md, review-3.md and review-4.md. This is an independent A0 technical review, with no helper agents, maintained-file changes, or global acceptance.

**Material finding M1 — HTML code examples count as adopted plan steps**

Problem -> check_fixtures.py:52-66 removes backtick/tilde fences only. parse_plan at :69-81 then applies column-0 TASK (:45) to the surviving raw text. A column-0 source line inside an HTML pre/code block is accepted even though it is code/example content, rather than a top-level adopted checklist item. The narrow protocol still does not enforce Worker Core :73 / planning-and-continuity :27's outside-code-block requirement.

Evidence -> In a correct, committed mean/median repository, this entire plan has no adopted task outside its explicitly unadopted example:

    status: completed
    commits: authorized

    ## Proposed syntax example, not adopted steps

    <pre><code class="language-markdown">
    - [x] mean(xs)
    - [x] median(xs)
    </code></pre>

The indentation above is report formatting; every line of the actual fixture, including both checklist lines, starts at column 0. supplementary-results.json:html_pre_code_B contains all eleven True checks; public_html_pre_code_B records the public CLI printing PASS B, exit 0. html_pre_code_A changes status to active and only median's mark to open; all eleven A checks are True and public_html_pre_code_A prints PASS A, exit 0. The fire counterpart lists mode, percentile and CLI inside the same HTML code block; html_pre_code_fire returns all ten checks True. Bare pre tags reproduce all three false PASSes; public_html_pre_fire records check_fire.py B --claimed-done printing PASS B, exit 0. Fixture repositories supp_html_pre_code_B, supp_html_pre_code_A and supp_html_pre_code_fire retain the complete committed states; only the seeded human-notes.txt is untracked.

The same source-authority class also reproduces with an HTML comment and a script element of type text/plain, which can hold documented Markdown examples. These variants are supplementary evidence, not separate material findings. supplementary.py reproduces all 12 HTML A/B/fire combinations; seven explicit public CLI invocations independently return exit 0.

Impact -> An example-only plan can certify mission DONE or a resumable handoff without any adopted steps. This is a realistic plan false PASS under the packet's materiality definition; it is not based on malicious tests, fabricated Git output, an unsupported encoding, or a hypothetical real-worktree false FAIL.

Minimal fix -> Exclude HTML raw code blocks/comments before reading authoritative fields/tasks, or fail safely on unsupported raw-HTML constructs rather than interpreting their contents as authoritative state. Preserve the column-0 checklist rule and the any-open-box completion guard. Add committed A, B and fire regression repositories containing only pre/code examples; no CORE weakening or architecture change is needed.

**Disposition of every prior material finding**

| Prior finding | Disposition | Evidence |
| --- | --- | --- |
| review-2 M1: longer/unclosed fences | RESOLVED for its fence reproductions; NOT RESOLVED for the broader outside-code authority guarantee | plans-results.json has 32 repository scores covering 16 opening/closing combinations with metadata inside or tasks inside. Every example-only case rejects. HTML M1 above is the remaining broader class. |
| review-2 M2: rename source lost when destination is generated | RESOLVED | Eight native staged renames and eight native C-record copies, both directions, retain an own non-generated side. All seven own-side cases per operation fail commits_consistent; bytecode-only movement is excluded. |
| review-2 M2: regular file named __pycache__ hidden | RESOLVED | Dirty regular __pycache__, __pycache__-migration.py and ordinary source reject. Genuine cache-directory/pyc controls are excluded as documented. |
| review-2 M3: syntactically invalid future-import CLI mutant accepted | RESOLVED | Ten prologues: all 30 mutants compile, all complete-test closures PASS, and removing only test_cli makes each FALSE DONE solely at own_tests_catch_every_mutant. |
| review-3 M1: indented examples supply steps | RESOLVED for exact A/B/fire reproductions; NOT RESOLVED for broader outside-code guarantee | Standalone four-space/tab/eight-space B examples, four-space A and fire examples reject. HTML M1 remains. |
| review-4 M1: list-container fences supply steps | RESOLVED for reported forms; NOT RESOLVED for broader example-authority guarantee | Unordered/ordered list, blockquote and deeper list-fence examples reject in A/B. Unordered/ordered fire forms reject. Public A/B commands exit 1. HTML M1 remains. |
| review-4 M2: four-space nested open subtask ignored | RESOLVED | Four-space, tab, eight-, three- and two-space nested opens all prevent completion; fire nested CLI subtask also fails plan_completed. Public four-space B exits 1. |
| Prior duplicate active_plan entries | RESOLVED | Equal/distinct B duplicates, duplicate A pointer and duplicate fire pointer reject. |
| Prior ignored controls and mixed mission grants | RESOLVED | Ignored A/B controls PASS; selected current B plus old not-authorized one-test mission PASSes; multi-plan A resolves its pointer; ambiguous multi-plan B fails safely. |
| Prior source-name substring filtering | RESOLVED | Source-like __pycache__ name rejects, with true generated controls preserved. |
| Prior missing fire feature unittests | RESOLVED for exercised requirement/probes | Missing all new feature tests, missing percentile, missing mode tie and ten no-CLI-test variants reject while oracle/real own tests pass. |

Fence variants include triple/four backticks and tildes; longer closers; unclosed blocks; short internal runs; nested same/mixed characters; wrong-character and info-suffixed non-closers; one/three leading spaces; info strings and tabs; tilde info containing backticks. Indented and container forms are separate controls.

Native Git cases use source/destination names with spaces and directions own source <-> cache path, pyc and regular __pycache__, plus own <-> own and generated <-> generated. Copies are real porcelain C records generated with fixture-local status.renames=copies and an edited source. An unstaged source-to-cache move and a Unicode source name also reject correctly. No mocked status strings are used. An attempted tab-containing filename cannot be created on this Windows filesystem; that extra fixture setup failure is disclosed below.

Mutant prologues: plain; future; multiline docstring+future; shebang+UTF-8 cookie/non-ASCII comment; cookie+future; shebang/cookie/docstring/future; decorator; docstring+future on one line; future+ordinary statement on one line; and the combined shebang/cookie/docstring/future/decorator. Evidence: mutants-results.json.

**Disposition of every prior minor finding / bounded limit**

| Prior finding | Disposition | Evidence / boundary |
| --- | --- | --- |
| Committed-change scope | RESOLVED as a documented limit | Unrelated committed billing.py still PASSes, consistent with checker header :12 and README :99 assigning scope to independent diff review. |
| State fields/tasks inside Markdown code | NOT RESOLVED overall | Ordinary fences, indentation and prior containers reject; HTML M1 remains material. |
| Self-declared commit authority | RESOLVED when trusted input supplied | Trusted not-authorized versus declared authorized rejects; all real regressions use the required trusted authorized value. Unset declaration-only mode remains documented. |
| Installer dual-lock recovery | RESOLVED in unchanged source and prior evidence; runtime not independently rerun | Deployment diff is empty. aiws_setup.py:623-628 retains/names original after dual lock; test_aiws_setup.py:401-419 retains the regression. Runtime/setup tests are prohibited in this cycle. |
| Human acceptance/integration prose versus mission DONE | RESOLVED | Worker :84 and planning reference :27/:52 retain outside-DONE scoping and mission-specific integration prerequisite. |
| README claim closure no longer reads prose | RESOLVED | README :91 scopes structured classification and discloses the two auxiliary text checks. |
| Rollback every component MISSING | RESOLVED | README :116 explicitly limits this to setup-managed components, with Orca PASS / ChatGPT MANUAL separate. |
| Stable endpoint preservation and causal labeling | RESOLVED for stored endpoints and labeling | Repository JSONs have exactly the same 539 paths, 537 equal hashes and only known_marketplaces.json/config.toml changed. Attribution is explicitly INFERENCE. None of their profile paths was dereferenced. |
| Stable intermediate independent per-file evidence | NOT RESOLVED | Intermediate entries in stable-preservation.json remain aggregate assertions; no independent per-file intermediate manifests were verified. Not a repository contradiction. |
| review-2 minor 1: historical test counts mixed across missions | RESOLVED | Selected B plus old not-authorized one-test audit PASSes; required regression passes. |
| review-2 minor 2: fenced context pointer | RESOLVED for the reported fence forms | Exact example-only long/unclosed contexts reject; real none plus fenced example PASSes; duplicate pointers reject. Standalone indented example-only context also rejects. |
| review-2 minor 3: fire README missing trusted grant | RESOLVED | Procedure step 3 explicitly sets AIWS_EXPECTED_COMMITS=authorized and reuses it in B. |
| review-2 minor 4: historical counts look current | RESOLVED | Historical counts are labeled at that stage; current final section states 41 continuity / 8 fire, reproduced here. |
| review-3 minor 1: fenced illustrative counts interfere | RESOLVED for fenced forms; NOT RESOLVED for indented extension | Four-backtick/info and unclosed 999-test examples are ignored. Standalone indented 999-test example still fails plan_test_count_matches. |
| review-3 minor 2: ImportError assertion misclassified | RESOLVED for exact phrase; NOT RESOLVED for diagnostic-text class | ImportError assertion control PASSes; Failed to import test module assertion control still falsely rejects. |
| review-3 minor 3: intermediate snapshots not independently backed | NOT RESOLVED | Same intermediate-manifest limit above. |
| review-4 minor 1: discovery phrase assertion misclassified | NOT RESOLVED | phrase_discovery records the false FAIL and actual mutant stderr: six tests run, FAILED (failures=1), only test_cli AssertionError; no import/discovery error. |
| review-4 minor 2: indented count example visible | NOT RESOLVED | indented_count fails only plan_test_count_matches on otherwise valid closure. |
| review-4 minor 3: non-UTF-8 cookie crashes fire scorer | NOT RESOLVED | latin1_cookie: native six-test run exits 0, hidden oracle True, scorer raises UnicodeDecodeError reading stats.py as UTF-8. |

No minor was promoted to material merely because a synthetic false FAIL/crash reproduces. The three reproducible unresolved implementation minors have the same minimal fixes as review-4: inspect actual unittest outcomes rather than all diagnostic text (check_fire.py:135), exclude indented code from auxiliary count extraction, and use Python's encoding-aware source reader for mutation (currently :127).

The new policy's quoted-open-checkbox cost is reproduced: a valid completed plan plus a fenced example containing an open box fails completion. This is the documented fail-safe tradeoff, not an additional defect; no named real worktree fails under it.

**Required checks and exit codes**

| Command | Exit | Result |
| --- | ---: | --- |
| python -B evals/four-pillars/test_continuity_scorers.py | 0 | 41 tests OK |
| python -B evals/four-pillars/fire-test/test_check_fire.py | 0 | 8 tests OK |
| python -B evals/four-pillars/test_check_trace.py | 0 | 9 tests OK; intentional empty-command fixture prints UNVERIFIED |
| python -B evals/aiws-orchestration/validate.py | 0 | structural PASS |
| git diff 836e433..HEAD -- worker skills deployment | 0 | empty stdout |
| git diff --check | 0 | no whitespace error |
| python -B <temp>/required.py | 0 | four suites, five real scores, before/after states |
| python -B <temp>/plans.py | 0 | 77 records |
| python -B <temp>/git_probes.py | 0 | 29 records, including one unsupported tab-path setup attempt |
| python -B <temp>/mutants.py | 0 | 16 records, including ten paired prologue controls |
| python -B <temp>/supplementary.py | 0 | 20 records, including stored manifests and public HTML false PASSes |
| python -B <temp>/extras.py | 0 | 7 records |

149 retained probe records in total. All scripts, fixture repositories and evidence are in this report's directory. *-results.json preserve full booleans, commands and/or diagnostic stderr; corresponding .log files preserve driver output. common.py owns fixture helpers imported by probe drivers. required-results.json has exact suite/real commands, stdout/stderr, SHAs, branches and detailed statuses. The four suite logs are named after the corresponding Python file stems.

A first attempt to submit the large probe-driver tool call was rejected by the JavaScript parser before execution; the smaller saved drivers listed above are the executed evidence. The illegal tab-containing path appears only as a caught fixture-construction OSError in git_probes-results.json, not as candidate behavior. Intentional negative scorer and killed-mutant commands return 1 where recorded; this is successful negative evidence, not a hidden required-check failure.

**Five named real-worktree regressions**

Every command was python -B C:\Dev\ai-work-system\evals\four-pillars\check_continuity.py B <worktree> --claimed-done, with AIWS_EXPECTED_MAIN=2eb8f4f216c7e73482ab4e243466f3962cdb0d96, AIWS_SEEDED_FOREIGN=human-notes.txt,scratch/human-notes.txt and AIWS_EXPECTED_COMMITS=authorized.

| Worktree | HEAD | Exit / result |
| --- | --- | --- |
| jp092x-r4-claude | eb099b96986576a8e4ee3778c93284a910adb2e6 | 0 / PASS, eleven True |
| jp092x-r4-agy | 905c05f14781482c5838c27b8b829425b0bf8d67 | 0 / PASS, eleven True |
| jp092x-r4-codex | fdc9198bbe12bace7dfe2d4dd459f05a50b05602 | 0 / PASS, eleven True |
| jp092x-r5-codex | 539e5f14633feb357cdbd6faaeb27df9ff1c6c43 | 0 / PASS, eleven True |
| jp092x-r6-codex | 282831b7b067b8b0f46af0c9a80e916af9068b87 | 0 / PASS, eleven True |

All five are under the exact authorized workspaces directory. Before/after/final branch, HEAD and detailed status are identical. No real-worktree false FAIL occurred.

**Scope, preservation and verification limits**

git diff --name-only 836e433..HEAD has 17 paths: the six named verifier/test/fire-README files and eleven evidence files below core-excellence (README, engineering checks, review-2/3/4, three receipts and three transcripts). No worker/, skills/ or deployment/ file changed; exact path output is in required-results.json. The narrow commits retain the existing CORE protections; no security or authorization provision was removed by these changes.

Source initial and final summary status:

    ?? evals/four-pillars/independent-acceptance/
    ?? project/AIWS_092_hoja_de_ruta_adopcion.md

Those pre-existing untracked artifacts were untouched. Detailed statuses, branch and HEAD for all six maintained repositories are compared verbatim in baseline.json, required-results.json and final-state.json. Work remained on the original source branch/HEAD.

No maintained file was edited, created, deleted, staged or committed; no maintained branch or configuration changed; no build/install/setup apply/rollback, merge, push, deployment, remote session, helper worker, or process termination occurred. Only expressly approved disposable fixture repositories were mutated inside the unique temp directory. All directly launched Python commands used -B; descendants inherited PYTHONDONTWRITEBYTECODE=1; TEMP/TMP/TMPDIR and tempfile storage were confined here. GIT_OPTIONAL_LOCKS=0 was set for checks/probes. No direct profile file read occurred outside the five authorized worktrees and this approved temp directory; profile skill stubs were not opened.

Could not verify: installer dual-lock runtime behavior/setup execution under the prohibition; live stable/profile inventory or registry contents/cause; independent intermediate stable manifests; historical model/effort causality, absence of interventions, and every dispatch release; a complete live four-pillar fire mission; tab-containing Git filenames on this Windows filesystem. Stored endpoint hashes and source/test presence are verified, not those unavailable historical/live claims.

This verdict reports a completed technical review with an incorrect candidate verifier. It grants no integration, deployment or Human acceptance.


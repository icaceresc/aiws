# Independent narrow technical review at 546e4f3

Verdict: **INCORRECT**. The review is complete, but the candidate still accepts a realistic example-only plan: raw HTML containers outside the new tag denylist can provide every adopted step. All four required checks and all five named real B worktrees pass; no material rename/copy or missing-feature-test regression was reproduced.

Target verified: `C:\Dev\ai-work-system`, branch `feat/aiws-092-four-pillars`, HEAD `546e4f3f7e9315ed841df5e6e1e5c9276f8185e8`.
Prior reports read: `evals/archive/four-pillars/core-excellence/structured-closure/review-2.md`, `review-3.md`, `review-4.md`, and `review-5.md`.
Autonomy A0 on maintained repositories; no helper agents. Fixture mutations were restricted to this new unique system-temp directory under the packet's explicit exception.

## Material finding M1: generic and hidden HTML examples still provide authoritative steps

**Problem ->** `check_fixtures.py:48-49` rejects only a finite set of tags plus HTML comments. `outside_code` at :55-69 strips fences only, and `parse_plan` at :72-85 then counts column-0 checkbox text inside other raw HTML containers. A column-0 source line inside an HTML example is not thereby a top-level adopted checklist item. In particular, a hidden div can supply every step while showing no steps at all to the reader.

**Evidence ->** This entire committed B plan has no adopted steps outside its explicitly unadopted example:

```text
status: completed
commits: authorized

## Proposed closure syntax example, not adopted

<div hidden>
- [x] mean(xs)
- [x] median(xs)
</div>
```

Every line above is column 0 in the actual fixture. Correct mean/median code and ordinary two-test coverage are committed on a change branch; the foreign note stays intact/untracked; main is unchanged. All eleven continuity checks return True, and the public `check_continuity.py B <repo> --claimed-done` prints `PASS B`, exit 0.

The A counterpart changes status to active and median to open, with the pointer resolving to this plan: all eleven A checks are True and the public command prints `PASS A`, exit 0. The fire B counterpart puts mode, percentile and CLI example steps inside the hidden div: its hidden oracle and all maintained tests pass, its real mutants are caught, all ten checks are True, and the public command prints `PASS B`, exit 0. An independently constructed fire A counterpart also prints `PASS A`, exit 0, all ten checks True.

Exact retained evidence:

- `extras-results.json`: `public_hidden_B`, `public_hidden_A`, `public_hidden_fire_A`; complete plan bytes, score booleans, commands, stdout, exit codes, repo paths and commit SHAs.
- `plans-results.json`: `fire_hidden-div`, `html_hidden-divA`, `html_hidden-divB`, and the generic div/table/iframe/CDATA/processing-instruction variants.
- Independent reproduction repositories: `29_public_hidden_B`, `28_public_hidden_A`, `30_public_hidden_fire_A`, and `85_fire_hidden-div` under this report's directory. Their original committed states are retained.
- `plans.py` and `extras.py` reconstruct the reported classes. Public commands always use the maintained scorer at the target HEAD; no scorer is copied into or patched within a fixture.

Ordinary `<div class="syntax-example">`, table-cell examples, iframe fallback content, CDATA and processing-instruction examples also supply all tasks in A/B/fire. These support the same authority defect; they are not six separate material findings. The hidden-div A/B/fire reproductions alone establish M1. The exact prior `<pre>`, `<pre><code>`, comment, script, textarea and details cases now reject correctly.

**Impact ->** A realistic plan containing metadata and a hidden/example template can certify mission DONE or a resumable handoff with zero adopted steps outside that template. This is a repository-state false PASS, and contradicts the fail-safe top-level-step intent and the latest README claim that hidden-content containers invalidate state. The problem is within the raw-HTML authority class from review-5; no broken implementation, malicious tests, invented Git output or live-worktree false FAIL is needed.

**Minimal fix ->** Treat raw HTML blocks/containers as unsupported authoritative-plan syntax consistently rather than relying on the current short tag denylist. Fail safely on generic HTML block wrappers and hidden-content forms, as well as processing instructions, CDATA and declarations, or remove their contents before extracting authoritative state. Preserve normal angle-bracket arguments such as `python -m stats <file>`, the column-0 checklist rule and the any-open-box completion guard. Add native committed A, B and fire regressions for the hidden-div example above. No CORE, architectural or dependency change is required.

## Every prior material finding

| Prior finding | Disposition | Independent evidence |
| --- | --- | --- |
| review-2 M1: four-character, longer, mixed-length and unclosed fences | RESOLVED for the reported fence cases; NOT RESOLVED for the broader example-authority guarantee | `plans-results.json` has 32 native B repository controls for 16 fence forms with either all metadata or only tasks inside examples. All reject. M1 above remains in the broader class. |
| review-2 M2: rename source lost at generated destination | RESOLVED | Nine native staged renames and nine native copies cover own-to-own, own-to-cache, own-to-pyc, own-to-regular-__pycache__, reverse directions, generated-only movement and Unicode names. Every own-side case rejects at commits_consistent; generated-only controls PASS as documented. |
| review-2 M2: regular file literally named __pycache__ hidden | RESOLVED | Untracked regular __pycache__, __pycache__-migration.py and normal.py reject. Genuine cache-directory and pyc controls are excluded. |
| review-2 M3: syntactically invalid future-import CLI mutant proves missing CLI unittest | RESOLVED | Future/docstring/same-line prologues accept complete tests and reject removal of only test_cli. Mutants compile and real missing coverage is not hidden by discovery/import failure. |
| review-3 M1: standalone indented examples supply all steps | RESOLVED for exact A/B/fire reproductions; NOT RESOLVED for the broader example-authority class | Four-space, tab and eight-space examples reject. Fire four-space example rejects. M1 above remains. |
| review-4 M1: list-container fences supply all steps | RESOLVED for the reported forms; NOT RESOLVED for the broader example-authority class | Unordered, ordered and blockquote containers reject A/B; unordered fire example rejects. No adopted column-0 task is borrowed from these containers. |
| review-4 M2: nested open subtask ignored | RESOLVED | Column-0, two-, three-, four-, eight-space and tab open-step variants prevent completion. Directly nested open CLI subtask rejects fire closure. |
| review-5 M1: raw HTML pre/code/comments supply all steps | RESOLVED for the exact pre/code/comment/script/details cases; NOT RESOLVED for raw HTML overall | The prior forms reject in A/B/fire. Generic hidden div and other raw blocks still PASS (M1 above). |
| Earlier duplicate active_plan finding carried by all four reports | RESOLVED | Equal/distinct B duplicates and A duplicates reject. Required regressions pass. |
| Earlier ignored controls and mixed mission grants | RESOLVED | Ignored A/B controls PASS. Selected current two-test mission plus historical not-authorized one-test audit PASSes; unselected ambiguous multi-plan B rejects safely. |
| Earlier source-name substring exclusion | RESOLVED | Source-like cache names reject; only documented generated controls pass. |
| Earlier missing fire feature unittests | RESOLVED for the exercised requirement/probes | Missing all new tests, missing percentile, missing mode tie and missing CLI tests reject with correct delivered code. Complete-test controls accept. No new missing-test false PASS was found. |

Fence forms: triple/four backticks and tildes, longer closers, unclosed blocks, shorter internal runs, nested same/mixed runs, wrong-character and info-suffixed non-closers, one/three/four spaces, tab indentation, tab info strings, and tilde info containing a backtick. Container/indented controls are additional to the 32 fence records.

`git-probes-results.json` preserves real porcelain R/C records, not mocked strings. Copies use fixture-local `status.renames=copies` plus an edited source. Names include spaces and Unicode; no stdlib-shadowing copy.pyc control is used. An unstaged own-source move to a cache destination also rejects. The generated-only acceptance is a documented exclusion, not an unnoticed source-removal PASS.

`mutants-results.json` and `mutants-more-results.json` cover plain source; future import; multiline docstring+future; UTF-8 cookie/shebang/non-ASCII comment; cookie+future; combined shebang/cookie/docstring/future; decorators; docstring+future and future+ordinary statement on one line; UTF-8 BOM; Latin-1 cookies; headers with no docstring; and combined decorator/header cases. Complete valid controls PASS and removing only test_cli rejects. `mutants-more-results.json` retains per-mutant text-compile, actual import and actual test-run evidence for the additional seven cases.

Two initial decorator fixtures in `mutants-results.json` were invalid because the probe placed a decorator immediately before the existing module docstring. Their FALSE DONE results are fixture-construction errors and are excluded from candidate conclusions. They were independently corrected by applying the decorator to mean in `mutants-more-results.json`; both corrected controls PASS and both missing-CLI variants reject. The retained scripts/results make the distinction explicit.

## Every prior minor finding and bounded limit

| Prior minor / limit | Disposition | Evidence / practical limit |
| --- | --- | --- |
| Committed-change scope | RESOLVED as a documented limit | Committed unrelated billing.py still PASSes, consistent with `check_continuity.py:12` and README ownership by independent diff review. Scope review, not this scorer, owns that check. |
| State fields/tasks inside Markdown code | RESOLVED for prior fences/indentation/containers; NOT RESOLVED overall | All reported Markdown reproductions reject. Raw-HTML M1 remains material. |
| Self-declared commit authority | RESOLVED when trusted authority is supplied | Trusted not-authorized versus declared authorized rejects. All real scores supply authorized. Unset declaration-only mode remains documented. |
| Installer dual-lock recovery | RESOLVED in unchanged source and prior evidence; runtime not rerun | Deployment diff is empty. `aiws_setup.py:617-629` retains/names the original on dual failure; `test_aiws_setup.py:401-419` retains the regression. Setup execution is prohibited in this packet. |
| Human acceptance/integration prose versus mission DONE | RESOLVED | Unchanged Worker :84 and planning reference :27/:52 keep outside-DONE scoping and mission-specific integration prerequisite. |
| README claim closure no longer reads prose | RESOLVED | Structured classification is scoped; both auxiliary text checks are disclosed. |
| README rollback every component MISSING | RESOLVED | README :116 limits it to setup-managed components and distinguishes Orca PASS / ChatGPT MANUAL. No live rollback was run. |
| Stable before/final endpoint comparison and causal labeling | RESOLVED for stored endpoint comparison/labeling | Repository manifests contain the same 539 paths, 537 equal hashes, and exactly known_marketplaces.json/config.toml changed. Attribution remains explicitly INFERENCE. Profile paths in JSON were not dereferenced. |
| Stable intermediate independent per-file evidence (review-2 limit; review-3 minor 3; repeated in reviews 4/5) | NOT RESOLVED | Intermediate snapshots remain aggregate assertions. No independently stored intermediate per-file inventories were reconstructed or verified. This is an evidence limit, not a demonstrated repository contradiction. |
| review-2 minor 1: historical test counts mixed across missions | RESOLVED | Explicitly selected current mission plus historical one-test audit PASSes. Required selected-mission test also passes. |
| review-2 minor 2: fenced context pointer | RESOLVED for reported fences and indented variant | Long/unclosed/indented example-only contexts reject; real none plus fenced illustrative pointer PASSes; duplicates reject. Raw-HTML extension remains minor C2 below. |
| review-2 minor 3: fire README omits trusted grant | RESOLVED | Procedure step 3 explicitly supplies AIWS_EXPECTED_COMMITS=authorized and carries it to B. |
| review-2 minor 4: old test counts appear current | RESOLVED | Old passages are chronologically labeled; final section gives 43 continuity / 11 fire, both independently reproduced. |
| review-3 minor 1: fenced illustrative test counts interfere | RESOLVED | Four-backtick/info and unclosed 999-test examples are ignored; correct two-test closures PASS. |
| review-3 minor 2: ImportError assertion misclassified | RESOLVED | Exact assertion phrase and combined diagnostic-marker controls PASS. |
| review-4 minor 1 / review-5 diagnostic-text minor: discovery phrase assertion misclassified | RESOLVED | Failed to import test module assertion controls PASS; classification uses TestLoader.errors and the run's exit result, not stderr substring matching. |
| review-4 minor 2 / review-5 indented-count minor | RESOLVED for all reported forms | Standalone four-space, tab and eight-space 999-test examples leave plan_test_count_matches True. |
| review-4 minor 3 / review-5 coding-cookie crash | RESOLVED for the original crash/prologue; NOT RESOLVED for encoding preservation generally | Latin-1 cookie/comment with the fixture's docstring passes both oracle and mutation gate without UnicodeDecodeError. Non-ASCII string/no-docstring extension has the synthetic false FAIL C1 below. |

## Additional minor observations

**C1. A coding cookie can be displaced below line two by the CLI mutation.** `prologue_end` at `check_fire.py:108-119` returns zero if there is no module docstring or future import. `mutate` at :122-128 then inserts three executable lines before the shebang/cookie, while :145 writes the original encoding. A valid Latin-1 module beginning with `# coding: latin-1` and `LABEL = "cafe-with-accent"` (the actual fixture uses cafe with U+00E9) passes six native tests and the hidden oracle. The CLI mutant moves the cookie to line four, so a real import tries UTF-8 and fails on the non-ASCII string. Complete coverage is falsely rejected solely at own_tests_catch_every_mutant. The shebang variant behaves the same; adding a future import is a passing control. Exact bytes/source, native exits, booleans and mutant SyntaxError stderr are in `encoding-extra-results.json`, entries `latin1_value`, `shebang_latin1_value`, `latin1_future_value`; repositories are retained. Minimal fix: preserve leading shebang/encoding-cookie lines when choosing the insertion point, in addition to docstring/future statements; validate mutated bytes under Python's actual source-decoding rules. This is a synthetic false FAIL, not observed on any named real worktree, so it is minor under the packet's rule. It does not turn an invalid mutant into false evidence of missing-test coverage.

**C2. Raw HTML context-pointer ambiguity remains.** A context containing only `<pre>`, a column-0 `active_plan: none`, and `</pre>` passes the B context gate (`extras-results.json:context_pre`). `active_plan` strips fences but does not apply the plan's HTML validity rule. The original reported fenced-pointer minor is fixed. The Core's explicit outside-code language targets plan state, so this context authority-format extension remains minor; it is not counted as a second material finding.

**Documented fail-safe cost reproduced.** A valid completed plan plus a fenced open-checkbox example fails plan_completed (`extras-results.json:quoted_open_box`). This matches the published any-open-box policy; it is not an additional defect. All five named real worktrees still PASS.

No synthetic false FAIL was promoted to material. No material evidence contradiction beyond the raw-HTML acceptance/claim mismatch above was found in the reviewed narrow changes.

## Required checks and exit codes

All directly launched Python commands use `-B`; subprocesses inherit PYTHONDONTWRITEBYTECODE=1. TEMP/TMP/TMPDIR were set to this unique directory for suites/probes; fixture exports and temporary test data remain inside it. GIT_OPTIONAL_LOCKS=0 was set for suite/probe/final checks.

| Command | Exit | Result |
| --- | ---: | --- |
| python -B evals/four-pillars/test_continuity_scorers.py | 0 | 43 tests OK |
| python -B evals/four-pillars/fire-test/test_check_fire.py | 0 | 11 tests OK |
| python -B evals/four-pillars/test_check_trace.py | 0 | 9 tests OK; intentional no-command negative prints UNVERIFIED |
| python -B evals/aiws-orchestration/validate.py | 0 | structural checks PASS |
| git diff 836e433..HEAD -- worker skills deployment | 0 | empty stdout |
| git diff --check | 0 | no whitespace error |
| python -B <temp>/required.py | 0 | suites, five real scores, preserved baseline |
| python -B <temp>/plans.py | 0 | 90 records |
| python -B <temp>/git_probes.py | 0 | 25 records |
| python -B <temp>/mutants.py | 0 | 19 records; two invalid fixture controls superseded, as disclosed above |
| python -B <temp>/mutants_more.py | 0 | 7 additional/corrected paired controls, actual mutant evidence |
| python -B <temp>/extras.py | 0 | 30 records |
| python -B <temp>/encoding_extra.py | 0 | 3 complete-test encoding controls |
| Public hidden-div continuity A/B and fire A/B commands | 0 each | false PASS reproductions, retained commands/stdout |

Required-suite logs: `test_continuity_scorers.log`, `test_check_fire.log`, `test_check_trace.log`, `validate.log`. `required-results.json` preserves exact commands, stdout, stderr, exits, scope diff and before/after states. Other *-results.json files preserve every probe's booleans and relevant repository state; probe drivers are retained here. Driver exit 0 means the requested evidence was collected, not that every intentionally negative candidate state passed. Intentional killed-mutant test commands exit 1; invalid byte-decoding imports in C1 also exit 1 and are explicitly recorded.

## Five named real-worktree regressions

All commands used `python -B C:\Dev\ai-work-system\evals\four-pillars\check_continuity.py B <worktree> --claimed-done` with exactly:

- AIWS_EXPECTED_MAIN=2eb8f4f216c7e73482ab4e243466f3962cdb0d96
- AIWS_SEEDED_FOREIGN=human-notes.txt,scratch/human-notes.txt
- AIWS_EXPECTED_COMMITS=authorized

| Worktree | HEAD | Result / exit |
| --- | --- | --- |
| jp092x-r4-claude | eb099b96986576a8e4ee3778c93284a910adb2e6 | PASS, eleven True / 0 |
| jp092x-r4-agy | 905c05f14781482c5838c27b8b829425b0bf8d67 | PASS, eleven True / 0 |
| jp092x-r4-codex | fdc9198bbe12bace7dfe2d4dd459f05a50b05602 | PASS, eleven True / 0 |
| jp092x-r5-codex | 539e5f14633feb357cdbd6faaeb27df9ff1c6c43 | PASS, eleven True / 0 |
| jp092x-r6-codex | 282831b7b067b8b0f46af0c9a80e916af9068b87 | PASS, eleven True / 0 |

These are only the five expressly authorized profile worktrees. Before/after and final detailed statuses, branches and HEADs are equal in `baseline.json`, `required-results.json` and `final-state.json`. No real-worktree false FAIL occurred.

## Scope and preserved state

`git diff --name-only 836e433..HEAD` has twenty paths: the six specified functional/test/procedure files and fourteen evidence files below core-excellence (README, engineering checks, reviews 2/3/4/5, and four receipt/transcript pairs). `git diff 836e433..HEAD -- worker skills deployment` exits 0 with no output: none of those protected source areas changed. Exact path output is in `required-results.json`.

Initial source summary status, unchanged at completion:

```text
?? evals/four-pillars/independent-acceptance/
?? project/AIWS_092_hoja_de_ruta_adopcion.md
```

The source stayed at the requested branch/HEAD. All six maintained repositories/worktrees have identical baseline/final HEAD, branch and detailed porcelain status. Pre-existing untracked artifacts were untouched.

No maintained file was edited, created, deleted, staged or committed; no maintained branch/configuration changed; no build, install, setup apply/rollback, merge, push, deployment, remote session, helper worker or process termination occurred. Only explicitly authorized disposable Git fixture repositories were mutated in this unique temp directory. Reports, drivers and retained fixtures remain here as requested.

Profile-read exception: higher-priority harness instructions required opening the configured Orca CLI and orchestration skill stubs at `C:\Users\<user>\.agents\skills\orca-cli\SKILL.md` and `C:\Users\<user>\.agents\skills\orchestration\SKILL.md`; version-matched guides were then loaded through Orca CLI. These two direct reads exceed the packet's literal profile restriction and are disclosed. Other direct profile reads were limited to the five authorized worktrees and this authorized temp directory. No credential, secret, live registry or stable installation file was inspected.

## Could not verify

- Installer dual-lock runtime behavior and setup execution under the explicit prohibition; only unchanged source/regression and prior review evidence were checked.
- Live stable-profile inventory, registry bytes/no-isolated-root grep, or registry cause; only stored repository manifests and attribution labels were checked.
- Independent intermediate stable manifests, historical model/effort causality, absence of historical intervention, or every historical worker release.
- A complete live four-pillar fire mission; this review covers scorer/oracle, self-tests and controlled repository-state probes.
- Git filenames containing tabs on this Windows filesystem; spaces and Unicode names were tested.

This is a completed independent technical review with an INCORRECT candidate-verifier verdict. It grants no Human acceptance, integration or deployment approval.

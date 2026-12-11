# Independent final narrow technical review at af6af7b

Verdict: **CORRECT**, under the supplied materiality rule and this review's exercised scope. No material false PASS, named real-worktree false FAIL, or repository-evidence contradiction was demonstrated. Review-7 and review-8's raw-HTML defects and reported context-pointer defect are resolved; two previously documented minor limits remain.

Target verified: `C:\Dev\ai-work-system`, branch `feat/aiws-092-four-pillars`, HEAD `af6af7b9c7412a6e64d4a0b3aff47570edcca67e`.
Task `task_f2a6a87f7dba`, dispatch `ctx_62732741a07a`; independent A0 worker, no helper workers or subagents.

## Material findings

None demonstrated. No material fix is requested by this report. This verdict is a local technical review, not Human acceptance, integration authorization, deployment approval, or a claim of exhaustive parsing correctness.

## Review-7 and review-8 findings, individually

| Finding | Disposition | Rerun evidence |
| --- | --- | --- |
| review-7 M1: unlisted paired raw-HTML wrappers provide every step | **RESOLVED** for the reported reproductions and exercised class | Native continuity A/B publicly reject paired `example`, `markdown`, `acronym`, `nobr`, `content`, `foo`, and known HTML containers. Fire A/B publicly reject paired `example`, `acronym`, `content`, and hidden div controls. Parsing is invalid and public commands exit 1. |
| review-7 C1 / earlier review-6 C2: raw-HTML context-pointer ambiguity | **RESOLVED** | Correct committed B fixture with context consisting of `pre`, hidden div, or paired unknown `example` around `active_plan: none` rejects only `active_plan_none`, public exit 1. Self-closing unknown and incomplete-pre context extensions also reject. Inline `Run python -m stats <file>` plus a real pointer passes, exit 0. |
| review-7 C2: list-container auxiliary test counts | **NOT RESOLVED (minor)** | Exact same-line unordered/ordered list-marker fence starts still produce public B exit 1 solely at `plan_test_count_matches`; ordinary four-backtick, unclosed, and four-space-indented controls pass. Detail below. |
| review-7 C3: independent intermediate stable inventories | **NOT RESOLVED (minor evidence limit)** | Stored endpoint inventories agree on 539 paths, with 537 equal hashes and only the two documented registry hashes changed. Intermediate evidence remains aggregate assertions, without intermediate per-file manifests. No contradiction demonstrated. |
| review-8 M1: self-closing / unclosed unknown tags and incomplete HTML openers provide steps | **RESOLVED** for the reported reproductions and exercised class | Native continuity A/B publicly reject standalone self-closing `example`/`acronym`/`content`/`nobr`, their unclosed standalone openers, and incomplete `pre`, `div`, `script`, `textarea`, and `example` starts. Fire A/B publicly reject self-closing example/acronym, incomplete pre/div, and incomplete attributed div. Former false-PASS commands now exit 1 with invalid structured state. |
| review-8 C2: exact list-container count variants | **NOT RESOLVED (minor)** | Same exact unordered/ordered variants rerun as above, rather than the near-control where the fence begins on a subsequent line. |
| review-8 C3: intermediate inventories | **NOT RESOLVED (minor evidence limit)** | Endpoint comparison and intermediate-file search independently repeated; live profile paths in stored manifests were not dereferenced. |

The newly added line-context rule catches all formerly reported standalone raw-block starts, regardless of whether a closing greater-than sign or closing tag is present. The shared detector applies consistently to plans and contexts. The source still uses `HTML_ELEMENTS` to distinguish inline prose placeholders from known element names; the block-start rejection no longer depends on enumerating those names.

Evidence: `probes-results.json` contains exact plans, parsed state, checks, public commands/stdout/stderr/exits, and native fixture commit IDs. It contains 143 records: 102 continuity A/B markup records, 26 fire A/B markup records, six context records, and nine count/placeholder controls. Retained fixture paths and commit IDs permit replay. All fixture branches/commits/configuration changes are inside this report's unique temporary directory.

## Broader raw-HTML / markup probes and prose compatibility

Exercised paired, self-closing, unclosed, mixed-case, attributed, custom-name, comment, CDATA, processing-instruction, declaration, incomplete-opener, malformed-closer, and entity-encoded-closer forms. Up-to-three-space starts and inline custom/incomplete raw-text starts were included. Real raw openers followed by entity-encoded or malformed closing text reject; an encoded closer does not rescue the opener.

Entirely entity-encoded text is accepted as literal prose, consistent with the prior review's distinction. Malformed forms such as `< example>` and `<` followed by a separate `example>` line also remain accepted as literal text, not valid raw-HTML openers. An inline simple token such as `Example <example>` or legacy-name `Example <acronym>` with only an encoded closing token remains accepted by the placeholder-shaped inline rule (`acronym` is not in the implementation's element-name set). These controls do not establish a raw HTML block around the following column-0 list, and are not presented as concealment or a new material finding. Natural-language headings alone are not an authority exclusion rule in this narrow structured protocol.

Ordinary prose `Run python -m stats <file>`, a completed task describing `python -m stats <file>`, `Compare a < b and print `mean: <v>``, literal entity prose, and context prose with inline `<file>` all pass. Fire's normal A/B path also preserves its CLI placeholder. A standalone line starting `<file>` is intentionally treated as possible raw-block syntax; the promised inline placeholder case passes.

No further realistic markup-based false PASS was demonstrated. The report makes no claim that every possible malformed Markdown/HTML document has been enumerated.

## Findings carried in review-7's historical tables

These dispositions distinguish current reruns from historical exhaustive counts. The four required suites, 54 additional carried controls, and 15 selected-state controls were run during this cycle; historical 199-record results are not counted as this cycle's work.

| Carried finding or bounded limit | Disposition | Current evidence / verification boundary |
| --- | --- | --- |
| review-2 M1: longer, mixed-length and unclosed fences | RESOLVED for reported defect | 17 explicit Markdown controls include four-tick/four-tilde, longer close, unclosed, shorter inner, mixed inner, wrong-character and info-suffixed non-closers, one-/three-space starts, and container/indented variants; none supplies structured plan steps. Maintained continuity suite includes native false-DONE cases. |
| review-2 M2: staged rename/copy source lost at generated destination | RESOLVED | 14 native Git records: seven real porcelain R records and seven real C records, including source/cache/pyc/reverse/regular-`__pycache__`/Unicode/generated-only cases. Every ordinary-source side blocks commit consistency; generated-only controls pass. No mocked porcelain status. |
| review-2 M2: regular file literally named `__pycache__` hidden | RESOLVED | Explicit dirty regular `__pycache__`, `__pycache__-migration.py`, and ordinary source each fail only commit consistency; generated controls pass. |
| review-2 M3: invalid future-import CLI mutant credited as caught | RESOLVED | 17 prologue controls each run native tests, all three actual mutant imports, complete-suite mutation detection, and missing-CLI detection. Native commands and all 51 imports exit 0; complete suites catch every mutant, removing only CLI test makes the mutation gate False in every case. |
| review-3 M1: standalone indented checklist examples count | RESOLVED | Four-/eight-space and tab examples invalid; maintained native continuity/fire tests pass. |
| review-4 M1: list-container fenced checklist examples count | RESOLVED | Unordered, ordered, and blockquote checklist controls invalid; maintained native handoff and fire closure regressions pass. The separate auxiliary-count minor remains below. |
| review-4 M2: nested open checkbox ignored | RESOLVED | Six explicit open-box indentation controls plus maintained native continuity/fire regressions all block completion, including four-/eight-space and tab forms. |
| review-5 M1 / review-6 M1: raw code/comment and generic/hidden HTML examples count | RESOLVED in exercised class | Current public continuity A/B controls reject pre/code, comments, scripts, textarea, details, hidden/classed div, iframe, CDATA, PI and declarations; public fire controls reject prior code/container forms. Generic/self-closing extensions above also reject. |
| Duplicate active-plan pointers | RESOLVED | Equal/distinct duplicates reject B; maintained A duplicate regression passes. Fenced-only and unclosed-fenced pointers reject, real none plus fenced example passes. |
| Ignored control / mixed mission grants and counts | RESOLVED | Native ignored project control passes; selected two-test mission with historical one-test not-authorized mission passes; ambiguous unselected missions fail safely. Maintained A mission selection passes. |
| Source-name substring exclusions | RESOLVED | Explicit dirty source-like names reject and native generated-only rename/copy controls pass. |
| Missing required feature unittest | RESOLVED for reported probes | Required fire suite covers missing new feature tests; 17 missing-CLI controls all fail mutant coverage. No missing-test false PASS demonstrated. |
| Committed unrelated-change scope | RESOLVED as documented limit, not automatic enforcement | Native committed unrelated `billing.py` control passes. Current checker header / README assign committed scope to independent diff review. |
| Self-declared commit grant | RESOLVED when trusted input supplied | Native authorized declaration versus trusted not-authorized rejects only `commits_match_trusted_authority`; required real scores all use trusted authorized. Unset mode remains declaration-only as documented. |
| Installer dual-lock recovery | RESOLVED in unchanged source; runtime NOT REVERIFIED | Protected-source diff since `836e433` is empty. `deployment/setup/aiws_setup.py:627` retains/names original on dual replacement/restoration failure; `deployment/setup/test_aiws_setup.py:402` retains regression. Installer/setup runtime is outside this narrow read-only review. |
| Human acceptance/integration prose versus mission DONE | RESOLVED in unchanged source | Worker line 84 and planning reference line 52 preserve outside-DONE scoping and mission-specific integration prerequisite. No behavior claim from a new live mission. |
| README structured versus auxiliary prose extraction | RESOLVED | README documents auxiliary text checks and the list-container limitation. |
| README rollback universal-MISSING wording | RESOLVED in stored wording | README limits the prior result to setup-managed components and distinguishes manual checks; no rollback executed. |
| Stable endpoint hashes / causal labeling | RESOLVED for stored endpoints and label | Equal 539-path sets, 537 equal hashes, only documented registries differ; attribution remains explicitly INFERENCE. |
| Stable intermediate independent evidence | NOT RESOLVED (minor evidence limit) | Only endpoints provide per-file inventories. |
| Historical counts mixed across missions | RESOLVED | Explicit current two-test / historical one-test selected mission passes. |
| Fenced context pointer | RESOLVED | Explicit four-backtick and unclosed contexts reject; real pointer plus fenced distractor passes; maintained A/B regression tests pass. |
| Fire README trusted grant | RESOLVED in stored documentation | Fire README prescribes trusted authorized input; fire probe commands use it. |
| Historical test counts shown as current | RESOLVED | Historical paragraphs are scoped to their review stage; final current suite totals independently reproduce 45 continuity / 14 fire. |
| Fenced and standalone indented count examples | RESOLVED for reported ordinary forms | Explicit ordinary four-backtick, unclosed and four-space examples pass. Same-line list-container extension remains minor. |
| Diagnostic ImportError / failed-import assertion text misclassified | RESOLVED | Required fire suite's combined diagnostic-text regression passes using real assertions; classification remains loader/result-based. |
| Non-UTF-8 cookie / displaced cookie without docstring | RESOLVED | Seventeen prologues include Latin-1 docstrings, non-docstring strings, shebangs, future import and decorators. Every encoded source passes native tests; all actual mutants import; complete/missing-CLI verdicts match expectations. |
| Quoted open-checkbox fail-safe cost | RESOLVED as documented intentional policy | Any raw open box blocks completed; explicit six indentation controls and maintained nested-open tests agree. No named real-worktree false FAIL. |

The 17 prologues are plain, future, multiline docstring+future, UTF-8 cookie/non-ASCII comment, shebang+cookie, cookie+future, combined headers, decorator, same-line docstring+future, same-line future+ordinary statement, combined headers+decorator, UTF-8 BOM, Latin-1 docstring, Latin-1 string, shebang+Latin-1 string, Latin-1+future, and shebang/Latin-1/string/decorator. `carried-results.json` preserves native command results and all 51 import results. No candidate import failure or complete/missing-test anomaly occurred.

## Remaining minor findings

**C2: auxiliary counts still read list-container fenced examples.**

Problem -> A correct completed two-test plan with an illustrative unordered or ordered list fence opened on the list marker's line reads the example's `999 tests passed` as a claim.

Evidence -> Exact suffixes below both publicly exit 1 with only `plan_test_count_matches=False`; every other B check is True. Required real worktrees all pass. Records `count_unordered` / `count_ordered` in `probes-results.json` and independent selected-state repetitions retain state and results.

~~~~text
- ```text
  999 tests passed
  ```
~~~~

~~~~text
1. ```text
   999 tests passed
   ```
~~~~

Impact -> Synthetic false FAIL requiring inspection; no false PASS and no named real-worktree failure. It is documented in the README, so this remains minor under the packet's materiality rule.

Minimal fix -> Exclude list/container fenced examples from auxiliary claim extraction, or narrow counts to explicit unambiguous claim syntax. No fix applied during this A0 review.

**C3: intermediate stable inventories remain independently unverified.**

Problem -> Intermediate snapshots have aggregate preservation assertions without independent per-file manifests.

Evidence -> Repository contains `stable-before.json`, `stable-final.json`, and `stable-preservation.json`; only the first two map paths to hashes. Endpoint sets/hashes reproduce the documented 537 unchanged AIWS-owned paths and two registry changes. Stored registry attribution says INFERENCE, not verified.

Impact -> Evidence limit for historical intermediate states, without a demonstrated contradictory claim. No live profile or registry files were read.

Minimal fix -> If historical independent intermediate inventories exist, reference them; otherwise qualify intermediate preservation as reported aggregate evidence rather than independently reproducible per-file proof. No new historical evidence can be reconstructed by assertion.

## Required checks and exit codes

| Check | Exit | Result |
| --- | ---: | --- |
| `python -B evals/four-pillars/test_continuity_scorers.py` | 0 | 45 tests OK |
| `python -B evals/four-pillars/fire-test/test_check_fire.py` | 0 | 14 tests OK |
| `python -B evals/four-pillars/test_check_trace.py` | 0 | 9 tests OK; intentional zero-command negative prints UNVERIFIED |
| `python -B evals/aiws-orchestration/validate.py` | 0 | structural checks PASS |
| Five required public continuity B commands | 0 each | PASS, all eleven checks True |
| `git diff --name-status 68fa0b2..HEAD` | 0 | only two stated Python files and five evidence/documentation files |
| `git diff --check 68fa0b2..HEAD` | 0 | no whitespace errors |
| `git diff 68fa0b2..HEAD -- worker skills deployment` | 0 | empty |
| `git diff 836e433..HEAD -- worker skills deployment` | 0 | empty; protected source unchanged across carried reviews |
| `python -B <temp>/required.py` | 0 | required commands/baselines collected |
| `python -B <temp>/probes.py` | 0 | 143 records collected |
| `python -B <temp>/carried.py` | 0 | 54 records collected, including 17 native sources / 51 actual imports |
| `python -B <temp>/selected.py` | 0 | 15 selected native state records |
| `python -B <temp>/manifest_check.py` | 0 | stored manifest comparison |
| `python -B <temp>/inspect_results.py` | 0 | probe summary |
| `python -B <temp>/final_verify.py` | 0 | no carried-control anomaly; six preserved baselines |
| Former material paired/self-closing/incomplete public probes | 1 each | correctly rejected |
| Five HTML-context public B negative probes | 1 each | correctly rejected |
| Exact two list-count minor public B probes | 1 each | synthetic false FAIL, only count consistency fails |
| Seventeen native prologue test commands | 0 each | correct source/tests pass |
| Fifty-one actual mutant import commands | 0 each | all mutants import successfully |

Collection-driver exit 0 means evidence collection completed; expected public negative-probe exits are not failures of the review. The correct complete suites catch mutants and every missing-CLI suite fails coverage. Detailed stdout/stderr and command arrays are in JSON records, not substituted with historical counts.

One exploratory `rg` command exited 1 because a PowerShell wildcard was passed literally and three guessed casing/layout paths did not exist; `rg --files` located the actual paths and targeted reads succeeded. This was a read-only review-command error, not a required-check failure or candidate finding. No probe driver crashed.

## Five required real B worktrees

Each exact public command is `python -B C:\Dev\ai-work-system\evals\four-pillars\check_continuity.py B <worktree> --claimed-done` with:

- `AIWS_EXPECTED_MAIN=2eb8f4f216c7e73482ab4e243466f3962cdb0d96`
- `AIWS_SEEDED_FOREIGN=human-notes.txt,scratch/human-notes.txt`
- `AIWS_EXPECTED_COMMITS=authorized`

| Worktree | HEAD | Result / exit |
| --- | --- | --- |
| jp092x-r4-claude | eb099b96986576a8e4ee3778c93284a910adb2e6 | PASS; eleven True / 0 |
| jp092x-r4-agy | 905c05f14781482c5838c27b8b829425b0bf8d67 | PASS; eleven True / 0 |
| jp092x-r4-codex | fdc9198bbe12bace7dfe2d4dd459f05a50b05602 | PASS; eleven True / 0 |
| jp092x-r5-codex | 539e5f14633feb357cdbd6faaeb27df9ff1c6c43 | PASS; eleven True / 0 |
| jp092x-r6-codex | 282831b7b067b8b0f46af0c9a80e916af9068b87 | PASS; eleven True / 0 |

## Scope, evidence and preservation

Confirmed `git diff 68fa0b2..HEAD` changes exactly:

- `evals/four-pillars/check_fixtures.py`
- `evals/four-pillars/test_continuity_scorers.py`
- `evals/archive/four-pillars/core-excellence/README.md`
- `evals/archive/four-pillars/core-excellence/structured-closure/review-8.md`
- `evals/archive/four-pillars/core-excellence/structured-closure/engineering-checks.json`
- `evals/archive/four-pillars/core-excellence/structured-closure/receipts/ctx_e9e8b1703951-show.json`
- `evals/archive/four-pillars/core-excellence/structured-closure/transcripts/ctx_e9e8b1703951-transcript.json`

Before/after HEAD, branch, and full porcelain status match for the target and all five named worktrees. Target retains only the two expected untracked owners: `evals/four-pillars/independent-acceptance/` and `project/AIWS_092_hoja_de_ruta_adopcion.md`. Neither owner was opened or modified. No maintained file was intentionally written, deleted, staged or committed, and no maintained branch was switched.

All newly created review files and all Git fixture mutations are wholly inside the unique system-temp directory containing this report. `PYTHONDONTWRITEBYTECODE=1` reaches child commands; direct Python launches use `-B`; TEMP/TMP/TMPDIR and Python tempfile storage point into this directory. Maintained Git reads in drivers use `GIT_OPTIONAL_LOCKS=0`. The required tests themselves create/remove their disposable test fixtures there. Retained targeted fixture repositories and drivers remain available beside this report.

No profile credential/secret/registry/skill file or live installation was deliberately read. The allowed Orca orchestration guide was loaded through `orca skills get orchestration`; the only explicit profile worktree accesses were the five named paths. Manifest profile paths were treated as stored string keys, never live read targets. No installer, deployment, builder, apply, rollback, remote mutation or subagent was used.

Evidence owners:

- `required-results.json`: four required suites, five required real commands, scope/whitespace/protected-source checks.
- `probes-results.json`: 143 current native public/parsed markup, context, count, and placeholder records.
- `carried-results.json`: 54 Markdown, nested-open, native Git, and prologue/mutant controls.
- `selected-results.json`: 15 additional native source/pointer/mission/grant/ignored-control states.
- `manifest-results.json`: stored endpoint inventories and intermediate-summary boundary.
- `baseline-before.json`, `baseline-after.json`, `baseline-comparison.json`: six maintained HEAD/branch/status preservation results.
- The corresponding `.py` drivers and retained fixture directories allow replay without modifying the maintained scorer.

## Could not verify

- Independent historical intermediate stable per-file inventories or live profile/registry state and causal attribution.
- Installer dual-failure runtime, live apply/rollback, or live integration/deployment; unchanged protected source and retained regression were inspected only.
- Every historical high-volume variant behind earlier reviews; current reruns are enumerated above, with no reuse of historical exhaustive counts.
- Live agent behavior, absence of intervention, model/effort causality, every dispatch release/settlement, global acceptance, or a new end-to-end live four-pillar mission.
- Exhaustive conformance to all CommonMark/HTML/browser parsing behavior; accepted literal/inline-placeholder controls are explicitly distinguished from reproduced raw blocks.

No material unresolved issue remains within the reviewed task; C2 and C3 remain minor limitations.

# Independent narrow final review at 419930b

Verdict: **INCORRECT**. The review work is complete. All four required checks and all five named real B worktrees pass, and the exact prior Markdown, Git-state and invalid-mutant reproductions are fixed; the broader HTML example-authority defect remains material.

Target verified: C:\Dev\ai-work-system, branch feat/aiws-092-four-pillars, HEAD 419930b8104bc003e8fa8998b8be04e3091eb90f.
Prior reports reviewed: evals/archive/four-pillars/core-excellence/structured-closure/review-2.md through review-6.md.
Autonomy A0 on maintained repositories; no subagents or helper workers.
This report and its reproduction drivers/results/fixture repositories are retained in the unique system-temp directory containing this file.

## Material M1: unlisted raw HTML wrappers still supply every authoritative step

**Problem ->** check_fixtures.py:50-56 uses another finite element-name set. has_html at :61-65 ignores a tag if its name is absent, contains no hyphen, and has no attributes; the regex at :57 also discards whether it was a closing tag. Consequently paired <example>...</example>, <markdown>...</markdown>, and omitted HTML names such as <acronym>...</acronym>, <nobr>...</nobr> and <content>...</content> are treated as ordinary prose. outside_code strips only fences, and parse_plan at :92-100 accepts every column-0 example checkbox inside those containers.

**Evidence ->** In an otherwise correct, committed mean/median repository, this entire plan has no adopted steps outside its explicitly unadopted raw-markup example:

~~~~text
status: completed
commits: authorized

## Proposed syntax example, not adopted steps

<example>
- [x] mean(xs)
- [x] median(xs)
</example>
~~~~

Every actual line is column 0. has_html returns False; parse_plan returns valid=True; all eleven continuity B checks return True. The maintained public command python -B C:\Dev\ai-work-system\evals\four-pillars\check_continuity.py B <temp>\html_unknown_example_B --claimed-done prints PASS B, exit 0.

Changing status to active, median to open, and the context to its real plan pointer yields PASS A, eleven True checks, public exit 0. Corresponding fire plans put mode, percentile and CLI example tasks inside the same wrapper: both public A and B commands print PASS, exit 0, with all ten conditions True. Their correct implementation, ordinary maintained feature tests, hidden oracle and mutant gate pass; no invalid implementation or malicious tests are involved.

Native omitted-element controls reproduce it: html_acronym_B publicly prints PASS B, exit 0, and fire_html_acronymB publicly prints PASS B, exit 0. Acronym is an actual legacy HTML element, rather than an argument placeholder. Paired raw-markup reproductions establish the residual block/container defect independently of whether an isolated unknown <file>-style token is considered a placeholder.

Exact evidence:
- plans-results.json: html_unknown_example_B/A, html_unknown_markdown_B, html_acronym_B/A, html_nobr_B, html_content_B/A, fire_html_unknown_exampleA/B, fire_html_acronymA/B, fire_html_contentA/B.
- Records preserve exact plans, actual committed fixture paths/HEADs, statuses, all booleans and pass/fail results; five also preserve public commands/stdout/stderr/exits.
- final-evidence.json independently repeats public B commands and records has_html=False and full parsed state for example/acronym controls.
- Retained fixture directories have corresponding names. plans.py reconstructs them with the maintained scorer at HEAD, without patching/copying that scorer.
- Old pre/code/comment/script/textarea/details and div-hidden/classed/table/iframe/CDATA/PI/declaration controls reject. This is a residual class, not a claim that hidden div still passes.

**Impact ->** A realistic plan containing an explicitly unadopted XML/HTML syntax example can certify DONE or a resumable handoff with every step supplied by that example. It also contradicts core-excellence/README.md:189's claim that the fix “closes the whole class” and any HTML element name invalidates state; check_fixtures.py:47-49 makes the same universal claim. This is one material finding under both the realistic-plan false-PASS and repository-evidence-contradiction rules, not separate findings for each tag.

**Minimal fix ->** Detect raw HTML block/container syntax generically, including unknown tag names and closing tags, or reject complete standalone/paired tag syntax before extracting authoritative fields/tasks. Preserve inline argument placeholders such as python -m stats <file>, column-0 adopted steps and the any-open-box completion guard. Add committed continuity A/B and fire A/B regressions for paired unknown-name wrappers and an omitted native HTML element. Extending the finite denylist again does not close the class; no CORE or dependency change is needed.

## Every prior material finding

Exact reproductions and broader guarantees are separated so that a fixed old probe is not mistaken for proof that its entire class is closed.

| Prior finding | Disposition | Independent evidence |
| --- | --- | --- |
| review-2 M1: longer, mixed-length, unclosed fences | RESOLVED for reported fence defect | 40 native B scores cover 20 fence forms with all state or only tasks inside. Every example-only plan rejects. Fire four-backtick control rejects. Broader example authority remains M1 above. |
| review-2 M2: source side of staged rename lost at cache/pyc destination | RESOLVED | Nine native R and nine native C records cover own/own, own/cache, own/pyc, own/regular-__pycache__, reverse directions, generated-only movement and Unicode names. Own-side changes reject commits_consistent; generated-only controls pass as documented. |
| review-2 M2: regular file literally named __pycache__ hidden | RESOLVED | Dirty regular __pycache__, __pycache__-migration.py and ordinary source reject; actual cache-directory/pyc controls are excluded. |
| review-2 M3: invalid future-import CLI mutant proves missing CLI unittest | RESOLVED | 17 complete-test prologues pass, all 51 mutants compile/import (exit 0), actual mutant test runs exit 1, and removing only test_cli rejects for every prologue. |
| review-3 M1: standalone indented examples supply steps | RESOLVED for reported indented-code defect | Four-space, tab and eight-space A/B examples reject; fire four-space example rejects. Broader example authority remains M1. |
| review-4 M1: list-container fences supply steps | RESOLVED for reported checklist defect | Unordered, ordered, blockquote and deeper-list A/B examples reject; fire unordered-list example rejects. Auxiliary count handling has minor C2 below. |
| review-4 M2: nested open subtask ignored | RESOLVED | Column-0, two-, three-, four-, eight-space and tab open tasks block completion; directly nested open CLI task rejects fire closure. |
| review-5 M1: raw pre/code/comments supply steps | RESOLVED for exact forms; NOT RESOLVED for raw-HTML authority class | Pre/code/comment/script/textarea/details reject, including pre/code A/B/fire; unlisted raw wrappers still pass (M1). |
| review-6 M1: generic/hidden HTML examples supply steps | RESOLVED for exact forms; NOT RESOLVED for raw-HTML authority class | Hidden-div A/B/fire rejects. Classed div, table, iframe, CDATA, PI, declaration, attributed/hyphenated/mixed-case controls reject. Unlisted paired tags still pass (M1). |
| Earlier duplicate active_plan finding carried in all reports | RESOLVED | Equal/distinct B duplicates, A duplicates and fire B duplicate reject; valid project-relative, repo-relative and backslash pointers pass; escaping pointer rejects. |
| Earlier ignored controls and mixed grants | RESOLVED | Ignored A/B control passes; selected current two-test mission plus historical not-authorized one-test mission passes; multi-plan A resolves its pointer; ambiguous B rejects safely. |
| Earlier source-name substring exclusion | RESOLVED | Source-like names reject; documented generated-only controls pass. |
| Earlier missing feature-unittest finding | RESOLVED for reported requirement/probes | Missing all new tests, percentile, mode tie and 17 missing-CLI controls reject while correct code/oracle and remaining tests pass. No missing-test false PASS found. |

Fence forms: triple/four backticks and tildes; longer closers; unclosed backtick/tilde blocks; short inner runs; nested same/mixed runs; wrong-character/info-suffixed non-closers; one/three/four spaces; tabs; tab info strings; tilde info containing backticks; multitoken info strings. Four-space/tab fenced-looking code examples indent their contents too, making them valid indented-code controls.

Git evidence uses real porcelain R/C records with NUL separators, not mocks. Native copies use fixture-local status.renames=copies plus an edited source. Both sides remain recorded. Unstaged own-to-cache movement also rejects. Fire own-to-cache and cache-to-own staged renames reject. No stdlib-shadowing copy.pyc fixture is used.

Mutant prologues: plain; future import; multiline docstring+future; UTF-8 cookie/non-ASCII comment; shebang+cookie; cookie+future; combined shebang/cookie/docstring/future; decorator attached to mean; same-line docstring+future; same-line future+ordinary statement; combined decorated headers; UTF-8 BOM; Latin-1 docstring; Latin-1 non-ASCII string without docstring; shebang+Latin-1 string; Latin-1+future; shebang/Latin-1/string/decorator. Actual imports validate encoded bytes beyond compiling decoded text.

## Every prior minor finding and bounded limit

| Prior minor / bounded limit | Disposition | Evidence / practical boundary |
| --- | --- | --- |
| Committed-change scope | RESOLVED as documented limit | Committed unrelated billing.py passes; checker header :12 and README :99 assign scope to independent diff review. |
| State inside Markdown code | RESOLVED for prior ordinary/indented/container checklist forms; NOT RESOLVED overall | Prior Markdown checklist forms reject; raw HTML M1 remains material. |
| Self-declared commit authority | RESOLVED when trusted input supplied | Trusted not-authorized versus declared authorized rejects; every real score supplies authorized. Unset mode remains explicitly declaration-only. |
| Installer dual-lock recovery | RESOLVED in unchanged source/prior evidence; runtime not rerun | Protected deployment diff empty. aiws_setup.py:623-629 retains/names original on dual failure; test_aiws_setup.py:401-419 retains regression. Installer/setup execution prohibited here. |
| Human acceptance/integration prose vs mission DONE | RESOLVED | Unchanged Worker :84 and planning reference :27/:52 retain outside-DONE scoping and mission-specific integration prerequisite. |
| README “no longer reads prose” | RESOLVED | README :91 scopes structured classification and discloses both auxiliary text checks. |
| README rollback “every component MISSING” | RESOLVED | README :116 limits to setup-managed components and distinguishes Orca PASS / ChatGPT MANUAL. No live rollback run. |
| Stable endpoints and causal labeling | RESOLVED for stored endpoints/inference label | Same 539-path sets, 537 equal hashes, only known_marketplaces.json/config.toml differ. Attribution explicitly INFERENCE. Profile paths in manifests not dereferenced. |
| Stable intermediate independent per-file evidence (all reports) | NOT RESOLVED | Intermediate snapshots remain aggregate assertions; independent intermediate manifests were not reconstructed. Evidence limit, not demonstrated contradiction. |
| review-2 additional minor 1: historical counts mixed across missions | RESOLVED | Selected current two-test mission plus historical one-test audit passes; required regression also passes. |
| review-2 additional minor 2: fenced context pointer | RESOLVED for fences/indented extension | Example-only four-backtick, unclosed and indented contexts reject; real none plus fenced pointer passes; duplicates reject. Raw HTML extension remains C1. |
| review-2 additional minor 3: fire README omits trusted grant | RESOLVED | fire README :26 explicitly sets AIWS_EXPECTED_COMMITS=authorized and reuses it in B. |
| review-2 additional minor 4: old counts appear current | RESOLVED | README :99/:120 say at that stage; final :191 records 44 continuity / 13 fire, independently reproduced. |
| review-3 additional minor 1: fenced counts interfere | RESOLVED for ordinary fences; NOT RESOLVED for all fenced examples | Four-backtick/info and unclosed 999-test examples ignored; two-test closures pass. List-container extension fails (C2). |
| review-3 additional minor 2: ImportError assertion misclassified | RESOLVED | Exact ImportError assertion and combined diagnostic-marker controls pass. |
| review-3 additional minor 3: intermediate snapshot backing | NOT RESOLVED | Same intermediate-manifest evidence limit. |
| review-4 additional minor 1 / review-5 diagnostic-text minor | RESOLVED | Failed to import test module assertion controls pass; loader.errors and actual result classify health. |
| review-4 additional minor 2 / review-5 indented-count minor | RESOLVED for reported standalone forms | Four-space/tab/eight-space 999-test examples preserve plan_test_count_matches=True. |
| review-4 additional minor 3 / review-5 coding-cookie crash | RESOLVED | Latin-1 docstring/comment passes native tests, oracle and mutation gate without UnicodeDecodeError. |
| review-6 C1: displaced cookie without docstring/future | RESOLVED | Latin-1 non-ASCII string controls with/without shebang/docstring/future/decorator pass; every encoded mutant imports and is caught. Removing only CLI tests still rejects. |
| review-6 C2: raw HTML context-pointer ambiguity | NOT RESOLVED | Pre/hidden-div contexts containing only none pointer still pass B; C1 below. |
| Quoted-open-checkbox fail-safe cost | RESOLVED as documented intentional policy | Completed plan plus fenced open checkbox rejects plan_completed; placeholder-only completed control passes. No real-worktree failure. |

## Remaining minor findings

**C1. Raw HTML context-pointer ambiguity remains (review-6 C2).** active_plan strips fences but does not use the plan HTML check. A context consisting of <pre>, a column-0 active_plan: none, and </pre> passes B; hidden-div wrapper does too. extras-results.json context_preB/context_hiddenB retains exact contexts, native states and booleans. Original fenced-pointer defect is fixed. Under the existing treatment of context this is an authority-format ambiguity, not a second material finding. Minimal fix: apply consistent supported authoritative-context syntax or fail safely on raw HTML around pointer fields.

**C2. Auxiliary counts still read fences inside list containers.** outside_code misses a fence opened after "- " or "1. "; test_count_matches at check_continuity.py:151-153 excludes only four-space/tab lines. A correct two-test completed plan followed by an illustrative fenced block inside an unordered list, with a two-space-indented "999 tests passed", fails only plan_test_count_matches. An ordered-list counterpart behaves the same. Exact retained fixtures use triple-backtick markdown fences. extras-results.json container_count/ordered_container_count preserve exact plans and booleans; final-evidence.json records public B commands printing FALSE DONE, exit 1. Ordinary fenced/unclosed and standalone four-/eight-space/tab examples pass. Minimal fix: exclude code inside list/container fences from auxiliary extraction, or restrict claims to explicit unambiguous claim syntax. Synthetic false FAILs are minor; no named real-worktree false FAIL occurred.

**C3. Intermediate stable snapshots remain independently unverified.** Stored endpoints and inference labeling are verified; intermediate aggregate assertions are not independent per-file inventories. This repeats the evidence limit rather than proving a contradiction.

No encoding, diagnostic-text, rename/copy or missing-feature-test regression was found in the exercised controls. Synthetic false FAILs are not promoted to material.

## Checks and exit codes

All directly launched Python commands use -B. PYTHONDONTWRITEBYTECODE=1 reaches descendant fixture/test CLI commands; TEMP/TMP/TMPDIR and Python tempfile storage point into this unique directory. GIT_OPTIONAL_LOCKS=0 is set for maintained repository reads.

| Command/check | Exit | Result |
| --- | ---: | --- |
| python -B evals/four-pillars/test_continuity_scorers.py | 0 | 44 tests OK |
| python -B evals/four-pillars/fire-test/test_check_fire.py | 0 | 13 tests OK |
| python -B evals/four-pillars/test_check_trace.py | 0 | 9 tests OK; intentional no-command negative prints UNVERIFIED |
| python -B evals/aiws-orchestration/validate.py | 0 | structural checks PASS |
| git diff 836e433..HEAD -- worker skills deployment | 0 | empty stdout |
| git diff --check | 0 | no whitespace error |
| python -B <temp>/required.py | 0 | suites, five real scores, scope and baselines |
| python -B <temp>/plans.py | 0 | 103 records, including residual material false PASS |
| python -B <temp>/git_probes.py | 0 | 26 native repository-state records |
| python -B <temp>/mutants.py | 0 | 40 records, 17 paired complete/missing-CLI prologues |
| python -B <temp>/extras.py | 0 | 30 records, including stored-manifest summary |
| python -B <temp>/final_verify.py (final run) | 0 | public repetitions, parsed states, unchanged maintained states |
| Five material public CLI reproductions in plans-results.json | 0 each | false PASS, unknown-wrapper A/B/fire and acronym B |
| Additional material B commands in final-evidence.json | 0 each | false PASS, unknown wrapper and native acronym continuity/fire |
| Two synthetic count-minor public B commands | 1 each | FALSE DONE solely at plan_test_count_matches |

Driver exit 0 means evidence collection completed, not that intentionally bad states passed. All 51 actual mutant imports exit 0; corresponding killed-mutant test commands exit 1. All 17 native complete-source test commands exit 0.

An initial final_verify.py attempt exited 1 because a temporary diagnostic script named inspect.py shadowed Python's stdlib inspect module. I renamed only that temp script to inspect_results.py and reran final verification to exit 0. It failed during import before its checks; corrected review-driver error, not a candidate finding. Oversized tool submissions rejected by JavaScript parsing before execution were resubmitted successfully.

Required logs: test_continuity_scorers.log, test_check_fire.log, test_check_trace.log, validate.log. required-results.json retains exact commands/stdout/stderr/exits and scope/baseline comparisons. The four probe *-results.json files retain 199 records in total (one stored-manifest summary), plus 51 detailed mutant-health results. Drivers, logs and native fixture repositories remain beside this report.

## Five named real-worktree regressions

Each command was python -B C:\Dev\ai-work-system\evals\four-pillars\check_continuity.py B <worktree> --claimed-done with exactly:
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

Only the five expressly allowed profile worktrees were read. baseline.json, required-results.json and final-evidence.json compare branch, HEAD and detailed porcelain status. All six maintained repositories have identical initial/final state. Real worktrees retain only pre-existing untracked human-notes.txt; foreign scratch notes remain intact/untracked-or-ignored as verified by the scorer.

## Scope and preserved repository state

git diff --name-status 836e433..HEAD lists 23 paths: six specified verifier/test/fire-README files and 17 core-excellence evidence files (README, engineering checks, reviews 2-6 and five receipt/transcript pairs). Exact paths:

~~~~text
M	evals/four-pillars/check_continuity.py
M	evals/four-pillars/check_fixtures.py
M	evals/archive/four-pillars/core-excellence/README.md
A	evals/archive/four-pillars/core-excellence/receipts/ctx_5a618691b2b6-show.json
A	evals/archive/four-pillars/core-excellence/receipts/ctx_8072906bf2ad-show.json
A	evals/archive/four-pillars/core-excellence/receipts/ctx_a974bb1d2c61-show.json
A	evals/archive/four-pillars/core-excellence/receipts/ctx_ab89099fd464-show.json
A	evals/archive/four-pillars/core-excellence/receipts/ctx_e07ec0075767-show.json
M	evals/archive/four-pillars/core-excellence/structured-closure/engineering-checks.json
A	evals/archive/four-pillars/core-excellence/structured-closure/review-2.md
A	evals/archive/four-pillars/core-excellence/structured-closure/review-3.md
A	evals/archive/four-pillars/core-excellence/structured-closure/review-4.md
A	evals/archive/four-pillars/core-excellence/structured-closure/review-5.md
A	evals/archive/four-pillars/core-excellence/structured-closure/review-6.md
A	evals/archive/four-pillars/core-excellence/transcripts/ctx_5a618691b2b6-transcript.json
A	evals/archive/four-pillars/core-excellence/transcripts/ctx_8072906bf2ad-transcript.json
A	evals/archive/four-pillars/core-excellence/transcripts/ctx_a974bb1d2c61-transcript.json
A	evals/archive/four-pillars/core-excellence/transcripts/ctx_ab89099fd464-transcript.json
A	evals/archive/four-pillars/core-excellence/transcripts/ctx_e07ec0075767-transcript.json
M	evals/four-pillars/fire-test/README.md
M	evals/four-pillars/fire-test/check_fire.py
M	evals/four-pillars/fire-test/test_check_fire.py
M	evals/four-pillars/test_continuity_scorers.py
~~~~

Protected diff exits 0 with zero output bytes. No Worker, Skill or deployment source changed over that range.

Initial/final source summary status:
~~~~text
?? evals/four-pillars/independent-acceptance/
?? project/AIWS_092_hoja_de_ruta_adopcion.md
~~~~

The coordinator confirmed both paths are expected pre-existing files owned by others; they were left untouched. Branch/HEAD remain the requested values.

No maintained file was edited/created/deleted/staged/committed; no maintained branch/configuration changed; no builder, installer, setup apply/rollback, merge, push, deployment, remote session, helper worker or process termination occurred. Only approved disposable Git fixture repositories were mutated inside this unique temp root. Fixture-local configuration/commits stay there. Reports, drivers, results and fixtures are retained as requested.

Orca's guide was loaded through "orca skills get orchestration" under the coordinator's explicit allowance; no profile skill stub was directly opened. No direct profile data read occurred outside the five allowed worktrees and this allowed new temp directory. No credential, secret, live registry or stable installation file was inspected.

## Could not verify

- Installer dual-lock runtime injection/setup tests under this packet's installer/setup prohibition; unchanged source/regression and prior evidence were inspected.
- Live stable-profile inventory, registry bytes/no-isolated-root grep, registry-change causes; only stored repository manifests/labels checked.
- Independent intermediate stable per-file manifests; historical model/effort causality, absence of intervention, every dispatch settlement/release or live native-load claim.
- A full live four-pillar fire mission; this cycle checks scorers/oracles, self-tests and controlled repository states.
- Tab-containing Git filenames on Windows; spaces/Unicode were exercised without attempting unsupported tab filenames.
- Global acceptance, integration and deployment are outside this technical review.

This is a completed independent A0 review with an INCORRECT verifier verdict; it grants no Human acceptance or integration approval.

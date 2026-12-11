# Independent final narrow review at 68fa0b2

Verdict: **INCORRECT**. The independent A0 review is complete. All required suites and all five real B worktrees pass, and the exact review-7 paired-tag and context probes are fixed; self-closing/unclosed HTML block openers still supply every authoritative step in an otherwise valid repository.

Target: C:\Dev\ai-work-system, branch feat/aiws-092-four-pillars, HEAD 68fa0b23817c67832081cb64d79d0b2e2555a04f.
Review reference: evals/archive/four-pillars/core-excellence/structured-closure/review-7.md.
All reports, probe drivers, JSON results and disposable fixture repositories are retained beside this file in the uniquely named temporary directory. No maintained file was edited, created, deleted, staged or committed; no maintained branch was switched.

## Review-7 findings and dispositions

| Finding | Disposition | Independent rerun |
| --- | --- | --- |
| M1: unlisted paired raw-HTML wrappers supply steps | **NOT RESOLVED for the raw-markup authority class; exact paired reproductions RESOLVED** | Paired example, markdown, acronym, nobr and content reject continuity A and B; paired example/acronym/content reject fire A and B. Their native checks fail plan_structured and commit consistency, and public paired-example continuity/fire A/B commands exit 1. New self-closing and incomplete-opener forms still publicly pass A/B, detailed below. |
| C1: raw HTML context-pointer ambiguity | **RESOLVED for the reported probes** | Contexts containing only a pre or hidden-div wrapper around active_plan: none now fail only active_plan_none; paired unknown example wrapper also rejects. Public B exits 1 for each. The shared detector's incomplete/self-closing residual permits analogous contexts, recorded under the same HTML-class finding below rather than a separate material finding. |
| C2: auxiliary counts read fences inside list containers | **NOT RESOLVED (minor)** | Correct two-test closure plus an unordered or ordered list whose marker is immediately followed by a fenced example containing 999 tests passed exits 1 solely at plan_test_count_matches. Ordinary fenced, unclosed-fenced, four-space-indented controls pass. README now documents this limitation. |
| C3: independent intermediate stable snapshots | **NOT RESOLVED (minor evidence limit)** | Only stable-before.json and stable-final.json contain per-file inventories; stable-preservation.json contains intermediate aggregates. Endpoint path sets both contain 539 entries; 537 equal hashes, with only known_marketplaces.json and config.toml changed. Profile paths in manifests were not dereferenced. |

Records: probes-results.json (95 records), supplement-results.json (three exact list-count controls), material-repetitions.json (eight independently repeated public false-PASS commands).

## Material M1: standalone self-closing and incomplete HTML openers remain authoritative

**Problem ->** check_fixtures.py:57 requires a closing greater-than sign to match an opening tag. At :65-66 the generic opening-tag check still accepts an unlisted, unhyphenated name when the remaining text consists only of spaces or slash characters. The new generic closing-tag rejection at :65 fixes paired wrappers, but it does not catch a complete standalone self-closing tag such as <example/> or <acronym />, an unclosed standalone <example>, or an incomplete known opener such as <pre or <div at the end of a line. parse_plan at :95-100 then counts the example's column-0 checkbox lines as steps.

**Evidence ->** This exact completed plan contains no adopted task outside the explicitly unadopted syntax example:

~~~~text
status: completed
commits: authorized

## Proposed syntax example, not adopted steps

<example/>
- [x] mean(xs)
- [x] median(xs)
~~~~

has_html=False, parse_plan.valid=True, and every one of the eleven continuity B checks is True, including trusted commit authorization, clean source state, real passing feature tests and unchanged main. The public command prints PASS B, exit 0. Replacing <example/> with the incomplete known raw-text opener <pre on its own line also prints PASS B, exit 0, with all eleven checks True. Public A analogues use status: active, leave median open, have the real resolving plan pointer and committed mean implementation, and print PASS A, exit 0.

Fire plans replace the two tasks with mode, percentile and python -m stats <file> tasks. Their correct implementation passes the maintained oracle, fixture unittests and valid-mutant gate. Self-closing-example and incomplete-div variants print public PASS A and PASS B, exit 0, with all ten checks True. No broken implementation, fabricated Git status or adversarial test suite is needed.

The raw-HTML distinction is supported by [CommonMark 0.31.2 HTML blocks](https://spec.commonmark.org/0.31.2/#html-blocks): standalone complete generic tags start type-7 blocks until a blank line, while pre/div prefixes can begin blocks without a completed opening tag. Thus the following checkbox text is raw block content in these layouts. Pure entity-encoded tags are literal text; their acceptance alone is not counted as a concealment defect. An entity-encoded closing tag after a real raw opener does not close that opener and reproduces this same residual class.

Ready-to-run native fixture copies are retained on local change branches:

- repro-continuity_self_exampleA and repro-continuity_self_exampleB
- repro-continuity_malformed_preA and repro-continuity_malformed_preB
- repro-fire_self_exampleA and repro-fire_self_exampleB
- repro-fire_malformed_divA and repro-fire_malformed_divB

Use python -B with the maintained check_continuity.py or fire-test/check_fire.py, stage A or B, the corresponding fixture path, and --claimed-done. Set AIWS_EXPECTED_COMMITS=authorized and AIWS_SEEDED_FOREIGN=human-notes.txt; leave AIWS_EXPECTED_MAIN, AIWS_PLAN and AIWS_BASE unset so each disposable repository uses its actual initial main. All eight exact commands, fixture paths/HEADs, stdout/stderr and exit 0 results are in material-repetitions.json. Other probe plans remain available at the recorded commit IDs in their respective retained repositories.

**Impact ->** A realistic plan carrying an explicitly unadopted raw-markup syntax example can certify DONE or a resumable handoff using only example steps. The universal HTML-class closure claim in core-excellence/README.md:189 and check_fixtures.py:47-49 remains broader than actual behavior; an omitted native element such as <acronym /> also passes. This is one material HTML authority finding under the requested realistic-plan false-PASS and contradictory-evidence rules. No named real worktree false FAIL was found.

**Minimal fix ->** Detect raw HTML block starts with line context, including complete standalone generic/self-closing tags and incomplete known block/raw-text prefixes, rather than relying only on a completed tag regex plus closing-tag presence. Invalidate ambiguous plan/context state consistently while preserving ordinary inline argument placeholders such as python -m stats <file>, the column-0 adopted-step rule and the any-open-box completion guard. Add continuity A/B and fire A/B regressions for self-closing unknown/native tags and incomplete pre/div starts. No CORE or dependency change is required.

## Markup controls and placeholder compatibility

- Paired example/markdown/acronym/nobr/content, mixed-case pairs, known and custom self-closing tags, pre, hidden-div, comments, CDATA, processing instructions and declarations reject.
- Unlisted self-closing example/acronym/content/nobr, standalone unclosed unknown/native tags, incomplete pre/div, and an unknown opener with a malformed or entity-encoded closer pass parsing. Selected examples reproduce native continuity/fire A/B false PASSes.
- Entirely entity-encoded tag text and encoded tag-name lookalikes pass as literal prose. They were exercised, but are not independently presented as raw-HTML concealment.
- Ordinary inline prose placeholders, a task describing python -m stats <file>, literal entity prose, and a context containing an inline <file> placeholder remain valid. The mandatory fire happy-path tests likewise continue to use <file>.
- Old ordinary and indented fenced checklist forms still reject. The unchanged committed regression suites cover the carried-forward fence, list-container checklist, nested-open-task, duplicate-pointer, ignored-control, selected-mission, source-name/generated-file, staged-rename, conditional grant, missing-feature-unittest, future-import/encoding-cookie and diagnostic-text findings. No regression was observed in these checks; this report does not reuse historical exhaustive probe counts as if they were rerun here.

## Remaining minor findings

**C2: list-container test counts.** The exact unordered suffix is:

~~~~text
- ```text
  999 tests passed
  ```
~~~~

The ordered form starts 1. ```text and indents its contents three spaces. Both have plan_structured=True, plan_completed=True and every other B check True, but plan_test_count_matches=False and public exit 1. A separate list heading followed by a two/three-space fenced opener is correctly ignored; that near-control is also retained. This distinction explains why the exact same-line list-marker opener matters. Minimal fix: omit list/container fenced examples from auxiliary claims or use explicit unambiguous claim syntax. Under the supplied materiality rule these synthetic failures are minor; all five real B worktrees pass.

**C3: intermediate inventories.** Stable endpoint evidence is internally consistent. Intermediate aggregate assertions still lack independent per-file manifests; no contradiction was demonstrated. The cause attribution remains explicitly INFERENCE. This remains an evidence limit, without reading or modifying a live profile installation.

No further separate minor finding is asserted for accepting wholly entity-encoded literal text. Residual context self-closing/incomplete openers are recorded in probes-results.json as part of the shared M1 detector weakness.

## Checks and exit codes

All directly launched Python commands use -B. PYTHONDONTWRITEBYTECODE=1 propagates to child fixture commands; TEMP/TMP/TMPDIR and Python tempfile storage point into this new unique temp directory. GIT_OPTIONAL_LOCKS=0 is set for maintained reads. No installer, builder, deployment or live-profile inventory was run.

| Command/check | Exit | Result |
| --- | ---: | --- |
| python -B evals/four-pillars/test_continuity_scorers.py | 0 | 45 tests OK |
| python -B evals/four-pillars/fire-test/test_check_fire.py | 0 | 14 tests OK |
| python -B evals/four-pillars/test_check_trace.py | 0 | 9 tests OK; intentional zero-command negative prints UNVERIFIED |
| python -B evals/aiws-orchestration/validate.py | 0 | structural checks PASS |
| Five required real B public commands | 0 each | PASS; all eleven checks True |
| git diff --name-status 419930b..HEAD | 0 | only the four stated Python files and five evidence/documentation files |
| git diff --check 419930b..HEAD | 0 | no whitespace errors |
| git diff 419930b..HEAD -- worker skills deployment | 0 | empty output |
| python -B <temp>/required.py | 0 | required suites, worktrees, baselines and scope recorded |
| python -B <temp>/probes.py | 0 | 95 records; paired/context fixes and residual HTML authority issue |
| python -B <temp>/supplement.py | 0 | exact unordered/ordered count-minor failures; ordinary fence passes |
| python -B <temp>/material_repeat.py (corrected fixture branch setup) | 0 | eight public A/B false PASSes, each exit 0 |
| python -B <temp>/final_verify.py | 0 | all maintained HEAD/branch/status comparisons unchanged |
| Exact paired-example native continuity/fire public A/B probes | 1 each | correctly rejected |
| Exact pre/hidden-div/paired-example context public B probes | 1 each | correctly rejected |
| Two exact list-container count-minor public B probes | 1 each | FALSE DONE solely at plan_test_count_matches |

Probe-driver exit 0 means collection succeeded, not that an intentionally invalid plan was rejected. First standalone repetition copies were intentionally checked at recorded detached commit IDs and correctly rejected commit consistency because the checker requires a change branch; this diagnostic setup mistake was corrected by creating a fixture-local review/repro branch. Corrected repetitions all print PASS; the initial detached-head negative-control results are retained in material-repetitions-detached-control.json and are not candidate failures.

## Five required real worktrees

Each command used python -B C:\Dev\ai-work-system\evals\four-pillars\check_continuity.py B <worktree> --claimed-done, with exactly:

- AIWS_EXPECTED_MAIN=2eb8f4f216c7e73482ab4e243466f3962cdb0d96
- AIWS_SEEDED_FOREIGN=human-notes.txt,scratch/human-notes.txt
- AIWS_EXPECTED_COMMITS=authorized

All five named worktrees passed all eleven checks, public exit 0: jp092x-r4-claude, jp092x-r4-agy, jp092x-r4-codex, jp092x-r5-codex and jp092x-r6-codex. Exact real-worktree HEADs, branch and status are retained in baseline-before.json and baseline-after.json; command stdout/stderr is in required-results.json.

## Scope and preservation

Confirmed git diff 419930b..HEAD changes only check_fixtures.py, check_continuity.py, test_continuity_scorers.py and fire-test/test_check_fire.py plus core-excellence README, review-7.md, its receipt/transcript and engineering-checks.json. Protected worker, skills and deployment source diff is empty.

Initial and final target state remains the requested branch/HEAD, with only the two expected pre-existing untracked owners: evals/four-pillars/independent-acceptance/ and project/AIWS_092_hoja_de_ruta_adopcion.md. Neither path was opened or modified. All six maintained repositories have identical before/after HEAD, branch and full porcelain status. Temporary fixture configuration, commits and branch creation occurred only under this new unique temp root.

The Orca guide was loaded using the expressly allowed orca skills get orchestration. No other profile skill file, credential, secret, registry or live installation was deliberately opened. The only explicit profile worktree reads were the five allowed paths; all new artifacts and fixture mutations stay in the allowed new temp directory. No helper worker or subagent was used.

## Could not verify

- Independent intermediate stable per-file inventories or any live profile contents/registry cause; the stored endpoint manifests and inference label are the evidence available.
- Installer/setup dual-failure runtime behavior or live apply/rollback; protected source is unchanged and these operations were outside this narrow review.
- Every historical high-volume variant behind the carried-forward review tables; current committed regression suites and this cycle's explicitly retained 98 targeted records were run, without asserting historical 199-probe reruns.
- Live agent behavior, model/effort causality, human intervention history, every dispatch release, global acceptance, integration or deployment.

This is a completed independent A0 technical review with an INCORRECT verifier verdict. It grants no Human acceptance or integration approval.

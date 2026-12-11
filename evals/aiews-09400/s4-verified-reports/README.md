# JP-AIEWS-09400 step 4 — verified reports: evidence

The evaluation's sharpest finding came from the bot that operates AIEWS daily: its largest source of error is the
hand-off, with "reports misattributed and a reconciliation declared that did not exist". A report was read as
evidence; nothing compared it with the repository. Step 4 adds that comparison and makes it the first move of every
review.

## The check: `aiews_report.py check`

Ships in the `aiews-continuity` plugin beside the memory CLI (`hooks/aiews_report.py`; the session-start text names
that folder). Standard library, read-only: Git queries, `gh pr view`, and only the test commands the orchestrator
passes.

| Claim (flag) | Compared with | FAIL when | REVIEW when |
|---|---|---|---|
| `--files` (worker_done `--files-modified`) | every path the range touched (`git diff --name-status` with renames, plus each commit's files; plus uncommitted files when checking the working copy); `./`, backslashes and, on Windows, case are normalized | a declared file was not touched | a changed file was not declared |
| `--commits` | `git rev-parse`, `git rev-list BASE..HEAD` | a commit does not exist, or is outside the range | |
| `--pushed` (with `--branch`) | `git ls-remote` | the remote branch is missing or not at HEAD | no branch given, or the remote cannot be read |
| `--clean` | `git status --porcelain` | anything uncommitted or untracked | |
| `--pr N` | `gh pr view N` | the PR is for another branch than `--branch`, or neither its head nor its merge commit is in HEAD | `gh` unavailable |
| `--test "CMD"` (from the orchestrator, never from the report) | runs it in the repository; on timeout the whole process tree it started is stopped | non-zero exit or timeout | |
| `--report FILE` (the prose, saved to a file by the orchestrator) | `git rev-parse` | the prose names a commit id (7-40 hex characters with a digit and a letter) that does not exist | |
| the same prose | the AIEWS guard log (step 1): events in the repository's folder since the work began (`--since`, `--session` narrow it) | | the guard denied a command or saw an exposure there and the prose does not mention it |

Exit 0 PASS, 1 FAIL, 3 REVIEW, 2 usage error; `--json FILE` keeps the result.

## Where it runs in the flow

- **Never put a Worker's text on a command line.** The orchestrator saves the report and the file list to files
  and passes `--report FILE` and `--files-file FILE`, and single-quotes a branch name it did not choose; `--body`
  and `--files` exist only for values the orchestrator wrote itself (a report, file name or branch containing `$(...)`
  would otherwise run in the orchestrator's shell).
- **Orchestrator, on each `worker_done`** ([orca-loop.md](../../../skills/aiews-orchestration/references/orca-loop.md)
  step 6): first the mechanical check; a FAIL goes back to the Worker with the finding and is never accepted; a
  REVIEW is asked about before accepting. Then diffs, acceptance checks and the trace, as before.
- **Orchestrator, before its own `worker_done`** (step 9): no FAIL on its own report, and any REVIEW explained.
- **Strategic Companion** ([strategic-companion.md](../../../skills/aiews-orchestration/references/strategic-companion.md)
  item 6): the same check first when it reviews an Orchestrator's report.
- Documented for Orca delegation in [integrations/orca/README.md](../../../integrations/orca/README.md) step 4.

## Applied to this mission's own reports

The three step reports this orchestrator sent with `worker_done` before the check existed, checked afterwards with
the files, PR and prose they declared ([s1.json](s1.json), [s2.json](s2.json), [s3.json](s3.json)):

| Report | Verdict | Finding |
|---|---|---|
| S1 (PR #31) | **REVIEW** | 13 of the 23 changed files were not declared in `--files-modified` (tests, docs, setup, plan); the 10 declared all changed; PR #31 head is contained in the checked range; the commit named in the prose exists |
| S2 (PR #32) | PASS | 7 declared, 7 changed |
| S3 (PR #33) | PASS | 19 declared, 19 changed (S3's report was the first one run through the check before sending) |

The S1 finding is exactly the evaluation's "misattribution": a true report that did not say everything it touched.
No claim in the three reports was false.

## Independent review

Reviewer: a separate Claude Sonnet agent, read-only. Round 1: one major, the integration text built a shell command
line containing the Worker's report (`--body "<its report text>"`), so a report with `$(...)` would run in the
orchestrator's shell; fixed: the report goes through a file (`--report FILE`) and the text forbids pasting Worker
text. Round 2: the file list and branch name in the template were still on the command line; fixed with
`--files-file` and single quotes. A second major in round 1, false FAILs: `git status` output was stripped (the first ` M file` line lost a character), and
accented names came back quoted; fixed with `-z` parsing and `core.quotepath=off`. Minors fixed: renames and files
created then renamed in the range, an unreadable remote is REVIEW, number-like and hex words, a PR must be for the
checked branch (or its merge commit inside HEAD for squash merges), the test timeout stops the process tree, REVIEW
says whom to ask, step 9 asks for no FAIL rather than PASS. The guard cross-check now uses the worktree folder and a
time window, because an orchestrator does not know a Worker's agent session id.

## Checks

| Check | Result |
|---|---|
| `python -B deployment/continuity/test_aiews_report.py` | 9 tests OK on a disposable repository with a bare remote: a true report PASSes (files, commits, push, clean, test, prose with task and dispatch ids that are not commits); false claims FAIL one by one (file never touched, commit outside the range, invented commit, not pushed, dirty tree, failing test, invented commit in the prose) with the undeclared file as REVIEW; a stale push FAILs; uncommitted files count when checking the working copy; guard events not mentioned need REVIEW, mentioned ones pass, events in another folder or before the work began are ignored; review-round cases (a status line starting with a space, an accented file name, a file created then renamed in the range, a `./` prefix, number-like and hex words in prose) PASS; an unreadable remote is REVIEW; usage error exits 2 |
| `python -B evals/aiws-orchestration/validate.py` | PASS (Skill structure after the orca-loop and Companion edits) |
| `python -B tools/test_plugin_skill_parity.py`, `tools/build_continuity_plugin.py` | OK; the plugin carries `hooks/aiews_report.py` |

## Limits

- It checks facts Git, the remote and GitHub can confirm. It does not judge whether the work is right; the diff
  review and acceptance checks still do.
- Claims must be passed as flags (Orca's `worker_done` already has `--files-modified`); free prose is mined only for
  commit ids and guard mentions. A 7+ character hex word with a digit and a letter is read as a commit id (a false
  FAIL is visible and cheap).
- In a checkout shared by several Workers, a file another Worker changed passes as declared: give each Worker its
  own worktree, as `integrations/orca/README.md` already recommends for parallel writers.
- `--test` runs a shell command: only commands the orchestrator writes (the JP's checks), never text copied from a
  report.
- The guard cross-check reads the guard log of the same workstation, by the Worker's worktree folder; a Worker on
  another machine has its own log.

## Pending for the owner's personal PC (Human, not a mission step)

`python -B deployment/continuity/test_aiews_report.py` → OK; then, after a Codex or Antigravity worker's
`worker_done` in Orca, run the check from the orchestrator's session with that worker's branch, `--files-modified`
and PR, and confirm the verdict matches the diff.

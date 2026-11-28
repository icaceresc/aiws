# Worker reports of the pilot, kept as fixtures for the report check

The prose of three `worker_done` reports of mission JP-AIEWS-09500-R, exactly as the workers sent them (no
transcript text, no personal data), with the verdict `aiews_report.py check` of AIEWS 0.9.400 gave when each was
checked against its branch with `--report <file>`. They are the baseline for the proposed change V2 (an unknown hex
id in prose gives REVIEW instead of FAIL): see `../JP-AIEWS-09500-proposal.md`, step 2.

| File | Checked against | Verdict of 0.9.400 | Why |
|---|---|---|---|
| `c2-first-report.txt` | `feat/09500-report-remote-branch` at `ce6c8f1`, PR #39 | FAIL (false) | Three hex tokens are not commits of this repository: two commits of the worker's own fixture repository and one agent-memory id. Every declared fact (files, commit, push, PR head) matched |
| `c1-first-report.txt` | `feat/09500-codex-trust` at `51da768`, PR #40 | FAIL (false) | One hex token is the 12-character prefix of a content hash that the Job Packet had asked the worker to print. Every declared fact matched |
| `c2-cycle1-report.txt` | the same branch at `35b00be` | PASS | Only real commit ids in the prose |

Replaying them needs the branches above (merged into `release/0.9.500`) and the options the Orchestrator used:
`--base origin/release/0.9.500` at the time (`2a34a14`), `--files-file` with the report's file list, `--pushed`,
`--pr <N>`, `--report <file>`. A replay on a later head changes the commit range but not the prose rule under test.

## 0.9.500: free text no longer FAILs by itself (Human GO, Orca #53; V2 approved as A2)

Rule in the candidate (`aiews_report.py`, `prose_references`): a hex token in the prose counts only when a commit
word introduces it in the same paragraph ("commit X", "merged as X", "head X", "SHA X", "**Commit:** `X`",
"Commit «X»", "fusionado como X", an inline list after one of them), or when it opens a list item under a line that
ends with a commit word ("Commits:" or "## Commits" followed by bullets). Upper case and all-digit ids count there
too. Such an id that does not exist gives REVIEW with an explanation, never FAIL. Every other hex token (a content
hash, also when labelled "content SHA" in any formatting, a memory id, a `#N` pull-request number, a commit of another repository) is ignored and appears in no
finding. Explicit claims the check interprets (`--commits`, `--pushed`, `--clean`, `--pr`, `--files`, `--test`) keep
their FAIL; the orchestration recipe (`orca-loop.md` step 6) passes the report's declared commits with `--commits`.
Output format, exit codes and JSON keys are unchanged. Visible to a consumer: `prose names X` moves from FAIL to
REVIEW, and noise tokens no longer appear in `findings` at all.

Replay (read-only; reads the 0.9.400 script with `git show v0.9.400:...`, empty `AIEWS_HOME`, base `2a34a14`; exit 1
if any run gives no verdict): `python -B evals/aiews-09500/report-check-fixtures/replay.py`. Result on 2026-11-28 UTC:

| Case | v0.9.400 | candidate |
|---|---|---|
| `c1-first-report.txt` (prose only), head `51da768` | FAIL (`d84f6c17599b`) | PASS |
| `c2-first-report.txt` (prose only), head `ce6c8f1` | FAIL (`47f2577`, `8194dee`, `c4841ffc`) | PASS |
| `c2-cycle1-report.txt` (prose only), head `35b00be` | PASS | PASS |
| valid reference: `--commits 35b00be` | PASS | PASS |
| explicit false claim: `--commits deadbeefdeadbeef` with the c1 report | FAIL (the claim and the hash) | FAIL (the claim only) |
| prose "Merged as 1234abc." | FAIL | REVIEW |
| prose "**Commit:** `1234abc`" | FAIL | REVIEW |

Limits: a fabricated id written in prose without a commit word is not caught (declared commits go through
`--commits`); a commit word directly before a hash that is not a commit gives REVIEW, which a reader resolves; the
look-back is 600 characters within the paragraph. The deterministic tests are in
`deployment/continuity/test_aiews_report.py` (`test_unknown_hex_in_free_text_never_fails_by_itself`,
`test_unknown_id_called_a_commit_needs_review`, `test_explicit_false_claims_keep_fail_beside_clean_prose`,
`test_pilot_reports_give_no_false_fail`).

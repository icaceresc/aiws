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
word comes right before it ("commit X", "merged as X", "head X", "SHA X", "fusionado como X", or a list after one of
them). Such an id that does not exist gives REVIEW with an explanation, never FAIL. Every other hex token (a content
hash, a memory id, a commit of another repository) is ignored and appears in no finding. Explicit claims the check
interprets (`--commits`, `--pushed`, `--clean`, `--pr`, `--files`, `--test`) keep their FAIL. Output format, exit codes
and JSON keys are unchanged; the only change visible to a consumer is `prose names X` moving from FAIL to REVIEW.

Replay (read-only; reads the 0.9.400 script with `git show v0.9.400:...`, empty `AIEWS_HOME`, base `2a34a14`):
`python -B evals/aiews-09500/report-check-fixtures/replay.py`. Result on 2026-11-28 UTC:

| Case | v0.9.400 | candidate |
|---|---|---|
| `c1-first-report.txt` (prose only), head `51da768` | FAIL (`d84f6c17599b`) | PASS |
| `c2-first-report.txt` (prose only), head `ce6c8f1` | FAIL (`47f2577`, `8194dee`, `c4841ffc`) | PASS |
| `c2-cycle1-report.txt` (prose only), head `35b00be` | PASS | PASS |
| valid reference: `--commits 35b00be` | PASS | PASS |
| explicit false claim: `--commits deadbeefdeadbeef` with the c1 report | FAIL (the claim and the hash) | FAIL (the claim only) |
| prose "Merged as 1234abc." | FAIL | REVIEW |

Limits: a fabricated id written in prose without a commit word is not caught (pass the report's commits with
`--commits`); a commit word followed by a real hash that is not a commit ("head of hash X") gives REVIEW, which a
reader resolves. The deterministic tests are in `deployment/continuity/test_aiews_report.py`
(`test_unknown_hex_in_free_text_never_fails_by_itself`, `test_unknown_id_called_a_commit_needs_review`,
`test_explicit_false_claims_keep_fail_beside_clean_prose`, `test_pilot_reports_give_no_false_fail`).

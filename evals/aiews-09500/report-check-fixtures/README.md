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

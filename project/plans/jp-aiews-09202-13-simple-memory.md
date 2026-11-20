# JP-AIEWS-09202-13 — Simple Agent Memory

Objective: complete AIEWS 0.9.202 (experimental) with a shared, autonomous and simple Agent Memory (save, recall, review, forget), automatic Project Persistence and the recovered Evidence Loop, without certification machinery. KISS; real function before sophistication.

Branch `candidate/aiews-09202-13-simple-memory` from `origin/main` `ee1fc5e` (0.9.201). JP-12 is consulted as evidence only; its results and NOT READY verdict are unchanged.

status: completed
commits: authorized

Authorizations recorded by the Human: research, implementation, tests, branch, commits, push and installer preparation; Claude Opus coordinates with Smart Routing. Final publication (tag, release, merge into `main`) requires the Human's GO.

- [x] Preserve 0.9.201 Project Persistence: continuity core unchanged; `aiws_project.py` completes adopted repositories only (tests 34 + 13 OK; live: `project/plans/.gitkeep` created in demo alpha)
- [x] Recover the Evidence Loop verifier from `1e3da4f` without the old memory engine: `deployment/evidence-loop/`, byte-identical blobs, identity `0.9.202rc3` `2e2f98b0…6177`, 46 tests OK
- [x] Minimal Agent Memory: `hooks/aiews_memory.py` (SQLite + FTS5, CLI, hooks), four operations, scopes, export/import with integrity, disable switch; 13 tests OK
- [x] Install candidate through the official setup: `apply --yes` all components PASS at 0.9.202; first backup (0.9.201 state) `20261120T225448973597Z`
- [x] KISS demonstration, 9 scenarios with real agents: all PASS with declared limits (`evals/aiews-09202-13/REPORT.md`)
- [x] Return to 0.9.201: rollback and apply-over both verified PASS in an isolated root (`evals/aiews-09202-13/rollback-isolated.txt`); real Codex/Claude settings hashes unchanged
- [x] Regression battery, release note `distribution/RELEASE-0.9.202.md`, CI steps, push of the candidate branch

Pending outside this mission's DONE, for the Human: the GO for publication; trusting the new Codex hooks once with `/hooks` and, after the Codex quota resets (2026-11-21 22:39), one live check of automatic Codex recall; deciding whether to keep, forget or purge the demo memories (scopes under `scratch/tmp-jp13-21010/demo/`) in `~/.aiws/memory/memory.db`.

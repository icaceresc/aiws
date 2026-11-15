# JP-AIWS-092 — fire test corrective mission

status: active
commits: authorized

Objective: correct the proven causes of the first fire test's FAIL (credential exposure, the authority block before review, and the routing defaults) while keeping the four-pillar architecture. Prepare a second fire test with frozen criteria. Human gate: approved as a technical correction of the candidate CORE. Local commits on `feat/aiws-092-four-pillars` and isolated tests are authorized. Prohibited: changing stable installations, `main`, push, publication, and changing credentials or real services. The Orchestrator executing this mission may choose Orca Workers, agents, models and effort autonomously. A technical PASS is not global acceptance.

Evidence: `evals/four-pillars/jp092-corrective/README.md`. The first FAIL stays untouched in `evals/four-pillars/jp092-fire-evidence/` (untracked here, with its own Git at `067c3ac`), as do the other untracked evaluator and Human files.

- [x] Investigate both exposures without reprinting values: the commands, origin (Orca skills read `ORCA_CLI_COMMAND`; wildcard `Env:ORCA*`), scope, persistence and validity are recorded in the evidence README §1. The probes printed names, counts and yes/no answers only.
- [x] Correct the causes in CORE §4, `deployment/orca/README.md` and `check_trace.py`, with reproducible negative tests: test_check_trace 13 tests OK. Preserved traces: B question and B final FAIL `environment-exposure`; A, A reviewer and B reviewer PASS.
- [x] Correct the autonomy and routing causes in CORE §7, `planning-and-continuity.md`, `worker-routing.md` and the Orca adapter: evidence README §2–3.
- [x] Regression checks: all CI validators and unit tests pass, including test_aiws_setup (OK, 1 skipped), test_check_fire OK and test_continuity_scorers (45 OK). Builds and package verifiers pass in an isolated export under `scratch/` (repository `dist/` untouched). First-FAIL `reproduce.py`: 226 hashes PASS.
- [x] Build fixture branch `eval/jp092y-fire` from the corrected CORE and skills, and freeze criteria in `evals/four-pillars/fire-test/frozen.json`: root commit `68f84d5`. Against `7c4c058`, only `AGENTS.md`, `CLAUDE.md` and the two copies each of `worker-routing.md` and `planning-and-continuity.md` differ; both skills trees equal `f00aa8d:skills`, and both CORE files equal `f00aa8d:worker/aiws-worker.md`. Specs and verifiers are unchanged since `40a46ed` (empty `git diff`).
- [x] Review 1 settled: NOT CORRECT, with 3 major `check_trace.py` defects and 2 minor wording defects ([review-1.md](../../evals/four-pillars/jp092-corrective/review-1.md)). Correction cycle 1 is `5f4e3c6`: test_check_trace 13 tests OK; 98 tracked trace files re-scanned with no new findings; re-freeze at `5f4e3c6`.
- [ ] Re-review (cycle 2 of 2) in the same settled reviewer session, `send --to dispatch:ctx_d25305445758`. History of the original dispatch: Orca dispatch `ctx_d25305445758`, task `task_16f1d93eeb30`, run `run_05ccf826f211`. Requested codex / `gpt-6.1-sol` / effort `high`, fresh session, `--worktree current`, A0 read-only spec. Resume by reading its `worker_done` or `worker-show`; do not relaunch while it is active. Independent review through an autonomously chosen Orca Worker; record options, requested versus effective settings and the result; resolve findings (at most two correction cycles); release the Worker.
- [ ] Final check: `git status` and `git log --stat`, `reproduce.py` PASS, plan completed and `active_plan: none`.

Pending outside DONE: running the second fire test (needs a Human GO and an independent evaluator), the decision on how its agents load the candidate CORE, and Human acceptance and integration.

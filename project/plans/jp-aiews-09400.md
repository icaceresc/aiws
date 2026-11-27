# JP-AIEWS-09400 — AIEWS 0.9.303 → 0.9.400: from strong guides to working sensors

status: active
commits: authorized

Objective (Job Packet JP-AIEWS-09400, dispatched by the AIEWS Upgrader bot acting for the owner, 2026-11-27): controls enforce themselves and what is reported is checked, while the Human's way of working does not change (one bot that delegates to orchestrators and workers). Source evaluation: `C:/Users/<user>/.orca/bots/aiews-upgrader/reports/2026-11-27-evaluacion-bots-por-area.md` (outside the repository; its conclusions are restated in each step's evidence).

Hierarchy: owner (Human) → AIEWS Upgrader bot (JP author, gate) → this Project Orchestrator (Orca worker, task `task_3ff52836a3d4`) → Workers and reviewers.

Authorizations that survive any session:
- A1 and A2 inside the five steps. A3 (changing Worker Core semantics, removing a component, adding an external dependency, leaving scope) needs `orchestration ask` to the Upgrader first.
- Commits and push to branches. Nothing on `main`. Base branch `release/0.9.400` from `main` `8aa849c`; each step on `feat/09400-<step>` with a PR into `release/0.9.400`. Merging each step PR into `release/0.9.400` is **authorized** (Upgrader, for the owner, 2026-11-27, message `msg_c801af89af94`) once it has an independent review with nothing open and green checks; the next step branch then starts from the updated `release/0.9.400`. The owner also authorized the resources needed (models, reviewers, Fable for blockers) within these limits (`msg_05e53a3477b7`). Final PR `release/0.9.400` → `main` is opened and never merged by this mission. No force-push, no history rewrite. Tag only with the owner's authorization.
- Only Claude runs on this machine (workers and reviewers); no Codex, Antigravity or OpenCode launches. Smart Routing inside Claude (cheapest sufficient model, Opus for the hard parts); Fable (`claude-fable-5-2`) authorized as a consultant for hard unknowns, not as a default worker. Every important delivery gets an independent reviewer different from its author (another Claude worker or model), on objective triggers.
- Never install into `C:/Users/<user>/.aiews`, never touch `~/.claude`, `~/.codex`, Orca bots or `C:/Users/<user>/.exampleco`; installation tests use an isolated HOME inside the workspace. Never read or print secrets; reproduce exposures with fake values.
- Report with `worker_done` after each step (PR, what changed and why, checks, verified vs expected, pending items for the owner's personal PC).

Out of scope: per-area manager bots; a domain-bot pilot (at most a criteria document).

## Steps

- [x] S0 Release branch `release/0.9.400` from `main` `8aa849c`, pushed; CI runs on PRs into `release/**` (`.github/workflows/aiews-checks.yml`); this plan and `project/context.md` (`active_plan:`); `aiews_continuity.py check` PASS.
- [x] S1 Security guards (`feat/09400-guards`): `aiews_guard.py` denies the Worker Core's four absolute command boundaries before a shell command runs in Claude Code, Codex, Antigravity and OpenCode, and a turn-end sensor reports a session credential printed into the transcript; ORCA-1/ORCA-2 written in `deployment/orca/orca-requests.md`; evidence `evals/aiews-09400/s1-guards/README.md`: guard 21 tests, check_trace 13, continuity 52, setup 123 (trust count updated) OK, check_trace output identical on 44 preserved traces, live Claude Code sessions PASS three times (fake token), overhead ~200 ms p50 per shell command; independent review (Sonnet) rounds 1-4, no open blocker or major, all findings fixed or documented as limits; PR #31 merged into `release/0.9.400` as `f47367d` with CI green.
- [x] S2 Cost per task (`feat/09400-cost`, PR #32): `tools/token_meter.py` reads Claude Code transcripts and Codex rollouts (read-only, offline; Antigravity/OpenCode UNKNOWN) per session, per Orca task and in summaries; baseline of 662 Claude Code sessions in `evals/aiews-09400/s2-cost/` (per Orca task in_eq p50 918k, p90 4.87M; 73% of input cost is cache reads; first call 38k-72k tokens; AIEWS fixed part about 1.5% per average call, 6% per median session); `tools/test_token_meter.py` 7 OK and in CI; independent review (Sonnet) recomputed all 662 sessions independently, rounds 1-2, no open blocker or major.
- [x] S3 Live evidence loop (`feat/09400-live-loop`): `aiews_verify/live.py` runs the CI verification on uncommitted work: opt-in pre-commit gate (any agent; also `commit -a`/`commit <path>`) and turn-end check in Claude Code, Codex and Antigravity (once per tree, at most one forced continuation, background past 6 s); the verifier ships in the plugin as `hooks/aiews_verify/`; real Claude sessions on vs off (`evals/aiews-09400/s3-live-loop/`): regression committed 1 of 1 valid off, 0 of 2 on; no measurable token overhead (first-call context identical, neutral task 82k-88k vs 94k-100k in_eq); turn-end latency +25 ms outside a registry repo, ~3.3 s first check and ~1.4 s cached inside; `tests.test_live` 13 OK; independent review (Sonnet) rounds 1-2, no open blocker or major.
- [ ] S4 Verified reports (`feat/09400-verified-reports`): a mechanical check of what a worker declares (files, commits, tests, push) against `git diff`, `git log` and the remote, integrated into the orchestration flow.
- [ ] S5 Context hygiene (`feat/09400-context`): smaller per-session load (memory recall, Companion SOUL block, short MEMORY.md guidance) without weakening rules; Orca-owned pains (mails bouncing to the bot for its own changes, per-agent quotas, token usage) as documented requests.
- [ ] S6 Closure: version 0.9.400, release note in `distribution/`, READMEs in six languages, final PR `release/0.9.400` → `main` (not merged), plan and context closed.

Lessons: a reviewer brief must forbid deleting anything and require one uniquely named scratch folder (round 1 of S1's review removed `scratch/tmp-*` with a glob, including the orchestrator's folder).

Pending outside this mission's DONE (owner, personal PC): cross-validation of each step with Codex and Antigravity using the exact procedure each step records; merge of the final PR and any tag.

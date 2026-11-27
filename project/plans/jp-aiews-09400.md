# JP-AIEWS-09400 — AIEWS 0.9.303 → 0.9.400: from strong guides to working sensors

status: active
commits: authorized

Objective (Job Packet JP-AIEWS-09400, dispatched by the AIEWS Upgrader bot acting for the owner, 2026-11-27): controls enforce themselves and what is reported is checked, while the Human's way of working does not change (one bot that delegates to orchestrators and workers). Source evaluation: `C:/Users/<user>/.orca/bots/aiews-upgrader/reports/2026-11-27-evaluacion-bots-por-area.md` (outside the repository; its conclusions are restated in each step's evidence).

Hierarchy: owner (Human) → AIEWS Upgrader bot (JP author, gate) → this Project Orchestrator (Orca worker, task `task_3ff52836a3d4`) → Workers and reviewers.

Authorizations that survive any session:
- A1 and A2 inside the five steps. A3 (changing Worker Core semantics, removing a component, adding an external dependency, leaving scope) needs `orchestration ask` to the Upgrader first.
- Commits and push to branches. Nothing on `main`. Base branch `release/0.9.400` from `main` `8aa849c`; each step on `feat/09400-<step>` with a PR into `release/0.9.400`. Merging step PRs is **not authorized yet**: until the Upgrader confirms, each step branch starts from the previous one (chained). Final PR `release/0.9.400` → `main` is opened and never merged by this mission. No force-push, no history rewrite. Tag only with the owner's authorization.
- Only Claude runs on this machine (workers and reviewers); no Codex, Antigravity or OpenCode launches. Smart Routing inside Claude (cheapest sufficient model, Opus for the hard parts); Fable (`claude-fable-5-2`) authorized as a consultant for hard unknowns, not as a default worker. Every important delivery gets an independent reviewer different from its author (another Claude worker or model), on objective triggers.
- Never install into `C:/Users/<user>/.aiews`, never touch `~/.claude`, `~/.codex`, Orca bots or `C:/Users/<user>/.exampleco`; installation tests use an isolated HOME inside the workspace. Never read or print secrets; reproduce exposures with fake values.
- Report with `worker_done` after each step (PR, what changed and why, checks, verified vs expected, pending items for the owner's personal PC).

Out of scope: per-area manager bots; a domain-bot pilot (at most a criteria document).

## Steps

- [x] S0 Release branch `release/0.9.400` from `main` `8aa849c`, pushed; CI runs on PRs into `release/**` (`.github/workflows/aiews-checks.yml`); this plan and `project/context.md` (`active_plan:`); `aiews_continuity.py check` PASS.
- [ ] S1 Security guards (`feat/09400-guards`): close the open FAIL of `evals/four-pillars/jp092-fire-evidence/REPORT.md` (Orca credential printed with `Get-ChildItem Env:ORCA*`) and the incident of `evals/intelligent-routing/adaptive-routing/README.md` (`--no-sandbox`, processes killed by name) with deterministic controls for Claude Code, Codex, Antigravity and OpenCode, limits documented per agent, and the structural part (credential out of the worker's reach) written as a request to Orca.
- [ ] S2 Cost per task (`feat/09400-cost`): a `tools/` meter of tokens per task and per session from what each CLI exposes (Claude Code transcripts JSONL `usage`), no external services; a baseline fixed with it.
- [ ] S3 Live evidence loop (`feat/09400-live-loop`): errors turned into controls act while agents work (hooks or another deterministic mechanism), not only in CI; overhead measured with the S2 tool.
- [ ] S4 Verified reports (`feat/09400-verified-reports`): a mechanical check of what a worker declares (files, commits, tests, push) against `git diff`, `git log` and the remote, integrated into the orchestration flow.
- [ ] S5 Context hygiene (`feat/09400-context`): smaller per-session load (memory recall, Companion SOUL block, short MEMORY.md guidance) without weakening rules; Orca-owned pains (mails bouncing to the bot for its own changes, per-agent quotas, token usage) as documented requests.
- [ ] S6 Closure: version 0.9.400, release note in `distribution/`, READMEs in six languages, final PR `release/0.9.400` → `main` (not merged), plan and context closed.

Pending outside this mission's DONE (owner, personal PC): cross-validation of each step with Codex and Antigravity using the exact procedure each step records; merge of the final PR and any tag.

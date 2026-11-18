# JP-AIWS-09201-FINAL — Implement and deploy Project Persistence (A.I.W.S. 0.9.201)

status: active
commits: authorized

Human authorization (2026-11-18): implementation on `candidate/aiws-09201`, local commits, independent review, integration into `main` through the usual PR path, push, release `v0.9.201` once required checks pass, official package builds, update of the Human's own local installations through the authorized installer with backup and rollback, and post-install verification. At most two focused correction cycles per failing route. Delegation and the choice of Workers, models and effort follow AIWS Smart Routing: one main implementer (Claude Code, Opus) and one proportionate independent read-only reviewer (Orca Codex Worker). A failed critical check stops only the dependent action; it is never weakened or reported as PASS. ChatGPT account updates and any `/hooks` trust that only the Human can grant are delivered as explicit manual steps.

## Fixed design

- One core: `deployment/continuity/aiws-continuity/hooks/aiws_continuity.py` (stdlib, read-only). Events: `session-start` (READ), `stop` (VERIFY at turn end), `check` (CLI/CI verifier, exit 1 on inconsistency) and `init` (idempotent creation of `project/context.md` with `active_plan: none` and `project/plans/.gitkeep`, never overwriting). Hooks never write to `project/`.
- One plugin folder, `aiws-continuity`, carries thin native adapters: Claude (`.claude-plugin/`, `hooks/hooks.json`), Codex (`.codex-plugin/` → `hooks/codex-hooks.json`), Antigravity (`.antigravity-plugin/`, root `hooks.json`, `injectSteps` / `decision: continue`) and OpenCode (V2 server plugin that shells out to the same core). It is a separate plugin in the existing `aiws-local` channels, so the ChatGPT ZIP and the main plugin stay hook-free.
- Existing builders copy it; the existing setup engine installs, verifies and rolls it back as additional components (`continuity:<agent>`).
- READ: silent without an active plan; with one, inject the whole plan and `project/context.md` when they fit the budget, else an explicit warning with path, size and SHA-256 (no silent truncation).
- VERIFY at turn end: silent when consistent; one warning to the agent per distinct finding (runtime loop guard plus transcript dedupe), never more than one forced continuation; reminds DONE requirements (checks, tests, Git) when a closed plan is still uncommitted under `commits: authorized`. Never edits, closes or approves.

## Steps

- [x] Core: READ budget and whole-or-reference delivery, VERIFY (`check`/`stop`), `init`; deterministic tests: `aiws_continuity.py` plus `aiws_setup.py init/check`; continuity suite 33 OK (4 Windows symlink-privilege skips), commits 4a604fa and 1f6352a.
- [x] Adapters: Claude, Codex, Antigravity and OpenCode manifests/plugin in the single plugin folder; Project Persistence contract in the orchestration reference; version 0.9.201: `deployment/continuity/aiws-continuity/`, `claude plugin validate --strict` and `agy plugin validate` PASS, orchestration validator PASS.
- [x] Builders and setup engine: package `aiws-continuity` in Claude/OpenAI channels, install/verify/rollback `continuity:*` components; regression suites: `tools/build_continuity_plugin.py`, setup suite 77 OK, CI-equivalent battery PASS on Python 3.13.
- [x] Acceptance in isolated homes and real sessions: init of a new repository, automatic recovery, inconsistent-plan detection, no writes by hooks, one real activation per agent, package/install/disable/rollback: `evals/aiws-09201/evidence/final-acceptance.md`; real install backup `20261118T143013742212Z`; Codex activation needs the Human's `/hooks` trust.
- [x] Independent review and at most two correction cycles: Orca Codex Worker gpt-6.1-sol/high, read-only (run run_713fe4e43ae8): CHANGES REQUESTED on 4a604fa (5 majors, fixed in 1f6352a), CHANGES REQUESTED on 1f6352a (1 major, fixed in e7e20c6), APPROVE on e7e20c6; continuity 34 OK, setup 77 OK, CI battery PASS on Python 3.9.13 and 3.13.
- [ ] Release: PR into `main`, CI, tag and GitHub release `v0.9.201` with assets; local installation update with backup; post-install verification.
- [ ] Human report; close plan and context; release Workers.

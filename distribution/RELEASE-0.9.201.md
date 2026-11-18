# A.I.W.S. 0.9.201 — Project Persistence

**Human Driven. AI Powered.**

0.9.201 makes the fourth essential capability, Project & Scratch / Persistence, automatic where agents offer native hooks, without a second source of truth. Worker Core and the ten Skills are unchanged except for the Project Persistence contract in the orchestration reference.

## What changes

- **Contract.** Every AIWS-managed repository has `project/context.md` (exactly one `active_plan:` line, `none` when idle) and `project/plans/` (a `.gitkeep` while empty). `aiws_setup.py init --repo <path>` creates what is missing, idempotently, and never overwrites. Plans keep `status:`, `commits:` and `- [x]` / `- [ ]` steps; no frontmatter or migration.
- **READ.** At session start, resume, clear or compaction, the agent receives the active plan and `project/context.md` as framed data: whole when they fit the budget, otherwise an explicit warning with path, size and SHA-256. Silent without an active mission.
- **VERIFY.** At turn end a deterministic check reports inconsistent control once: missing or malformed context, missing or ambiguous pointer, a completed plan with open steps, an active plan the pointer does not name, link or path problems, and a closure left uncommitted under `commits: authorized` together with the DONE requirements (checks, tests, Git). Consistent state, including an active plan with open steps, is silent. It never blocks more than once and never edits, closes or approves.
- **One core, four adapters.** `aiws-continuity` is a separate plugin in the existing `aiws-local` channels, installed, verified and rolled back by the existing setup engine (`continuity:*` components). The main `ai-work-system` plugin and the ChatGPT archive remain hook-free.

| Agent | Session start | Turn end | Activation |
|---|---|---|---|
| Claude Code | `SessionStart` | `Stop` | automatic after install |
| Codex | `SessionStart` | `Stop` | after the user trusts the hooks once with `/hooks` |
| Antigravity | `SessionStart` (`injectSteps`) | `Stop` | automatic after install |
| OpenCode | `context` hook, once per session | next user turn (no verified turn-end injection) | automatic after install |

## Install or update

From tag `v0.9.201`, follow [INSTALL.md](../INSTALL.md): `plan`, `apply --yes`, `verify`. Start new agent sessions afterwards. Initialize a repository with `python -B deployment/setup/aiws_setup.py init --repo <path>`.

## Disable and roll back

`AIWS_CONTINUITY=off` pauses the hooks. Per agent: `claude plugin disable aiws-continuity@aiws-local`, `agy plugin disable aiws-continuity`, leave Codex hooks untrusted, or rename OpenCode's `plugins/aiws-continuity.js` to `aiws-continuity.js.off`; setup never re-enables them. `python -B deployment/setup/aiws_setup.py rollback --backup <recorded-id>` restores the previous installation. Details: [deployment/continuity/README.md](../deployment/continuity/README.md).

## Release assets

`ai-work-system-0.9.201-{openai,claude,antigravity,opencode}.zip`, `ai-work-system-0.9.201-continuity.zip` (the universal `aiws-continuity` folder), `ai-work-system-0.9.201-worker.md` and `SHA256SUMS`. The annotated tag identifies the source commit.

## Known limits

- Hooks deliver data; whether a model uses it, and verifies against Git before acting, still depends on the agent.
- Codex hooks need the user's one-time `/hooks` trust; until then Codex keeps the instruction-based method.
- OpenCode reports turn-end findings at the start of the next user turn. Its background service does not see a shell's `AIWS_CONTINUITY=off`.
- Real compaction and macOS/Linux sessions were not exercised; one real activation per agent, no statistics.
- The 0.9.2 limits remain: the historical fire-test FAIL, heuristic routing and the trace-detector caveats ([RELEASE-0.9.2](RELEASE-0.9.2.md)).
- ChatGPT: update the existing plugin with the OpenAI ZIP in ChatGPT itself; this release cannot confirm the account update.

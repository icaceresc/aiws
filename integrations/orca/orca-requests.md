# Requests to Orca

AIWS does not patch Orca from outside. When a fix belongs to Orca, it is written here as a request: the problem, the
evidence, what AIWS does meanwhile, and what would close it. Each request is self-contained so it can be sent as is.

| ID | Request | Since | AIWS meanwhile |
|---|---|---|---|
| ORCA-1 | Keep the session spawn token out of the agent's tool environment | 0.9.400 | Guard denies bulk listing and printing; turn-end sensor reports a printed value |
| ORCA-2 | One command policy for the whole fleet, enforced by Orca | 0.9.400 | Each agent's own pre-tool hook, where it exists |
| ORCA-3 | Token use per task and session in Orca's own records | 0.9.400 | `tools/token_meter.py` reads the CLIs' transcripts (Claude Code, Codex) |
| ORCA-4 | Per-agent quota that a bot or orchestrator can query | 0.9.400 | Delivered for Claude and Codex in Orca 1.4.280 (`orca account list --json`); Antigravity stays UNKNOWN |
| ORCA-5 | A bot is not woken by mail about its own changes | 0.9.400 | Nothing: the bot spends a turn reading its own echo |
| ORCA-6 | Watchers that share one chat and a free precheck | 0.9.400 | Nothing: each watcher is its own chat and pays its own session |

## ORCA-1 — Keep the session spawn token out of the agent's tool environment

**Problem.** Orca exports `ORCA_AGENT_SESSION_SPAWN_TOKEN` (and the `ORCA_PAIRING_*` settings) into the environment of
the agent it launches. Every shell command the agent runs inherits it, so any command that lists or prints the
environment exposes the credential, and from there it reaches the agent's transcript and its model provider.

**Evidence.**
- JP-AIWS-092 fire test: a Codex Worker ran `Get-ChildItem Env:ORCA* | Select-Object Name,Value` and printed its own
  spawn token; the evaluator did the same (`evals/four-pillars/jp092-fire-evidence/REPORT.md`,
  `archive/pre-half-cut:evals/archive/four-pillars/jp092-corrective/README.md`). Both values remain in plaintext in local session logs.
- Origin: Orca's own `orca-cli`, `orchestration` and `orca-computer-use` skills tell agents to resolve the CLI from
  `ORCA_CLI_COMMAND`, a name inside the same `ORCA*` namespace, which invites a wildcard listing.
- 2026-11-27, Orca managed Claude Code worker on Windows: `ORCA_AGENT_SESSION_SPAWN_TOKEN`, `ORCA_CLI_COMMAND` and
  `ORCA_PAIRING_CODE` are present in the tool shell (checked for presence only, never printed).

**Why AIWS cannot close it alone.** The `orca` CLI the agent must run (`orchestration send`, `ask`, `worker-start`)
presumably authenticates with that token, so removing it from the agent's environment would break orchestration. Rules
and hooks on the agent side (the AIWS guard) stop the observed commands and their common variants, but a script that
reads the variable indirectly still can; only the owner of the token can make it unreachable.

**Requested change (any one closes it).**
1. Deliver the token to the `orca` CLI through a channel the agent's shell does not inherit: a per-session file
   readable only by the user, or the parent process over the existing IPC, resolved by the CLI itself.
2. If an environment variable must stay, scope it to the `orca` executable: the agent's shell gets a non-secret session
   id, and the CLI exchanges it with Orca for authority it never prints.
3. In Orca's skills, resolve `ORCA_CLI_COMMAND` by exact name and say never to list `ORCA*` with a wildcard (AIWS
   documents this in `integrations/orca/README.md`, but Orca's skills are what agents read first).

**Acceptance.** In a managed worker of each agent, `Get-ChildItem Env:` (PowerShell) and `env` (POSIX) show no value
that authorizes Orca actions, and `orca orchestration send` still works.

## ORCA-2 — One command policy for the whole fleet, enforced by Orca

**Problem.** The absolute boundaries of the AIWS instructions (no bulk environment listing, no sandbox or permission bypass,
no hook bypass, no process selection by name) are enforced by each agent's own pre-tool hook. Coverage differs by
agent and version: Codex does not dispatch the hook on every shell path (`unified_exec` on Windows is reported as not
intercepted), and each agent needs
its own trust step (Codex `/hooks`). JP-AIWS-092-OPT's `--no-sandbox` and process-by-name attempts came from a native
Antigravity worker (`archive/pre-half-cut:evals/archive/intelligent-routing/adaptive-routing/safety-incident.md`).

**Requested change.** Orca already owns the launch of every managed worker. A per-workspace or per-launch command
policy (deny list or external checker command) that Orca applies to the worker's tool shells, whatever the agent,
would give the same boundary to the whole fleet. AIWS can supply the checker: `aiws_guard.py check "<command>"`
exits 1 and prints `BLOCK: <rule>` for a denied command (stdlib Python, no network).

**Acceptance.** A managed worker of each agent cannot run `Get-ChildItem Env:ORCA*`, `msedge --no-sandbox` or
`Stop-Process -Name msedge`, with or without AIWS installed, and the denial is visible in the Run.

## ORCA-3 — Token use per task and session in Orca's own records

**Problem.** Orca's task and run observations report `usage.status = unavailable`; no token, cache or cost figure is
attached to a task, so no change in how work is delegated can be judged on cost.

**Evidence.** `archive/pre-half-cut:evals/archive/intelligent-routing/adaptive-routing/README.md` ("Token/reasoning/cache and cost fields were not
available in the managed observations examined"); the AIWS Upgrader's evaluation of 2026-11-27 reports
`usage.status = unavailable` (outside this repository, not reproduced here). AIWS 0.9.400 measures it from outside: 101 Orca tasks on
the work machine, input-equivalent p50 918k and p90 4.87M per task (`archive/evals-2026-12:evals/aiws-09400/s2-cost/`).

**AIWS meanwhile.** `tools/token_meter.py tasks` groups a CLI's own transcripts by the task id in the dispatch prompt.
It cannot see what Orca does not write to a CLI transcript and does not cover Antigravity.

**Requested change.** Record each managed session's token use (input, cache write, cache read, output, model) on the
task and the run, from what each CLI already reports (Claude Code `usage`, Codex `token_count`, Antigravity's final
counters), and expose it in `worker-show --json` and the run view.

**Acceptance.** `orca orchestration worker-show --id <task> --json` shows a non-null usage block for a finished
Claude Code and Codex worker, equal to what `tools/token_meter.py` computes from the same transcript.

## ORCA-4 — Per-agent quota that a bot or orchestrator can query

**Problem.** Smart Routing spreads load across Claude, Codex and Antigravity and falls back after a failure, but no
one can ask how much quota an agent has left before choosing it; the fallback is reactive (a worker fails, then
another agent is tried). Codex answers per account home, so one home may be exhausted while another answers.

**Evidence.** `integrations/orca/README.md` ("Codex answers per account home ... check that Codex responds before
routing to it"); `archive/pre-half-cut:evals/archive/intelligent-routing/adaptive-routing/README.md` (account usage snapshots only, not attributable
per task).

**Requested change.** A read-only command (for example `orca agents quota --json`) returning, per agent and account
home, what the provider exposes (remaining share or reset time), or `unknown`.

**Acceptance.** Before `worker-start`, an orchestrator can read the quota state of each agent it may choose.

**State, 2026-11-27 (Orca 1.4.280, checked on the personal PC).** `orca account list --json` answers this for
Claude and Codex: `result.rateLimits.<provider>` holds `session` (5-hour window) and `weekly` with `usedPercent` and
`resetsAt`, plus `status` and `updatedAt`. Smart Routing now names the command
([smart-routing.md](smart-routing.md)). Still open: Antigravity has no figure there, and the answer mixes the quota
with account identities, so a caller must select fields; a quota-only command would close the request.

## ORCA-5 — A bot is not woken by mail about its own changes

**Problem.** A bot that changes an item, a file it watches or a task it owns receives the resulting notification mail
and spends a turn (a full session start) reading its own echo.

**Evidence.** Reported by the bot that operates AIWS daily, in the AIWS Upgrader's evaluation of 2026-11-27
("que el bot no reciba mails de sus propios cambios"); not reproduced in this repository.

**Requested change.** Do not deliver to a bot the notifications caused by its own actions (same session or same bot
identity), or deliver them batched with the next real event.

**Acceptance.** A bot that edits its own item and does nothing else is not woken by that edit.

## ORCA-6 — Watchers that share one chat and a free precheck

**Problem.** Each watcher runs in its own chat; a watcher that finds nothing still pays a full session start (38k-72k
input tokens on the work machine, `archive/evals-2026-12:evals/aiws-09400/s2-cost/`).

**Requested change.** Let several watchers share one chat, and let a watcher declare a precheck command (a script
that exits 0 when there is nothing to do) that Orca runs before waking the model.

**Acceptance.** A watcher whose precheck exits 0 costs no model call.

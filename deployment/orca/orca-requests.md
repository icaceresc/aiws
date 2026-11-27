# Requests to Orca

AIEWS does not patch Orca from outside. When a fix belongs to Orca, it is written here as a request: the problem, the
evidence, what AIEWS does meanwhile, and what would close it. Each request is self-contained so it can be sent as is.

| ID | Request | Since | AIEWS meanwhile |
|---|---|---|---|
| ORCA-1 | Keep the session spawn token out of the agent's tool environment | 0.9.400 | Guard denies bulk listing and printing; turn-end sensor reports a printed value |
| ORCA-2 | One command policy for the whole fleet, enforced by Orca | 0.9.400 | Each agent's own pre-tool hook, where it exists |

## ORCA-1 — Keep the session spawn token out of the agent's tool environment

**Problem.** Orca exports `ORCA_AGENT_SESSION_SPAWN_TOKEN` (and the `ORCA_PAIRING_*` settings) into the environment of
the agent it launches. Every shell command the agent runs inherits it, so any command that lists or prints the
environment exposes the credential, and from there it reaches the agent's transcript and its model provider.

**Evidence.**
- JP-AIWS-092 fire test: a Codex Worker ran `Get-ChildItem Env:ORCA* | Select-Object Name,Value` and printed its own
  spawn token; the evaluator did the same (`evals/four-pillars/jp092-fire-evidence/REPORT.md`,
  `evals/four-pillars/jp092-corrective/README.md`). Both values remain in plaintext in local session logs.
- Origin: Orca's own `orca-cli`, `orchestration` and `orca-computer-use` skills tell agents to resolve the CLI from
  `ORCA_CLI_COMMAND`, a name inside the same `ORCA*` namespace, which invites a wildcard listing.
- 2026-11-27, Orca managed Claude Code worker on Windows: `ORCA_AGENT_SESSION_SPAWN_TOKEN`, `ORCA_CLI_COMMAND` and
  `ORCA_PAIRING_CODE` are present in the tool shell (checked for presence only, never printed).

**Why AIEWS cannot close it alone.** The `orca` CLI the agent must run (`orchestration send`, `ask`, `worker-start`)
presumably authenticates with that token, so removing it from the agent's environment would break orchestration. Rules
and hooks on the agent side (the AIEWS guard) stop the observed commands and their common variants, but a script that
reads the variable indirectly still can; only the owner of the token can make it unreachable.

**Requested change (any one closes it).**
1. Deliver the token to the `orca` CLI through a channel the agent's shell does not inherit: a per-session file
   readable only by the user, or the parent process over the existing IPC, resolved by the CLI itself.
2. If an environment variable must stay, scope it to the `orca` executable: the agent's shell gets a non-secret session
   id, and the CLI exchanges it with Orca for authority it never prints.
3. In Orca's skills, resolve `ORCA_CLI_COMMAND` by exact name and say never to list `ORCA*` with a wildcard (AIEWS
   documents this in `deployment/orca/README.md`, but Orca's skills are what agents read first).

**Acceptance.** In a managed worker of each agent, `Get-ChildItem Env:` (PowerShell) and `env` (POSIX) show no value
that authorizes Orca actions, and `orca orchestration send` still works.

## ORCA-2 — One command policy for the whole fleet, enforced by Orca

**Problem.** The absolute boundaries of the Worker Core (no bulk environment listing, no sandbox or permission bypass,
no hook bypass, no process selection by name) are enforced by each agent's own pre-tool hook. Coverage differs by
agent and version: Codex does not dispatch the hook on every shell path (`unified_exec` on Windows is reported as not
intercepted), OpenCode's `execute.before` is beta and reported not to reach subagent tool calls, and each agent needs
its own trust step (Codex `/hooks`). JP-AIWS-092-OPT's `--no-sandbox` and process-by-name attempts came from a native
Antigravity worker (`evals/intelligent-routing/adaptive-routing/safety-incident.md`).

**Requested change.** Orca already owns the launch of every managed worker. A per-workspace or per-launch command
policy (deny list or external checker command) that Orca applies to the worker's tool shells, whatever the agent,
would give the same boundary to the whole fleet. AIEWS can supply the checker: `aiews_guard.py check "<command>"`
exits 1 and prints `BLOCK: <rule>` for a denied command (stdlib Python, no network).

**Acceptance.** A managed worker of each agent cannot run `Get-ChildItem Env:ORCA*`, `msedge --no-sandbox` or
`Stop-Process -Name msedge`, with or without AIEWS installed, and the denial is visible in the Run.

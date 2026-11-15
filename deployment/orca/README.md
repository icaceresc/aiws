# Orca coordination workflow

Orca is the recommended environment for supervised AIWS multi-agent coordination. It is a runtime, not an agent: a Human starts an Executor Orchestrator, and that agent uses Orca to coordinate Workers. The portable CORE works without Orca; the ChatGPT Plugin neither requires nor includes Orca.

The [Orchestrator Skill](../../skills/aiws-orchestration/SKILL.md), its [Worker routing contract](../../skills/aiws-orchestration/references/worker-routing.md), and [Worker Core](../../worker/aiws-worker.md) remain canonical for delegation, model/effort/session choice, permissions, autonomy, evidence and recovery. This guide adds only what is specific to Orca. Make the Worker Core available to each Worker through its native instruction mechanism or an explicit Job Packet reference; do not maintain another copy here. Environment-specific configuration stays with its approved local owner, following the optional [Environment Adapter pattern](../../worker/environment_adapter.example.md).

## Start a coordinated mission

1. The Human works with a Strategic Orchestrator, for example ChatGPT, to define the outcome, boundaries, Human gates and acceptance evidence.
2. The Human opens Orca and starts a Codex or Claude Code session as Executor Orchestrator with the agreed mission and project context; a ChatGPT conversation alone does not start an Orca agent.
3. The Executor Orchestrator resolves the installed Orca guide, chooses direct work or managed Workers, prepares bounded Job Packets and supervises execution.
4. It verifies Worker evidence, accounts for managed resources, and returns results and unresolved decisions to the Human and, when used, the Strategic Orchestrator.

## Responsibilities and gates

| Participant | Responsibility |
|---|---|
| Human | Authorizes the mission and material decisions; retains final acceptance and release. |
| Strategic Orchestrator (for example, ChatGPT) | Prepares mission, intent, boundaries, acceptance criteria and Human gates; reviews returned evidence with the Human. |
| Executor Orchestrator (for example, Codex or Claude Code) | Turns the mission into bounded Job Packets, chooses execution setup, coordinates Workers or executes a bounded unit, approves operational A2 changes inside the mission, verifies results and returns evidence. |
| Worker (for example, Codex, Claude Code, Antigravity or OpenCode) | Executes only its packet, checks locally, reports evidence and blockers, never accepts its own work globally. |

Each mission records its A2 approver and global acceptor. A3 decisions (architecture, ownership, scope, business, consequential methodology, release) stay with the Human. Material work the executor implements itself needs independent review before acceptance. Neither a native approval prompt nor an Orca completion status grants an AIWS gate or acceptance.

## Prefer managed Workers

When Orca is operational, delegate through Orca-managed Workers so each Task has a visible Run, Task and Dispatch, supervision, and verified release. A native CLI run is not an Orca-managed Worker and must be reported as native. Codex, Claude Code and Antigravity are authorized automatic choices where compatible and available; OpenCode is a Human-selected alternative and is not enrolled in automatic fallback by installation alone.

Use the installed Orca Orchestration skill to resolve the executable and load its version-matched guide (`<resolved-cli> skills get orchestration`). That guide and the current CLI help own commands, lifecycle and recovery; recheck them instead of treating these observations as a permanent API.

- Resolve the executable from `ORCA_CLI_COMMAND` by its exact name. The `ORCA*` namespace also holds a per-session `ORCA_AGENT_SESSION_SPAWN_TOKEN` and pairing settings, so never list it with a wildcard: in JP-AIWS-092 both the evaluator and a Worker printed their spawn tokens that way ([evidence](../../evals/four-pillars/jp092-corrective/README.md)).
- The dispatch preamble's "no subagents or helper workers unless the task asks" and the guide's "add `--model` only if the user named one" are defaults. A Job Packet or active plan step that requires review or delegation is the task asking, and a Human who delegated the setup choice has named it to the Orchestrator.
- Orca 1.4.259: `worker-start --model <id> --effort <level>` applies to new launches; `--effort` requires `--model`, and neither combines with `--terminal` reuse. There is no permission selector: Workers inherit the Human's configured permissions, recorded as observed or UNKNOWN.
- Launch receipts (`--json`, or `worker-show --json --full`) separate requested and effective agent, model and effort. An inherited or null model is not proof of the model used; an existing terminal is not proof of a provider session.
- Antigravity: obtain current slugs with `agy models` and use them verbatim. Some slugs embed a thinking level; do not infer effective effort from the suffix alone. Orca may launch it in a terminal instead of a structured chat; supervise and release it through the same Dispatch.
- Loading repo-canonical Skills or Worker Core explicitly makes a candidate testable without touching an installed stable plugin; report it as repo-based loading, not native plugin discovery.
- If a Task produced a verifiable artifact but its completion command failed, inspect the error once and respect any denial. Record technical result and Dispatch state separately; never impersonate `worker_done` or mark a failed Dispatch successful.

## Delegation and evidence

1. Verify baseline, branch, working tree and runtime capabilities. Name expected candidate changes in review packets. Read-only reviewers may share the candidate checkout; parallel writers need explicit file ownership and isolation. A branch does not isolate external effects or filesystem access.
2. Send a self-contained Job Packet with source owners, allowed reads and writes, autonomy, observable acceptance, checks, stop conditions and reporting channel. Do not implicitly authorize configuration or credential inspection.
3. Track Run, Task, Dispatch and agent handle with requested and effective settings, elapsed time and its boundary, approvals, failures, corrections and consumption when observable. Use the question channel for blockers.
4. Verify objective, scope, results, side effects and information preservation from artifacts, checks and the Worker's tool trace; a Worker report is evidence, not acceptance, and can omit actions.
5. After settlement, reuse, retain only when requested, or release each resource and verify it. Silence, a timeout or lost connectivity does not prove termination. Return results and the Human gate without merging, pushing or deploying unless separately authorized.

## Observed limits and fallback

- OpenCode 2 managed A0: Run `run_bcd989395a1f`, Task `task_7a5e15511eaf` succeeded; Worker `ctx_36c8c453437b` observed `exited` and `released`, reporting `opencode-go/kimi-k2.7-code`. Effective permission mode was not verified.
- Evaluations exposed incomplete launch metadata, model self-report disagreeing with the terminal UI, interactive approvals, broad native permissions during A0 work, a Worker reading outside its packet, startup blocked by a CLI update prompt, and extra coordination to deliver detailed findings.
- A native Antigravity `gemini-3.8-flash-low` Worker, blocked by a browser sandbox, attempted `--no-sandbox` and stopped Edge processes by name, and omitted both from its report ([incident](../../evals/intelligent-routing/adaptive-routing/safety-incident.md)). Check Worker traces with `evals/four-pillars/check_trace.py`; a prohibited attempt fails the Task regardless of its artifact.
- Token and monetary consumption were not comparable across agents. A shell check's duration excludes model reasoning; judge delegation by total cost through verification, rework and cleanup.

If Orca is unavailable before dispatch, execute directly or deliver the canonical Job Packet manually within the same authority and permissions, and report that Orca provenance and lifecycle accounting are unavailable. If a dispatched attempt becomes unreachable, establish its state before replacement work; do not duplicate active work.

The package builders select their inputs explicitly and exclude deployment files; this workflow adds no Orca dependency, hook or automatic launcher to the portable Skills or Worker Core.

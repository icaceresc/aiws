# AIWS in Orca

[Orca](https://github.com/stablyai/orca) is AIWS's official home and primary channel. Orca is a runtime, not an agent: it launches the agent CLIs (Claude Code, Codex, Antigravity), and each of them loads the native AIWS plugins and AIWS instructions that `aiws_setup.py` installed. So every Orca bot, orchestrator and worker gets AIWS with no Orca-specific code. The instruction file stays portable: it works the same without Orca.

```text
Human (CEO: decides, is responsible)
  └─ Head of Engineering (an Orca bot: matures ideas, writes the task prompt, answers gates)
       ├─ by default (fast lane): one agent does the task directly
       └─ or, only for hours of work or parallel parts: a Project coordinating agent (decides how many Workers)
            └─ Workers (Claude Code, Codex, Antigravity)
   ◀── reports flow back up, with evidence ──
```

The [Skill](../../skills/aiws-orchestration/SKILL.md), its [worker routing](../../skills/aiws-orchestration/references/worker-routing.md) and [AIWS instructions](../../worker/aiws-worker.md) stay canonical for delegation, routing, autonomy, evidence and recovery. This guide adds only what is specific to Orca; environment-specific values stay with their local owner (the optional [Environment Adapter](../../worker/environment_adapter.example.md)).

## Set up

1. Install AIWS on the workstation with one command: `python -B tools/retain_previous_plugins.py -- python -B deployment/setup/aiws_setup.py install --orca-bot <name>|none` (or tell your agent "Install AIWS"; it follows [INSTALL.md](../../INSTALL.md)). It applies every detected agent, applies Codex in each Orca-managed Codex home (Orca launches Codex with its own account home), verifies every home, and ends with the steps only you can do and how to check. Setup lists your bots (`orca bot list`) and your agent asks which one becomes your Head of Engineering; it never defaults to all bots. Orca needs no other AIWS step: its agents are the same CLIs. [INSTALL.md](../../INSTALL.md#what-install-does-manual-fallback) keeps the manual step-by-step sequence as a fallback.
2. **Codex:** trust the `aiws-continuity` hooks with `/hooks` in the home Orca uses, then run the printed `verify` command. Codex asks again after every update that changes a plugin file because the approval is tied to the plugin's contents. While that home needs trust, `verify` shows `trust:codex` as `MANUAL` and the hooks stay silent. If usage is unknown, `verify` flags any untrusted home as potentially relevant. Homes marked inactive can wait.
3. The Head of Engineering is installed by `install --orca-bot <name>`; to adopt it by hand or create a new bot, see the [Head of Engineering](companion/README.md) guide.

Orca plugins (TypeScript panels) and automations are optional and not required by AIWS.

## The three roles

The default is the fast lane: one agent does the task directly from a 3 to 5 line task prompt (goal, done criterion, what not to touch, what to report). The coordinating agent is for hours of work or work that splits into parallel parts, and it decides how many Workers. Cross-family independent review is for risk only: public code, security, data, anything irreversible. The guard, the checks, CI and the Human's decisions stay in every lane.

| Role | Where it lives | Does | Never |
|---|---|---|---|
| Head of Engineering | An Orca bot (`~/.orca/bots/<name>/`) | Matures the idea with the Human; writes the task prompt; puts each decision on an item with Needs-you buttons; after GO, delegates one agent to do the task directly (fast lane, the default) or, instead and only for hours of work or parallel parts, a coordinating agent; answers the coordinating agent's gate `ask`s within the task prompt's authority and escalates Human-level decisions to the Human; reviews reports against evidence | Executes the work; accepts a report as proof |
| Project coordinating agent (only when delegated) | An Orca worker started by the Head of Engineering | Decides how many Workers; records `project/plans/<mission>.md`; spawns and supervises Workers; verifies evidence; asks gates; closes with one `worker_done` | Handles bot items; expands scope |
| Worker | An Orca worker started by the coordinating agent (when there is one) | Executes its bounded task prompt, checks locally, reports evidence | Accepts its own work globally |

Profile and task prompt: [companion/](companion/README.md) and [head-of-engineering.md](../../skills/aiws-orchestration/references/head-of-engineering.md). Coordinating agent loop: [orca-loop.md](../../skills/aiws-orchestration/references/orca-loop.md). Smart Routing: [smart-routing.md](smart-routing.md) (concrete table) and its [portable form](../../skills/aiws-orchestration/references/worker-routing.md#smart-routing-table).

Each mission records who approves material changes and who accepts globally. Architecture, ownership, scope, business, methodology and release stay with the Human. Neither a native approval prompt nor an Orca completion status grants an AIWS gate or acceptance.

## Prefer managed Workers

Delegate through Orca-managed workers so each Task has a visible Run, Task and Dispatch, supervision and verified release. A native CLI run is not an Orca-managed Worker and must be reported as native. Claude Code, Codex and Antigravity are authorized automatic choices where available.

Use the installed Orca Orchestration skill to resolve the executable and load its version-matched guide (`<resolved-cli> skills get orchestration`). That guide and the current CLI help own commands, lifecycle and recovery; recheck them instead of treating these observations as a permanent API.

- Resolve the executable from `ORCA_CLI_COMMAND` by its exact name. The `ORCA*` namespace also holds a per-session `ORCA_AGENT_SESSION_SPAWN_TOKEN` and pairing settings, so never list it with a wildcard: in an earlier evaluation both the evaluator and a Worker printed their spawn tokens that way ([evidence](https://github.com/icaceresc/aiws/blob/archive/pre-half-cut/evals/archive/four-pillars/jp092-corrective/README.md)).
- The dispatch preamble's "no subagents or helper workers unless the task asks" and the guide's "add `--model` only if the user named one" are defaults. A task prompt or plan step that requires review or delegation is the task asking, and a Human who delegated the setup choice has named it to the coordinating agent.
- `worker-start --model <id> --effort <level>` applies to new launches; `--effort` requires `--model`, and neither combines with `--terminal` reuse. There is no permission selector: Workers inherit the Human's configured permissions, recorded as observed or UNKNOWN.
- Launch receipts (`--json`, or `worker-show --json --full`) separate requested and effective agent, model and effort. An inherited or null model is not proof of the model used; an existing terminal is not proof of a provider session.
- Antigravity: obtain current slugs with `agy models` and use them verbatim; some slugs embed a thinking level. Orca may launch it in a terminal instead of a structured chat; supervise and release it through the same Dispatch.
- If a Task produced a verifiable artifact but its completion command failed, inspect the error once and respect any denial. Record the technical result and the Dispatch state separately; never impersonate `worker_done`.

## Delegation and evidence

1. Verify baseline, branch, working tree and runtime capabilities. Read-only reviewers may share the checkout; parallel writers need explicit file ownership (and never `git add -A`) or isolation. A branch does not isolate external effects.
2. Send a self-contained task prompt: source owners, allowed reads and writes, autonomy, observable acceptance, checks, stop conditions, report. Do not implicitly authorize configuration or credential inspection.
3. Track Run, Task, Dispatch and handle with requested and effective settings. Use `ask` for blockers; Orca wakes the asker with the answer, so do not poll.
   When you ask the Human a question, record the current state and end your turn. The task resumes when the Human replies.
4. Verify objective, scope, results, side effects and information preservation from artifacts, checks and the Worker's tool trace. A report is evidence, not acceptance, and can omit actions. Since 0.9.400 the declared files, commits, push, pull request, checks and guard events are compared mechanically with Git, the remote and GitHub first (`aiws_report.py check`, beside the memory CLI; [orca-loop.md](../../skills/aiws-orchestration/references/orca-loop.md) step 6).
5. After settlement, reuse, keep only when requested, or release each resource and verify it. Silence or a timeout does not prove termination. Do not merge, push or deploy unless separately authorized.

## Observed limits and safety

- Evaluations exposed incomplete launch metadata, model self-report disagreeing with the terminal UI, interactive approvals, broad native permissions during read-only work, a Worker reading outside its task prompt and startup blocked by a CLI update prompt.
- A native Antigravity Worker blocked by a browser sandbox attempted `--no-sandbox` and stopped Edge processes by name, and omitted both from its report ([incident](https://github.com/icaceresc/aiws/blob/archive/pre-half-cut/evals/archive/intelligent-routing/adaptive-routing/safety-incident.md)). Check Worker traces with `evals/four-pillars/check_trace.py`; a prohibited attempt fails the Task regardless of its artifact. Since 0.9.400 the AIWS guard denies those commands before they run ([continuity README](../../deployment/continuity/README.md#aiws-guard-09400)); what only Orca can close is in [orca-requests.md](orca-requests.md).
- Codex answers per account home: the system account may be out of quota while Orca's managed account still answers. Check that Codex responds before routing to it and keep a fallback (Claude).
- Token and monetary consumption were not comparable across agents; judge delegation by total cost through verification, rework and cleanup.

If Orca is unavailable before dispatch, work directly or deliver the task prompt manually within the same authority, and report that Orca provenance and lifecycle accounting are unavailable. If a dispatched attempt becomes unreachable, establish its state before replacement work; never duplicate active work.

The package builders select their inputs explicitly and exclude deployment files: this guide adds no Orca dependency, hook or launcher to the portable Skills or AIWS instructions.

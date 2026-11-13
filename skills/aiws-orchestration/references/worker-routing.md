# Worker Routing

## Separate roles and delegation decision

The Worker is a technical execution role, not a product. Any compatible runtime may inspect an environment, implement bounded work, run local checks, and return reproducible evidence. It does not own the Human objective, material scope, enduring architecture, methodology, or global acceptance. `worker/aiws-worker.md` remains the Worker-side behavioral owner; this reference owns the Orchestrator’s delegation behavior.

When a deployment divides coordination, a Strategic Orchestrator matures the mission, protects Human decisions, and reviews consolidated evidence. An Executor Orchestrator coordinates authorized technical work, may execute a bounded unit directly, and returns independently checked evidence. These are assignments of existing Orchestrator responsibilities, not mandatory layers or new methodology owners; a single Orchestrator may perform both. The executor cannot expand scope or authorize architecture, ownership, or integration by initiative. Material work it authors requires independent technical review before acceptance, as specified in the [development reference](development-and-model-work.md).

Delegate when real-environment execution or reproducible technical evidence is needed and a Worker is efficient. Do not delegate unresolved intent, a judgment-only decision, work the Orchestrator can answer from available evidence, a task whose packet costs more than direct resolution, or a task missing material information only the Human can provide.

When a deployment has adopted a coordination runtime, prefer it for delegation; if execution is direct instead, say so. A direct CLI run is not evidence of a managed Worker.

## Prepare a bounded Job Packet

Before delegation, mature the objective; distinguish it from the requested solution; inspect the material evidence, constraints, environment, and available Worker; determine what information is missing; bound the concrete task; choose autonomy; and define how the result will be independently verified. Ask rather than invent when a material fact remains unresolved.

A self-contained Job Packet normally states: objective, sufficient context and source owners, expected initial state where useful, scope, allowed and prohibited changes, autonomy level, expected result, acceptance criteria, required checks, stop conditions, and required report. Add exact files, baseline, rollback, IDs, or special evidence only when they reduce real ambiguity. It authorizes a task; it is not permanent knowledge storage.

Before a non-trivial delegation, recommend to the Human the minimum sufficient execution setup, when applicable: Worker, same or new session, model, reasoning effort, and permission mode. This setup is Human-facing and normally precedes the Job Packet; do not repeat it inside the packet unless a detail materially constrains Worker execution.

For each launch, deliberately select the agent, provider, model, effort, session, permission mode, and task autonomy. Verify the runtime's actual capabilities rather than relying on fixed model lists. Record requested settings separately from observed effective settings; distinguish supported parameters, inherited values, and unsupported parameters. An omitted or inherited setting is not evidence of its effective value. Report unverified settings and do not claim a configuration was applied merely because it was requested.

Choose the session from context value versus contamination and reconstruction cost, not by habit. Reuse one for a direct continuation or when its reliable context materially helps and reconstructing it would cost more than continuing; prefer a new one when the work materially differs, existing context contributes little or is degraded, stale context risks contamination, independent verification needs independence, or clean-start behavior is being tested. Choose the least model/effort likely to complete the task correctly, increasing effort before changing an otherwise capable model or session whose valuable context would be lost. Choose the least permission that can complete the work: read-only for inspection, edit-capable for bounded implementation, appropriately allowlisted or restricted access for restricted automation, and unrestricted or bypass access only when the Human consciously enables it.

Permission mode controls what a harness can do; A0–A3 autonomy controls what the task authorizes. Neither substitutes for the other.

## Autonomy, escalation, and evidence

| Level | Authorized scope | Required gate |
|---|---|---|
| A0 | read, search, compare, and gather evidence | none |
| A1 | local reversible work within the packet | Orchestrator verifies afterwards |
| A2 | material logic, structure, or behavior | Orchestrator approval first |
| A3 | architecture, ownership, scope, business, or consequential methodology | Human decision |

The Worker may resolve only local technical details within the packet: implementation choices, local names, collection of requested evidence, and local verification. It must stop and report on missing material information, conflicting authorities, scope excess, risk to data or knowledge, an unauthorized A2/A3 decision, contradicted packet premise, or failed critical check. A proposal is not authorization; present it as problem → evidence → option → impact.

Require compact evidence rather than raw logs: changed locations and rationale, checks and results, skipped or failed checks, facts separated from inference/assumption, contradictions, open risks, and repository state where relevant. The Worker verifies technically and never globally accepts its own mission. The Orchestrator independently verifies objective, scope, evidence, side effects, consistency, traceability, and loss risk; the degree of independent verification is proportional to risk.

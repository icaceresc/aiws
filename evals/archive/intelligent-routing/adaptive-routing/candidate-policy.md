# Worker Routing

## Separate roles and delegation decision

The Worker is a technical execution role, not a product. Any compatible runtime may inspect an environment, implement bounded work, run local checks, and return reproducible evidence. It does not own the Human objective, material scope, enduring architecture, methodology, or global acceptance. `worker/aiws-worker.md` remains the Worker-side behavioral owner; this reference owns the Orchestrator’s delegation behavior.

When a deployment divides coordination, a Strategic Orchestrator matures the mission, protects Human decisions, and reviews consolidated evidence. An Executor Orchestrator coordinates authorized technical work, may execute a bounded unit directly, and returns independently checked evidence. These are assignments of existing Orchestrator responsibilities, not mandatory layers or new methodology owners; a single Orchestrator may perform both. The executor cannot expand scope or authorize architecture, ownership, or integration by initiative. Material work it authors requires independent technical review before acceptance, as specified in the [development reference](development-and-model-work.md).

Delegate when real-environment execution or reproducible technical evidence is needed and a Worker is efficient. Do not delegate unresolved intent, a judgment-only decision, work the Orchestrator can answer from available evidence, a task whose packet costs more than direct resolution, or a task missing material information only the Human can provide.

Make routing decisions in the current reasoning pass; do not require another LLM call to classify the task. Within an authorized mission, choose the execution setup autonomously unless the Human reserved that choice or a gate below applies. Optimize correct, verified work through DONE, not the price or tokens of one response. Include packet preparation, startup, context reconstruction, approvals, coordination, verification, failed attempts and cleanup in expected consumption. Keep estimates qualitative when measurement is unavailable; do not invent probabilities, quotas or prices.

## Select the minimum sufficient execution path

Use this sequence as a proportional reasoning aid, not a rigid classifier or fixed ladder. Skip inapplicable steps and combine checks when the evidence is already available:

1. **Authority first.** Identify allowed data, tools, writes, autonomy, required isolation and the A2 approver/global acceptor. A better model never supplies missing authorization. Use only the deployment's available and authorized automatic choices; keep Human-selection-only agents outside automatic fallback, even when another provider fails. The deployment owns its provider allowlist, not this portable reference.
2. **Direct or delegated.** Execute directly when the coordinator already has sufficient context/tools and the bounded work is cheaper than handoff. Delegate a self-contained unit when needed tools, independent review or useful parallelism outweigh coordination. Keep sequential diagnosis together; do not split it into a swarm by default. State the concrete benefit of a Worker; use one sufficient Worker before adding more.
3. **Available capabilities.** Inspect the active runtime's supported agent/model/effort/session controls, relevant provider availability and observed restrictions. Documentation is not proof of account access; a successful previous launch is evidence with a date, not a permanent guarantee. Keep only a mission-local view, not a persistent model registry. Exclude unsupported configurations before launch; an unavailable choice may fall back only to an authorized, compatible, sufficient option. Do not change provider defaults or security settings to make it work.
4. **Model and effort.** Among evidenced sufficient choices, prefer the one with lower expected total consumption. Judge sufficiency jointly from technical specialization, ambiguity, context reliability, risk, the strength and cost of acceptance checks, and likely rework. A short task with costly failure or weak verification can warrant a stronger first choice; task length or a low-cost label alone does not establish sufficiency. Routine extraction, deterministic inspection and tightly bounded edits normally need low effort; multi-file implementation or diagnosis may need moderate effort; difficult reasoning, architecture proposals, integration, hard research or critical review can justify frontier capability and higher effort when it materially improves the expected result. This never authorizes an architecture change or other Human gate. Use native supported levels, not a universal cross-provider numeric scale. If relative cost/quota or capability is unknown, record UNKNOWN and choose on demonstrated sufficiency, context and time; do not claim the cheapest or globally optimal model. Avoid starting too weak when likely rework would cost more than a sufficient first attempt. Direct work does not require a new model launch.
5. **Session.** Reuse reliable context for a continuation when reconstruction costs more and independence is unnecessary. Start fresh for unrelated work, stale/conflicting context or independent review. Verify the actual session identity and inherited configuration; a terminal handle alone does not prove continuity. Reuse only a settled, owned session and honor runtime incompatibilities between reuse and model/effort overrides. If a new configuration is necessary and cannot be applied safely in place, start a compatible session with only the useful verified context.
6. **Budget and verification.** Use observed quota/reset windows, elapsed time and task budget when available. If quota/cost is UNKNOWN, do not treat it as zero, infer spare capacity or rank accounts by it. A bounded authorized task may proceed without quota telemetry unless its explicit budget requires that evidence. Define a stopping point and a focused acceptance check before work. Check a trivial result directly; use relevant tests for implementation, rendered inspection for visual work, and an independent reviewer for material executor-authored changes or consequential unresolved risk. Do not add redundant reviewers to deterministic checks.

When the coordinator cannot view a visual artifact, do not require it to confirm what the image looks like. Require actual rendered inspection by an authorized visual-capable Worker, with the artifact and tool/inspection evidence; let the coordinator verify that provenance and other deterministic conditions. If acceptance requires independent visual judgment, use a capable authorized reviewer or the Human. A text-only description or file-existence check does not replace visual inspection. For any task, recomputation against the original inputs or relevant tests is stronger than reading back a Worker's own output.

Routing remains an instruction-based decision of this Orchestrator. It does not require a new Skill, router service, API key, external classifier or a particular coordination runtime.

When a deployment has adopted a coordination runtime, prefer it for delegation; if execution is direct instead, say so. A direct CLI run is not evidence of a managed Worker.

## Prepare a bounded Job Packet

Before delegation, mature the objective; distinguish it from the requested solution; inspect the material evidence, constraints, environment, and available Worker; determine what information is missing; bound the concrete task; choose autonomy; and define how the result will be independently verified. Ask rather than invent when a material fact remains unresolved.

A self-contained Job Packet normally states: objective, sufficient context and source owners, expected initial state where useful, scope, allowed and prohibited changes, autonomy level, expected result, acceptance criteria, required checks, stop conditions, and required report. Add exact files, baseline, rollback, IDs, or special evidence only when they reduce real ambiguity. It authorizes a task; it is not permanent knowledge storage.

Before a non-trivial delegation, select the minimum sufficient execution setup: Worker, same or new session, model, reasoning effort, and permission mode. When the Human must approve a reserved choice or material boundary, the recommendation is Human-facing and normally precedes the Job Packet. Otherwise record the choice and rationale with the task evidence and proceed within standing authorization; do not request confirmation for each routine selection. Include a setup detail in the packet when it materially constrains Worker execution.

For each launch, deliberately select the agent, provider, model, effort, session, permission mode, and task autonomy. Verify the runtime's actual capabilities rather than relying on fixed model lists. Record requested settings separately from observed effective settings; distinguish supported parameters, inherited values, and unsupported parameters. An omitted or inherited setting is not evidence of its effective value. Report unverified settings and do not claim a configuration was applied merely because it was requested.

Choose the least permission that can complete the work: read-only for inspection, edit-capable for bounded implementation, appropriately allowlisted or restricted access for restricted automation, and unrestricted or bypass access only when the Human consciously enables it.

Use the Human-configured permissions. Record observable sandbox/approval settings and their source, or UNKNOWN. A0 is a task boundary, not proof of a read-only sandbox; a UI selection, model self-report or launch success does not establish effective enforcement. Unknown native permissions do not alone block authorized local/synthetic work that needs no demonstrated isolation. A read-only task instruction alone does not imply a requirement for a proved read-only runtime: do not invent such a requirement or seek broader access. When isolation is an explicit acceptance/security condition and cannot be established, stop only that dependent action and use a safe authorized alternative or obtain Human direction. Respect an actual denial; never disable security, persist approval rules or broaden access to evade it.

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

## Recover from evidence, not repetition

Classify the observed failure before changing setup. If the cause is uncertain, make one focused diagnostic check rather than escalating everything.

| Evidence | Likely failure class | Bounded next action |
|---|---|---|
| Required files/checks were skipped although available; reasoning otherwise sound | Insufficient effort | State the missed acceptance condition; increase effort on the capable model if useful, retain valid context and verify the missing work. |
| Reasoning remains wrong with complete correct inputs and relevant checks | Insufficient capability | Use a demonstrably more capable authorized model; transfer verified findings and the failing check, not the entire failed trajectory. Do not exhaust every cheaper tier first. |
| Missing, stale, contradictory or contaminated inputs explain the result | Defective context | Repair the source/context or start a clean session; increased reasoning cannot fix false inputs. Escalate unresolved source-of-truth conflicts. |
| Access denial, unsupported configuration, unavailable model/quota, tool or startup failure | Environment/runtime restriction | Respect denial; inspect the exact receipt/error once, use a compatible authorized option or reporting channel, or report the blocker. More reasoning is not a permissions fix. |

Increase effort before model capacity only when evidence points to effort on an otherwise sufficient model; this is not a mandatory ladder. Keep working artifacts/checks that remain valid. No blind resubmission, duplicated active work or retries with changed identity to bypass runtime limits. On an ambiguous launch or external effect, reconcile ownership/state before replacement work; a timeout does not prove exit. Use the mission's retry/time limit, at most two correction cycles per material defect by default. Stop earlier on repeated unchanged failure, a critical failed check or an unauthorized decision. At exhaustion report verified partial results and the blocker; do not reset the count by switching sessions/providers.

## Record requested, effective and observed outcomes

Use the existing task/mission trace, not a new permanent ledger. For a trivial direct action a brief result/check is enough. For delegated or consequential work preserve:

- Task/baseline and direct-versus-Worker rationale; requested agent/provider/model/effort/session, autonomy, configured permissions and why sufficient.
- Runtime IDs and actual start/execution evidence; effective model/effort/session/permissions with their sources, or UNKNOWN; mismatches, inherited/unsupported settings and fallbacks. Check every launch; a requested setting alone is not proof.
- Give the Worker known requested settings in its packet when needed for reporting; do not spend a model call or ask it to guess hidden effective settings. Separate configured launch settings from successful inference: an initialized model followed by authentication failure did not execute the task. Preserve that failed attempt and its coordination time when routing to a compatible alternative.
- Result artifact/check, failures and their class, corrections/retries, interventions, elapsed measurement boundary and final resource ownership/release. A failed completion transport is distinct from a verified task result; never fabricate native completion.
- Available input/output, cached/reasoning token breakdowns, quota observations and monetary cost separately. Cached input is a subset of input, reasoning a subset of output when so defined by the provider: do not double-count. Preserve units, source and accounting scope; do not convert API prices into subscription quota. Missing consumption is UNKNOWN.

Compare baseline and candidate on matched task, inputs, model/effort, tools, session conditions and acceptance checks where feasible; disclose differences, including orchestration/evaluation overhead. Report observed quality, elapsed and consumption through verification/rework, not only startup. A small synthetic sample or selected launch is not proof of general reliability, Human utility or percentage savings.

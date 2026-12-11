# Worker Routing

## Decide whether to delegate

The Worker is a technical execution role, not a product; `worker/aiews-worker.md` owns Worker-side behavior and this reference owns the Orchestrator's delegation. A deployment may split coordination into a Strategic Orchestrator, which matures the mission and protects Human decisions, and an Executor Orchestrator, which coordinates authorized technical work or executes a bounded unit directly. These are assignments of the same responsibilities, not mandatory layers; one Orchestrator may do both. The executor cannot expand scope or authorize architecture, ownership or integration. Material work it authors requires independent technical review before acceptance, as the [development reference](development-and-model-work.md) specifies. In Orca the strategic layer is the [Strategic Companion](strategic-companion.md) and the executor is the Project Orchestrator ([Orca loop](orca-loop.md)).

Direct execution is a first-class path. Do the work yourself when you already have the context and tools and a handoff would cost more than it saves. Delegate a self-contained unit when real-environment execution, a different capability, independent review or useful parallelism improves the verified result or total time after packet, startup, supervision, verification and cleanup costs. Use one sufficient Worker before adding more; keep sequential diagnosis in one place rather than splitting it into a swarm. Never delegate unresolved intent, a judgment-only decision, or a task missing information only the Human can provide.

Make routing decisions in your current reasoning pass, without another classifier call, router service or registry. Within an authorized mission, choose the setup autonomously unless the Human reserved that choice. When the Human delegated it, a runtime guide's default to use only an agent or model the user named does not apply: choose among the options the runtime actually offers and record the rationale. Optimize correct, verified work through DONE, not the price of one response.

## Choose the setup

1. **Authority.** Identify allowed data, tools, writes, autonomy, required isolation, the A2 approver and the global acceptor. A better model never supplies missing authorization. Use only the deployment's authorized automatic choices; keep Human-selection-only agents out of automatic fallback.
2. **Capability.** Check the runtime's actual agents, models, effort levels, session controls and observed restrictions. Documentation or a past launch is dated evidence, not proof of current access. Keep a mission-local view, not a persistent model registry, and do not change provider defaults or security settings to make a choice work.
3. **Model and effort.** Among choices evidenced as sufficient, prefer the lower expected total consumption including likely rework. A stronger model can cost less per valid result: routine extraction or tightly bounded edits usually need little effort, while multi-file implementation, diagnosis, hard research, integration or critical review can justify a frontier model and higher effort. Never fix one tier for everything. Use each provider's native levels; when relative cost or capability is unknown, record UNKNOWN and choose on demonstrated sufficiency.
4. **Session.** Reuse a reliable, settled session you own when reconstruction costs more and independence is unnecessary; start fresh for unrelated work, stale or conflicting context, or independent review. Verify the actual session identity; a terminal handle alone does not prove continuity.
5. **Budget and acceptance.** Use observed quota, reset windows, elapsed time and task budget when available; UNKNOWN quota is not zero or spare capacity. Fix a stopping point and a focused acceptance check before work: direct check for trivial results, relevant tests for implementation, rendered inspection for visual work, independent review for material executor-authored changes. Do not add redundant reviewers to deterministic checks.

When the coordinator cannot view a visual artifact, require actual rendered inspection by an authorized visual-capable Worker with tool evidence, or the Human; a text description or file-existence check does not replace it. Recomputation against original inputs or relevant tests is stronger than reading back a Worker's own output.

When a deployment has adopted a coordination runtime, prefer it for delegation and record its run, task and dispatch identities; if execution is direct or through a native CLI instead, say so. A direct CLI run is not evidence of a managed Worker.

## Prepare a bounded Job Packet

Mature the objective and bound the task before delegating; ask rather than invent when a material fact is unresolved. A self-contained Job Packet normally states objective, sufficient context and source owners, scope, allowed and prohibited changes, autonomy, expected result, acceptance criteria, required checks, stop conditions and report. Add exact files, baseline, rollback or IDs only when they reduce real ambiguity. A Job Packet authorizes a task; it is not knowledge storage. For a small task, a few precise lines are a complete packet.

Record the chosen agent, provider, model, effort, session, permission mode and autonomy with their rationale in the task evidence and proceed within standing authorization; a recommendation precedes the Job Packet only when the Human reserved that choice or a material boundary applies. Record requested settings separately from observed effective settings; an omitted, inherited or merely requested setting is not evidence of its effective value.

Choose the least permission that completes the work: read-only for inspection, edit-capable for bounded implementation, restricted access for restricted automation, and unrestricted or bypass access only when the Human consciously enables it. Use the Human-configured permissions and record observed sandbox and approval settings with their source, or UNKNOWN. A0 is a task boundary, not proof of a read-only sandbox; unknown enforcement alone does not block authorized local or synthetic work that needs no demonstrated isolation. When isolation is an explicit acceptance or security condition and cannot be established, stop only that dependent action and use a safe authorized alternative or obtain Human direction. Respect an actual denial: neither coordinator nor Worker may disable a sandbox, bypass hooks or approvals, persist approval rules, alter native policy, act on processes it did not start, or broaden access to evade it. Permission mode controls what a harness can do; A0–A3 autonomy controls what the task authorizes.

## Autonomy and verification

Autonomy levels are defined in the Worker Core: A0 inspection; A1 local reversible work verified afterwards; A2 material logic, structure or behavior approved first; A3 architecture, ownership, scope, business or consequential methodology decided by the Human. Within its packet a Worker resolves local technical details itself, and must stop and report on missing material information, conflicting authorities, scope excess, risk to data or knowledge, an unauthorized A2/A3 decision, a contradicted premise or a failed critical check, as problem → evidence → option → impact. A proposal is not authorization.

The Worker verifies technically and never globally accepts its own mission. The Orchestrator verifies objective, scope, evidence, side effects, consistency, traceability and loss risk in proportion to risk. Verify consequential Worker actions from the tool trace or recomputation, not from self-report alone: a report can omit a prohibited action. Any boundary-bypass attempt is a material failure even when the artifact succeeds; record it, stop that line of work and report possible effects as UNKNOWN. Require compact evidence: changed locations and rationale, checks and results, skipped or failed checks, facts separate from inference, contradictions, open risks and repository state.

## Recover from evidence, not repetition

Classify the failure before changing the setup; if the cause is uncertain, make one focused diagnostic check.

| Evidence | Likely failure class | Bounded next action |
|---|---|---|
| Available files or checks were skipped; reasoning otherwise sound | Insufficient effort | Name the missed acceptance condition; raise effort on the capable model if useful and keep valid context. |
| Reasoning stays wrong with complete, correct inputs and relevant checks | Insufficient capability | Move to a demonstrably more capable authorized model with the verified findings and failing check, not the whole failed trajectory. Do not exhaust every cheaper tier first. |
| Missing, stale, contradictory or contaminated inputs explain the result | Defective context | Repair the source or packet, or start a clean session; more reasoning cannot fix false inputs. Escalate unresolved source-of-truth conflicts. |
| Access denial, unsupported configuration, unavailable model or quota, tool or startup failure | Environment/runtime restriction | Respect the denial; inspect the exact error once, then use a compatible authorized option or report the blocker. More reasoning is not a permissions fix. |

Escalation is not a mandatory ladder. Keep artifacts and checks that remain valid. No blind resubmission, duplicated active work or identity changes to bypass runtime limits; on an ambiguous launch or external effect, reconcile ownership and state first, since a timeout does not prove exit. Allow at most two correction cycles per material defect unless the mission sets another limit, and stop earlier on an unchanged repeated failure, a critical failed check or an unauthorized decision. At exhaustion, report verified partial results and the blocker; switching session or provider does not reset the count.

## Record what happened

Use the existing task trace, not a new permanent ledger; for a trivial direct action a brief result and check is enough. For delegated or consequential work record: the direct-versus-Worker rationale; requested and effective agent, model, effort, session and permissions with sources or UNKNOWN; runtime identities and launch evidence; result, checks, failure classes, retries, Human interventions, elapsed time with its boundary, and final resource release; and observable consumption. Keep input, cached input, output, reasoning tokens, quota and money separate, with units and source, without double-counting subsets or converting API prices into subscription quota; missing consumption is UNKNOWN. A failed completion transport is distinct from a verified task result; never fabricate native completion.

When comparing policies or setups, match task, inputs, model, effort, tools and acceptance checks where feasible and disclose differences and overhead. A small synthetic sample is not proof of general reliability, Human utility or savings.

## Smart Routing table

A maintained **heuristic**, not a measured optimum: a defensible first choice that the rules above override with evidence (capability, quota, sufficiency, rework). Savings and optimality are unmeasured. This table is provider-neutral and complete on its own: take agent, model and effort identifiers from the runtime's own listings and never invent one. The concrete agents, model ids and flags of a deployment are maintained in the AIWS repository (for Orca: [smart-routing.md](https://github.com/icaceresc/aie-ws/blob/main/integrations/orca/smart-routing.md)). Never route to a model its provider lists as retired or leaving.

**Default = the minimum sufficient setup for the task.** Start at the smallest model and effort that can complete the task and raise one step only on evidence (a failed acceptance check, a capability failure with complete inputs): effort first on the same model, then the next model of the same family. A role never fixes a tier: orchestrating, coordinating and reviewing do not by themselves need the strongest model, and a stronger model is never the first answer.

| Task | Default setup | Effort | Session |
|---|---|---|---|
| Strategic companion chat | The strategic agent's own model (the Human's choice) | its own | Long-lived: the strategic agent's own |
| Project orchestration (one mission) | Mid-tier general model | medium; high when the mission has several gates, several repositories or parallel Workers | New per mission, kept open until closed |
| Ordinary implementation (bounded, multi-file) | Mid-tier coding model, from the provider with the most headroom | medium; high for a hard diagnosis | Reuse for the same context and worktree |
| Mechanical broad edits (rename, formatting, replace) | Small or fast model | low | New; disjoint file ownership if parallel |
| Docs and translation | Mid-tier model, or a small one for a first draft | medium | Reuse across the documents of one mission |
| Bulk reading, summaries, research | The provider with the most spare quota, small or fast model | low–medium | New per set; small packets |
| Images | An agent whose image tool returned an image in a synthetic probe; image capacity can be separate from the text quota | low | New per asset set |
| Independent review | **A different agent family from the author**, mid-tier model | medium; high for a material multi-file diff; the strongest setup only for a named high-risk case | Always new; read-only; gets the diff and criteria, not the author's reasoning |
| Quick lookup or small question | Smallest sufficient model, or answer directly | low | New and short |
| Free or low-cost bulk | A Human-selected free or low-cost agent; never automatic fallback | model default | New; small packets |

**Strongest model, only for named high-risk cases.** (1) Irreversible or data-risky work, migration, or security-sensitive code, and its independent review; (2) drafting an A3 decision (architecture, ownership, methodology) for the Human; (3) a capability failure: a cheaper setup, with complete inputs and relevant checks, failed the acceptance check after one correction cycle. The highest effort levels need the approval of the Orchestrator's approver (the Strategic Companion in Orca, else the Human) and a recorded reason. A provider's selective top model with its own quota window (a consultant model) is used only for one focused, read-only question on a hard problem or a second opinion on an A3 draft: never a default, a role or an automatic fallback.

**Spread the load.** The Human may run several provider accounts, each with its own short and weekly limits (some models have a window of their own). Read the headroom from the runtime's own report, never from memory; keep a mission-local view of what each reports (remaining share, reset time, or UNKNOWN; UNKNOWN is not spare capacity) and prefer, among setups evidenced as sufficient, the provider with the most headroom in both windows. Spread by task, capability and headroom; do not force equal shares. Do not send everything to one provider: coordination on one, implementation alternating by task, independent review on another family (which spreads load by construction), bulk reading on the third, images on whichever agent's image tool answers. A heuristic: below roughly a fifth of a window, route new work elsewhere unless it is the only sufficient option. Cost control also comes from doing less: do direct work before delegating, one Worker before several, reuse settled sessions, small packets, no duplicated review.

**Fallback.** On quota exhaustion, a startup failure or an unavailable model, use another authorized agent that is evidenced as sufficient, without changing accounts or provider settings; check that it responds first. Order by task: implementation, mid-tier of one provider then another; review, any other family; bulk, any small model. A Human-selected agent never enters automatic fallback.

Rules: record requested and effective settings; reuse a settled session for the same context and worktree, start a new one for a different domain, stale context or an independent review; check that an agent responds before routing to it.

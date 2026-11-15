# Orca coordination workflow

Orca is the recommended environment for supervised AIWS multi-agent coordination. It is a runtime, not an agent: a Human starts an Executor Orchestrator, and that agent uses Orca to coordinate Workers. The portable CORE works without Orca; the ChatGPT Plugin neither requires nor includes Orca.

## Start a coordinated mission

1. The Human works with a Strategic Orchestrator, for example ChatGPT, to define the outcome, boundaries, Human gates and acceptance evidence.
2. The Human opens Orca and starts a Codex or Claude Code session as Executor Orchestrator. Hand it the agreed mission and relevant project context; a ChatGPT conversation alone does not start an Orca agent.
3. The Executor Orchestrator resolves the installed Orca guide, chooses direct work or managed Workers, prepares bounded Job Packets and supervises execution.
4. The Executor Orchestrator verifies Worker evidence, accounts for managed resources, and returns results and unresolved decisions to the Human and, when used, the Strategic Orchestrator.

For example, a read-only Worker can inspect a specified fixture and report its content and effective launch settings. The coordinator verifies the result and resource release. A native CLI run is not evidence of an Orca-managed Worker. This workflow does not assert recursive multi-level delegation has been validated.

The [Orchestrator Skill](../../skills/aiws-orchestration/SKILL.md), its [Worker routing contract](../../skills/aiws-orchestration/references/worker-routing.md), and [Worker Core](../../worker/aiws-worker.md) remain canonical. Make the canonical Worker Core available to each Worker through its native instruction mechanism or an explicit Job Packet reference; do not maintain another copy here. Environment-specific configuration stays with its approved local owner, following the optional [Environment Adapter pattern](../../worker/environment_adapter.example.md).

## Responsibilities and gates

These are deployment assignments of the existing AIWS responsibilities:

| Participant | Responsibility |
|---|---|
| Human | Authorizes the mission and material decisions; retains final acceptance. |
| Strategic Orchestrator (for example, ChatGPT) | Prepares the mission, intent, boundaries, acceptance criteria, and Human gates; reviews the returned evidence with the Human. |
| Executor Orchestrator (for example, Codex or Claude Code) | Turns the authorized mission into bounded Job Packets, recommends execution setup, coordinates Workers or executes a bounded unit, owns operational A2 gates within the mission, verifies Worker results, and returns evidence to the Strategic Orchestrator and Human. |
| Worker (for example, Codex, Claude Code, Antigravity or OpenCode) | Executes only its packet, checks locally, reports evidence and blockers, and never accepts its own work globally. |

Each mission explicitly records its A2 approver and global acceptor. The assigned executor verifies delegated technical work; the Human retains material decisions and acceptance. If the executor implements a material change, obtain independent technical review before presenting it for acceptance. Strategic handoff does not authorize the executor to change mission scope, methodology, permanent ownership or integration by initiative. These assignments are not mandatory layers or new owners.

| Autonomy | Authorization and acceptance in this deployment |
|---|---|
| A0 | Inspection inside an authorized mission/packet needs no additional gate. The executor verifies the returned evidence. |
| A1 | The mission/packet authorizes bounded local reversible work; the executor verifies it afterwards, with independent review proportionate to risk for its own implementation. |
| A2 | The assigned executor approves material logic, structure, or behavior changes before execution, within the Human-authorized mission. |
| A3 | The Human decides architecture, ownership, scope, business, consequential methodology, and release before execution. |

The canonical stop conditions still apply. Native tool approval is a separate permission boundary: neither a runtime prompt nor an Orca completion status grants an AIWS gate or global acceptance.

## Execution selection

Resolve directly when preparing and supervising a packet would cost more than the work. Select a compatible, available Worker proportional to the task; provider availability and supported launch controls can change.
Model choices (for example, Gemini within Antigravity) and routing preferences are not Worker roles.

Within standing mission authorization, select the least sufficient agent, model, effort and session using the canonical routing contract; reserve Human confirmation for choices the Human retained and material gates. Work within Human-configured permissions. Check current provider availability and runtime support rather than storing a model registry here. Reuse a reliable session for direct continuation; use a new one when independence or protection from stale context matters. Codex, Claude Code and Antigravity are authorized automatic choices where compatible and available. OpenCode remains a Human-selected future alternative; installation alone does not enroll it in automatic fallback.

Use the installed Orca Orchestration skill to resolve the executable and load its version-matched guide (`<resolved-cli> skills get orchestration`). That guide and the current CLI help own Orca commands, lifecycle rules, and recovery. The evaluated CLI exposed agent/model/effort launch controls and terminal reuse, but no permission selector in `worker-start`; verify support before relying on a control. Record requested and observed effective settings separately. An inherited or null model value is not proof of the model used; an existing terminal is not proof of a particular provider session.

Prefer read-only permissions for A0 and only the access needed for authorized edits, using available controls within Human authorization. Record observed native permissions or UNKNOWN. Unknown enforcement alone does not block authorized local/synthetic work without a demonstrated-isolation requirement; an A0 packet alone does not create a sandbox. If a required restriction cannot be established, stop the dependent action and use a safe authorized alternative or obtain Human direction. Respect actual denials. Do not persist allow rules, bypass approvals, or change native configuration merely to make coordination unattended.

For the evaluated Orca 1.4.259 interface, `worker-start --model <id> --effort <level>` applies to new launches; `--effort` requires a compatible model, and neither flag combines with `--terminal` reuse. Inspect `--json --full` launch receipts or `worker-show --json --full`: requested/effective settings are separate; native permissions and per-dispatch consumption may remain UNKNOWN. Always recheck the installed guide/help rather than treating this version observation as a permanent API contract.

For Antigravity, resolve the execution-host `agy` CLI, inspect `--version`/`--help`, and obtain current model slugs with `agy models`; use the returned slug rather than synthesizing an ID. Some slugs include a thinking level: verify how explicit `--effort` is accepted by that model/CLI/Orca combination, and do not infer effective effort from a suffix alone. Codex and Claude launch controls likewise depend on the installed CLI and supported model. Use mission-local observations and launch receipts, not a permanent model table. A listed model establishes discovery, not successful account access or execution. If the combination is refused, inspect the error and choose another authorized compatible setup; preserve the refusal and do not change defaults. Missing quota/cost stays UNKNOWN.

Orca may choose a terminal when a structured chat is unavailable; for example Antigravity 1.5.8 on the evaluated Windows host launched through a terminal. Use the same dispatch-addressed supervision and release protocol in either surface. Verify the functional artifact and actual Skill reads/application as well as launch metadata. Explicit loading of repo-canonical Skills can make a candidate testable without changing an installed stable plugin; report that as repo-based loading, not native installed-plugin auto-discovery. Do not persist trust/permission configuration to make a test unattended.

If the task produced a verifiable artifact but its managed completion command fails, inspect the exact error once and respect any denial. A permitted artifact/final response can carry the result for coordinator verification; guarded stop/release can settle the exact owned resource. Record technical result and native task/dispatch state separately, without impersonating `worker_done`, marking a failed dispatch successful, or changing security configuration. Follow the installed recovery guide for exact lifecycle commands.

## Delegation and evidence

1. Verify the baseline, branch, working tree, and execution capabilities. Isolate edits from the protected baseline. Name expected candidate changes in review packets so authorized edits are distinguishable from unexpected dirt. Read-only reviewers may inspect the same candidate checkout; parallel writers need explicit file ownership and appropriate isolation. A branch does not isolate external effects or constrain filesystem access.
2. Send a self-contained Job Packet under the canonical contract, including exact source owners, allowed reads/writes, autonomy, observable acceptance, checks, stop conditions, and reporting channel. Do not authorize private configuration or credential inspection implicitly. Use real Orca coordination when Orca provenance is required.
3. Track the runtime's Run, Task, Dispatch, and agent handle. Preserve evidence of actual execution settings, elapsed time and its measurement boundary, approval requests, failed checks, corrections, and consumption only when observable and comparable. Use the runtime's question channel for blockers. Detailed evidence can travel in a status message; completion follows the live preamble's summary format. A separate report file is unnecessary unless the mission requires one.
4. The executor independently checks objective, scope, citations, results, side effects, consistency, information preservation, and discrepancies. A Worker-reported success is evidence, not acceptance. Preserve unknown or contradictory metadata instead of resolving it through self-report alone.
5. After settlement, account for each resource through the version-matched Orca lifecycle: reuse for immediate authorized work, retain only when requested, or release and verify archival/cleanup. Do not treat silence, a timeout, or lost connectivity as proof of termination. Return integrated results, unresolved issues, and the Human gate without merging, pushing, or deploying unless separately authorized.

## Observed limits and fallback

OpenCode 2 managed A0 acceptance: Orca Run `run_bcd989395a1f`, Task `task_7a5e15511eaf` succeeded, and Worker `ctx_36c8c453437b` was observed `exited` and `released`. The Worker reported `opencode-go/kimi-k2.7-code` and read the disposable fixture. Its effective permission mode was not verified. This is one managed A0, not proof of recursive delegation or of all launch configurations.

The evaluations exposed incomplete launch metadata, disagreement between model self-report and the terminal UI, interactive approvals, broad native permissions during A0 work, and a Worker reading outside its packet. They also showed startup blocked by a CLI update prompt and extra coordination needed to deliver detailed findings. Check the runtime and evidence at use time; these observations are not guarantees about every provider or version.

Token and monetary consumption were not comparable across agents. A direct shell check's duration excludes model reasoning and cannot be compared with a complete delegated turn as total cost. Include packet preparation, startup, context reconstruction, approvals, execution, independent verification, rework, and cleanup when judging whether delegation pays off.

If Orca is unavailable before dispatch, use direct execution or a manually delivered canonical Job Packet within the same authority and permissions. Report that Orca provenance and lifecycle accounting are unavailable. If a dispatched attempt becomes unreachable, preserve its unresolved ownership and establish its state before replacement work; do not duplicate active work. For quota or startup failures, follow verified recovery, then choose an available sufficient model/agent or return the blocker, without broadening scope or permissions.

The package builders select their inputs explicitly and exclude deployment files; this workflow adds no Orca dependency, hook or automatic launcher to the portable Skills or Worker Core.

---
artifact_id: plan_project_workspace_and_human_ux_conventions
artifact_version: 6
artifact_type: plan
owner: orchestrator_prime
status: completed
---

# Project workspace, ephemeral agent work and Human-first UX conventions

## Objective

Adopt a minimal, portable and dogfooded AIWS convention that clearly separates durable project state, ephemeral agent work and Human-facing communication; preserve efficient Worker delegation metadata; and leave AIWS ready to be used from a normal ChatGPT conversation through its Plugin rather than through the historical Custom GPT.

This mission turns an already-matured design into canonical AIWS behavior. It is not an open-ended "improve AIWS" mission.

## Adopted direction (Human-decided; not reopened)

- `project/` is durable, reconstructive project state (`context.md` + one finite plan per mission). Whether `project/` is tracked by Git is an explicit project-level decision: tracked gives history, rollback and cross-machine continuity; ignored gives local-only state. AIWS's own policy is not changed without Human approval after evidence.
- `scratch/` is the ephemeral agent workspace, Git-ignored by default for ordinary projects, not required to exist. Nothing whose loss matters may have `scratch/` as its only owner; durable value is promoted to its maintained owner outside `scratch/`. How AIWS's own `scratch/` is treated is decided later from evidence.
- Human-facing artifacts optimize for comprehension, signal and decisions; agent-facing artifacts may optimize for reconstruction and evidence. `*.analysis.md` stays optional and continuity-driven.
- Human-first Orchestrator UX: prefer the representation that lets the Human understand structure, state, sequence, dependency, architecture or comparison with less effort. Mermaid is an optional tool, never a ritual or a Skill.
- Before non-trivial delegation the Orchestrator recommends Worker, session (same/new), model, reasoning effort and permissions/mode, when applicable. Session choice follows context value versus contamination/reconstruction cost; model/effort follow minimum-sufficient capability without vendor model names in portable methodology; permissions follow minimum-necessary access. This metadata is Human-facing, normally precedes the Job Packet, and is not duplicated inside it unless it materially constrains Worker behavior.
- Agent Skills and MCP are portable primitives; Plugin packaging is deployment-specific and is not CORE.

## Phases

1. **Canonical ownership / implementation map** - completed. The A0 map was reviewed and Human-approved: no new file required; `project/` tracking policy and `scratch/` → `skills/ai-work-system-orchestrator/references/planning-and-continuity.md`; Human-facing vs agent-facing optimization and Human-first representation → `references/operating-principles.md` (Human interface); Worker/session/model/effort/mode setup and its Job Packet boundary → `references/worker-routing.md`. Worker Core, the Skill kernel, Model Development, Semantic Data Dictionary, ARCHITECTURE, `.gitignore` and packaging stay unchanged.
2. **Minimum canonical implementation** - completed. Changed only `references/planning-and-continuity.md`, `references/worker-routing.md`, `references/operating-principles.md`, `evals/ai-work-system-orchestrator/{validate.py,cases.json,traceability.md}` and derived `README.md`; no new file or owner. The validator now protects tracking consequences, `scratch/` sole-owner rule, setup-before-Job-Packet and conscious unrestricted access; the delegation fixture was amended and one scratch-promotion fixture added. All three validators pass; no provider/model name in portable Skills; the semantic diff is limited to these files plus the known EOL-only baseline. Plugin not rebuilt.
3. **AIWS dogfooding** - complete. Show AIWS operating under the adopted conventions: its own `project/` behavior explainable under the explicit tracking policy; `scratch/` supports ephemeral work without becoming authority and durable value can be promoted out; Human-first UX exercised without diagram-by-ritual; delegation metadata presented before a real Worker task; work reconstructable without chat history. Any material change to AIWS's own `project/` tracking policy requires Human approval.
   - `scratch/`: proven. Git-ignored (`.gitignore:26`) while a real one-off `project/` tracking audit probe ran there; conclusions were recorded here, not the probe; the directory was deleted and project control remained reconstructive; no durable value appeared, so nothing was promoted.
   - `project/` tracking evidence: ignored by `.gitignore:29` since `f8e94c6` (2026-09-15), never tracked on any ref; 18 files, ~54 KB, no secret/key/connection-string/email/IP pattern; content names an internal organization and work-deployment details, and the earlier `architecture-baseline` mission treated local control as excluded from push under a public-safety gate; `origin` is GitHub, only `main` has an upstream and this branch is 11 commits unpushed; no Git history exists for context rewrites (v1–v9). Unknown from repo evidence (Human questions): remote visibility, intended public distribution, real multi-machine/surface use, how the ChatGPT Orchestrator currently receives project control, and any local backup.
   - Human-first UX: exercised through the real Phase-3 decision report (result first, one table for the option comparison, one state diagram, facts separated from inference and questions).
   - Delegation metadata: the received Job Packets contain no execution setup (boundary satisfied); the Human-facing preamble is not observable by the Worker and must be checked during the Plugin dogfood.
   - Plugin readiness: both builders copy the full Orchestrator `SKILL.md` + `references/**` automatically; current `dist/` outputs predate Phase 2 and are stale. Rebuild commands: `python3 -B tools/build_agent_plugin.py` and `python3 -B tools/build_openai_plugin.py` (the OpenAI ZIP is the import artifact). No builder check requires a version change; prior packaged-content releases bumped `distribution/agent-plugin/plugin.json` (0.1.0→0.2.0→0.3.0), and whether ChatGPT re-import needs a bump is unverified → version gate before rebuild.
   - Repository understandability: understandable as-is.
   - Validators: all three pass; semantic diff still limited to the seven Phase-2 files plus EOL-only baseline; no untracked artifact.
   - `project/` tracking Human gate: adopted — AIWS's own `project/` is tracked in Git for durable history, rollback, Git transport and cross-machine continuity. This applies the canonical project-level decision to AIWS only; the portable rule is unchanged. The `/project/` ignore rule and its stale "not part of the public product" comment were removed from `.gitignore`, and the existing project-control tree was staged unchanged except for this active plan and `context.md`.
   - Plugin 0.4.0 clean build: `dist/` was treated as disposable and deleted entirely, removing obsolete residue (`dist/diagnostic/**` canaries, `dist/standalone/**`, the one-Skill `dist/openai/ai-work-system-orchestrator{,.zip}`); none was an irreplaceable source. `distribution/agent-plugin/plugin.json` moved 0.3.0 → 0.4.0 (staged). After the three validators passed, only `tools/build_agent_plugin.py` and `tools/build_openai_plugin.py` repopulated `dist/`, which now holds only `dist/ai-work-system/` + `dist/ai-work-system.zip` (portable, 14 files) and `dist/openai/ai-work-system/` + `dist/openai/ai-work-system.zip` (OpenAI, 15 files). Both contain exactly the Orchestrator, Model Development and Semantic Data Dictionary Skills, no project/scratch/worker/evals/legacy/MCP content, and every packaged Skill file is byte-identical to source, including the Phase-2 references. A second build reproduced identical hashes: portable ZIP `e3ecfcbf017f3848ae295a8c97c3a0be0b8acb799d3a97451e0f65c5dbdf3cad`, OpenAI ZIP `656c6881ddd2c543d8805dd98ca3b9cad04c022da8b59e531b6c4648fd244a8c`. ChatGPT import artifact: `dist/openai/ai-work-system.zip`.
   - Real Plugin dogfood (Human-attested; no transcript kept): AIWS was migrated from the Custom-GPT-only form to the Plugin/repository workflow and used through ChatGPT with real Orchestrator → Worker delegation. Observed: (1) a bounded A0 reconnaissance Job Packet whose Worker returned evidence without implementing; (2) an A0 baseline reconciliation that detected meaningful unstaged files plus EOL-only noise, modified nothing and escalated the checkpoint decision; (3) a checkpoint where the Worker staged only authorized files, ran the three validators, committed, hit a push authentication mismatch and stopped instead of touching credentials; (4) a Git normalization where, after explicit authorization, the Worker fast-forwarded and pushed `main` only through authenticated Windows Git and deleted only redundant branches. The Human-facing setup (Worker, session, model, effort, mode) preceded the Job Packets, closing the preamble check left open above.
4. **Independent verification and closure** - complete. Verify one canonical owner per rule, no duplicate methodology or unnecessary artifact type, no provider-specific rule in CORE, Project control still reconstructive, scratch still ephemeral, UX still signal-first, delegation metadata efficient and explicit, validators/evals pass, Plugin packaging valid if affected, dogfooding succeeded. Then explicitly close the mission. Evidence: the External Orchestrator, independent of the Worker that mutated the repository, confirmed the GitHub repository is private, `main` is the default and only remote branch, and remote `main` was `b3d7c8385e9b285d80d0fcebd3ad5823fd2ba550`. The closing Worker re-checked local `main` = `origin/main` = that SHA with a clean tree; the three validators pass; both Plugin ZIPs match the recorded reproducible hashes and `distribution/agent-plugin/plugin.json` is 0.4.0; each adopted rule has one owner (`project/` tracking and `scratch/` in `planning-and-continuity.md`, Human-first representation in `operating-principles.md`, delegation setup in `worker-routing.md`); no provider or model name appears in `skills/**` or `worker/worker_core.md`; `scratch/` does not exist; `project/` is tracked and reconstructive. Every DONE criterion below is satisfied; the Orchestrator and Human authorized formal closure under the original criteria, and this finite mission is closed.

## Next task

None. This finite mission is closed. No further task exists under it.

## Gates

- Phase 1 produces evidence only; it authorizes no methodology, `.gitignore`, eval, deployment or Plugin change.
- Phase 2 starts only after Orchestrator/Human review of the Phase 1 map.
- Any material change to AIWS's own `project/` tracking policy, and any decision on AIWS's own `scratch/` treatment, requires Human approval after evidence.
- Architectural adoption, enduring ownership changes, and any commit, merge, push, tag, or deployment require the applicable Human/Orchestrator authorization.

## Out of scope

- New MCP servers, new specialized Skills, Claude/Gemini provider adapters, Plugin redesign, new Worker products.
- CI/CD, cybersecurity/hardening, secret scanning, supply-chain work.
- Line-ending normalization, notebook redesign, mandatory `*.analysis.md`.
- Generic project generator/template framework, automated scratch cleanup, task databases, backlog systems.
- Public distribution and unrelated repository cleanup.

## DONE

- `project/` is canonically defined as durable/reconstructive state, and its Git tracking is explicitly a project-level decision with clear consequences.
- `scratch/` is canonically defined as the ephemeral agent workspace, ignored by default for ordinary projects, with the invariant that nothing important has scratch as its only owner and a promotion path that adds no bureaucracy.
- Human-facing vs agent-facing artifact responsibilities are clear without mandatory artifact proliferation.
- Human-first Orchestrator UX prioritizes signal/comprehension per unit of attention; visual representation such as Mermaid is preferred when materially useful and remains optional.
- Before non-trivial delegation the Orchestrator recommends Worker/session/model/effort/mode when applicable, under the context-value, minimum-sufficient-capability and minimum-necessary-access principles; this metadata stays Human-facing and is not unnecessarily duplicated in Job Packets.
- No provider or model name becomes a portable CORE dependency; no duplicate SSOT or unnecessary methodology artifact is introduced.
- AIWS dogfoods the adopted conventions.
- Relevant validators/evals pass and Plugin packaging remains valid if affected.
- Independent verification passes and this finite plan is explicitly closed.

Future improvement opportunities do not block DONE.

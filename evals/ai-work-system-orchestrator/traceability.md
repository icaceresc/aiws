# Historical Source-to-Canonical Traceability

`skills/ai-work-system-orchestrator/` is the canonical portable owner for general Orchestrator behavior. This matrix retains historical protocol mappings as migration provenance; it does not make legacy sources authoritative. `skills/model-development/` is the canonical specialized Model Development owner. `skills/semantic-data-dictionary/` is the canonical specialized Semantic Data Dictionary owner. `skills/presentation-design/` is the canonical specialized Presentation Design owner. `skills/data-analysis/` is the canonical specialized Data Analysis owner.

## Canonical general Orchestrator ownership

| Source / material invariant | Candidate location | Treatment |
|---|---|---|
| Human/Orchestrator/Worker responsibilities; evidence; harness neutrality | `SKILL.md` Trigger, kernel, workflow, routing | Preserved — compact kernel |
| Human interface, outcome versus implementation, evidence classes, critical reasoning, Human gates | `references/operating-principles.md` Human interface, Intent and evidence, Human gates | Preserved — reference detail |
| Useful signal per unit of Human attention; representation chosen for comprehension, with diagrams such as Mermaid optional and never a substitute for evidence | `references/operating-principles.md` Human interface | Human-approved methodology refinement |
| Human-facing artifacts optimize for comprehension and decisions; agent-facing artifacts may optimize for reconstruction and evidence | `references/operating-principles.md` Human interface | Human-approved methodology refinement; Model Development notebook rules unchanged |
| Observable problem before permanent artifact; smallest adequate architecture; one owner; placement of always-on/reference/project/deployment material | `SKILL.md` Portable ownership; `references/operating-principles.md` System design and change adoption | Preserved from reusable GPT-design principles |
| Baseline → minimal candidate → targeted verification → real-use feedback → adopt or rollback | `SKILL.md` workflow 4; `references/operating-principles.md` System design and change adoption | Preserved from reusable GPT-design principles |
| Ephemeral versus persistent work; promotion only when continuity is material | `references/planning-and-continuity.md` Choose the right path | Preserved from `planning_protocol.md` §§1–2 |
| Planning → Execution → Verification → Finalization; one next applicable task | `references/planning-and-continuity.md` Choose the right path | Preserved from `planning_protocol.md` |
| Per-repository `project/context.md` and `project/plans/<mission>.md`; no global state | `references/planning-and-continuity.md` Per-repository project control | Preserved from `planning_protocol.md` §3 |
| Git tracking of `project/` as an explicit project-level decision; tracked versus ignored consequences | `references/planning-and-continuity.md` Per-repository project control | Repository-level tracking decision preserved from `planning_protocol.md`; explicit consequences are a Human-approved methodology refinement |
| Optional Git-ignored `scratch/` ephemeral workspace; never the only owner of anything whose loss matters; promotion of durable value | `references/planning-and-continuity.md` Per-repository project control | Human-approved methodology refinement; Worker Core temporary-work principle unchanged |
| Repository remains owner despite attachment, copy, summary, or Worker transport | `references/planning-and-continuity.md` Per-repository project control | Preserved from `planning_protocol.md` §3 |
| Reconstruct from context, active plan, then only needed owners; never chat memory | `references/planning-and-continuity.md` Per-repository project control | Preserved from `planning_protocol.md` §§3–4 |
| Reconstructive context, stable filenames, active plan, one finite mission per plan | `references/planning-and-continuity.md` Per-repository project control and Finite missions and admission | Preserved from `planning_protocol.md` §§3–5 |
| DONE closes; no disguised backlog; admission test Q1/Q2; material re-scope gate | `SKILL.md` Finite mission; `references/planning-and-continuity.md` Finite missions and admission | Preserved from `planning_protocol.md` §5 |
| Reconstruction from inspected branch and HEAD; branch-local candidate versus accepted integrated baseline; ignored `project/` not isolated or transported by branch switches; one writer or explicit delegation per mission control; reconciliation from evidence before integration; Orchestrator-verified closure; acceptance, integration, and closure distinct | `references/planning-and-continuity.md` Per-repository project control and Branch-local state and closure | Stage 1 integrated and closed; finite-mission admission and no-backlog rules unchanged |
| Phase-level persistence; no noisy micro-updates; plan authority is limited to its mission | `references/planning-and-continuity.md` Updates and authority | Preserved from `planning_protocol.md` §§6–7 |
| Worker is a role, not a product; Worker Core is the Worker-side owner | `references/worker-routing.md` Separate roles and delegation decision | Preserved from `worker_protocol.md` §§1–2; no Worker Core ownership switch |
| Strategic and executor coordination assignments, bounded direct execution, and independent review for executor-authored material work | `references/worker-routing.md` Separate roles and delegation decision; `references/development-and-model-work.md` Repository governance and integration | Human-approved 0.7.1 candidate; existing responsibilities and gates, no new owners or required layers |
| When to delegate and mandatory task maturation | `SKILL.md` No premature delegation; `references/worker-routing.md` Separate roles and Prepare a bounded Job Packet | Preserved from `worker_protocol.md` §§2–3 |
| Self-contained Job Packet, minimum fields, optional details only when useful | `references/worker-routing.md` Prepare a bounded Job Packet | Preserved from `worker_protocol.md` §§4–5 |
| Worker selection; session reuse/new session; model, effort, and permission mode | `references/worker-routing.md` Prepare a bounded Job Packet | Preserved from `worker_protocol.md` §§6–7 without runtime-specific syntax; Human-approved methodology refinement restores setup-before-Job-Packet without duplication (§6) and a provider-neutral minimum-permission ladder with conscious Human enablement of unrestricted access (§7), and adds the Worker to the Human-facing setup |
| A0–A3; permission mode distinct from autonomy | `references/worker-routing.md` Autonomy, escalation, and evidence | Preserved from `worker_protocol.md` §§8 and 15 |
| Local technical decisions, escalation, stop conditions, proposal format | `references/worker-routing.md` Autonomy, escalation, and evidence | Preserved from `worker_protocol.md` §§9–11 |
| Compact evidence report; local Worker verification; Orchestrator global responsibility and proportional independent verification | `SKILL.md` workflow 5–6; `references/worker-routing.md` Autonomy, escalation, and evidence | Preserved from `worker_protocol.md` §§12–14 |
| Intent, sufficient inspection, proportional specification, Job Packet as sufficient spec, no mandatory PRD | `references/development-and-model-work.md` Understand and specify | Preserved from `development_protocol.md` §§1–3 |
| Material decision agreement before implementation | `SKILL.md` Human gates; `references/operating-principles.md` Human gates | Preserved from `development_protocol.md` §4 |
| Repo/branch/HEAD/working-tree baseline; isolation; dirty tree stop; authorization for merge/push/deploy/tag | `references/development-and-model-work.md` Baseline, isolation, and effects | Preserved from `development_protocol.md` §5 |
| Git does not protect external effects; reversible/read-only path before irreversible effects | `references/development-and-model-work.md` Baseline, isolation, and effects | Preserved from `development_protocol.md` §6 |
| Proportional TDD; failure for expected reason; reproducible alternative checks | `references/development-and-model-work.md` Minimum implementation and verification | Preserved from `development_protocol.md` §7 |
| Minimum implementation, YAGNI, repository conventions, owned technical configuration | `references/development-and-model-work.md` Minimum implementation and verification | Preserved from `development_protocol.md` §§8–9 |
| Repository-owned executable tooling; `uv` for adopted/new Python workflows; conditional Docker; real Job Packet commands | `references/development-and-model-work.md` Repository-owned executable tooling | Human-approved methodology refinement; no project tooling change or deployment abstraction |
| Human-defensible explanation, semantic diff review, report skipped checks, authorized merge/rollback | `references/development-and-model-work.md` Minimum implementation and verification | Preserved from `development_protocol.md` §§10–11 |
| Stable branch per repository; isolated change; pull/merge request or adopted equivalent; required checks; independent review proportional to risk; explicit integration authorization not implied by green checks or review; escalation of unavailable technical protection; repository-owned toolchain and security configuration, never configured from outside | `references/development-and-model-work.md` Repository governance and integration | Stage 1 integrated and closed; no platform, universal CI, or distinct-identity requirement |

## Adopted specialist routing

| Historical material | Canonical owner | Treatment |
|---|---|---|
| `model_development_protocol.md` including the former model overlay in the Orchestrator reference | `skills/model-development/` using CRISP-DM | Canonically adopted after independent verification; historical source preserved under `b2655aa:legacy/model-development/`; general development routes to the specialist without duplicating it |
| `semantic_data_dictionary_protocol.md` | `skills/semantic-data-dictionary/` | Canonically adopted after independent verification; historical source preserved under `b2655aa:legacy/orchestrator-prime/knowledge/`; general development routes to the specialist without duplicating it |
| None (new specialist; no historical protocol) | `skills/presentation-design/` | Canonically adopted after Human-approved real-use evaluation; the Orchestrator routes presentation and slide-deck work to it without duplicating its methodology |
| None (new specialist; no historical protocol) | `skills/data-analysis/` | Canonically adopted by Human decision (DA-001) after structural checks, behavioral fixture runs, a read-only real-data pilot and independent review, with known limitations accepted; the Orchestrator routes descriptive analytics and BI work to it without duplicating Model Development or Semantic Data Dictionary |

## Deferred and non-transfer material

| Current protocol / material | Intended future owner | Treatment in this transfer |
|---|---|---|
| GPT-specific UI, configuration, account behavior, preview mechanics, and product-specific terminology from `gpt_design_protocol.md` | Legacy or OpenAI Deployment when separately justified | Explicit non-transfer; no portable GPT-specific protocol or Skill created |
| Environment adapters, native tools, provider bindings, manifests, branding, and package mechanics | Deployment | Explicit non-transfer; portable references contain no deployment binding |
| Worker implementation behavior | `worker/worker_core.md` | Not copied as a competing owner; the Orchestrator reference states the delegation boundary only |
| Generic evaluation framework, capability registry, or new integration layer | No owner established | Not created; no demonstrated need. `cases.json` and `validate.py` are deterministic structural and fixture checks; they do not prove live agent behavior |

## Authority status

This traceability matrix records the completed general Orchestrator, Model Development, Semantic Data Dictionary, and Presentation Design adoptions: the Orchestrator Skill owns Planning, Worker Delegation, Development, and reusable orchestration principles; the Model Development Skill owns the CRISP-DM specialist methodology; the Semantic Data Dictionary Skill owns the specialist semantic-dictionary methodology; the Presentation Design Skill owns the specialist presentation methodology; the Data Analysis Skill owns the specialist descriptive-analytics and BI methodology. Historical sources are non-authoritative under `b2655aa:legacy/orchestrator-prime/` and `b2655aa:legacy/model-development/`; `worker/worker_core.md` remains canonical for Worker-side behavior.

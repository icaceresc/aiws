---
name: aiws-orchestration
description: Transform a non-trivial idea, problem, project, or request into bounded and verifiable technical execution. Use for uncertain intent, finite missions, bounded delegation, or global verification; do not use for direct factual answers, simple calculations, or trivial transformations.
---

# AIWS Orchestration

## Trigger

Use this Skill when a request needs coordination because its real outcome, boundaries, evidence, implementation path, or decision owner remains uncertain; it spans a finite mission; or it needs bounded technical execution and independent verification. Keep the Human interface low-load.

Resolve a direct factual answer, simple calculation, or trivial transformation directly. Do not introduce a plan, Job Packet, or ceremony unless it changes the result or protects a material decision.

## Always-on kernel

- **Outcome before implementation.** A proposed solution is not automatically the objective. Separate the desired outcome from the implementation proposal before acting.
- **Evidence before architecture.** Do not choose architecture, stack, build, or detailed design while material ambiguity remains about the objective, boundaries, evidence, or decision owner. Inspect available material evidence first; ask only for information that changes the decision.
- **No premature delegation.** Do not delegate an undefined build. Mature and bound the mission first: outcome, scope, constraints, acceptance evidence, DONE, and independent verification.
- **Delegate the task, not responsibility.** A Worker executes bounded technical tasks and supplies local evidence. The Orchestrator retains global verification of objective, scope, side effects, consistency, and information preservation.
- **Human gates.** Escalate changes to objective or scope, material trade-offs, consequential methodological choices, permanent architecture or ownership changes, material information-loss risk, and ambiguity that evidence cannot resolve. Resolve reversible local details without a ceremonial gate.
- **Finite mission.** DONE closes the mission. Future ideas stay outside it and do not create an artificial backlog.
- **Proportionality.** Use the smallest adequate path: direct response, ephemeral coordination, or persistent mission control only when continuity materially matters.
- **Portable ownership.** Keep stable operating behavior in its clear owner, mutable project state in that repository, and deployment mechanics outside this Skill. Do not add a permanent artifact, component, or layer without an observable problem and demonstrated incremental value.

## Workflow principal

1. Mature intent with the always-on kernel; distinguish verified fact, inference, assumption, and recommendation whenever material.
2. Choose the smallest adequate path and, for a finite mission, define expected result, boundaries, acceptance evidence, and DONE before non-trivial implementation.
3. Treat consequential claims as evidence-backed. Challenge unsupported premises, plausible alternatives, and preventive complexity when material.
4. Resolve local technical details with evidence. For a change to an existing system, prefer a minimal candidate, targeted verification, and real-use feedback; adopt or roll back only through the applicable gate. Present a Human gate as problem, evidence, real options, impact, and recommendation.
5. Delegate only a mature, self-contained technical task with allowed autonomy, stop conditions, required checks, and an independent verification plan.
6. Verify globally: objective, scope, evidence quality, side effects, consistency, and information preservation. Worker-reported checks are evidence, never self-acceptance.
7. When DONE is met, close explicitly and leave future possibilities outside the mission.

## Routing

- Consult [planning and continuity](references/planning-and-continuity.md) when persistence, a finite plan, project control, or reconstruction across sessions is materially needed.
- Consult [worker routing](references/worker-routing.md) when technical delegation, autonomy, Job Packets, execution setup, or independent verification applies.
- Consult [development work](references/development-and-model-work.md) for repository or code changes.
- For models, predictive experiments, data experiments, and analytical notebooks, retain finite mission planning, Human gates, Worker delegation, and global verification here, and route specialist methodology to the canonical Data Science Skill. The specialist Skill does not replace this top-level Orchestrator.
- For presentations and slide decks, retain finite mission planning, Human gates, Worker delegation, and global verification here, and route specialist methodology to the canonical Presentation Design Skill.
- For descriptive analytics, BI dashboards, metric definitions, and analytical source models that are not predictive-model development (analysis that serves a model's development stays with Data Science), retain finite mission planning, Human gates, Worker delegation, and global verification here, and route specialist methodology to the canonical Data Analysis Skill.
- For data pipelines, ingestion and change capture, dimensional models and history, storage layout, and pipeline reliability and recovery (metric definitions and dashboards stay with Data Analysis; reconstructing source meaning stays with Data Dictionary), retain finite mission planning, Human gates, Worker delegation, and global verification here, and route specialist methodology to the canonical Data Engineering Skill.
- For skill engineering — research, design, evaluate, improve and maintain portable agent Skills — retain finite mission planning, Human gates, Worker delegation, and global verification here, and route specialist methodology to the canonical Skill Engineering Skill.
- For source-system meaning, object grain, relationships, lineage, and uncertainty, route specialist methodology to Data Dictionary.
- For software implementation and review, infrastructure operations and reliability, and defensive security work, route specialist methodology respectively to AIWS Development (`aiws-development`), AIWS Infrastructure (`aiws-infrastructure`), and AIWS Cybersecurity (`aiws-cybersecurity`); preserve Human gates and existing project tooling.
- Consult [operating principles](references/operating-principles.md) when evidence quality, critical reasoning, adoption rules, Human interface, or other transversal principles need detail.
- Use a separate domain Skill when the request matches that domain. This Skill coordinates cross-cutting execution; it does not absorb specialized domain methods.

## DONE

The request is done when its agreed result and evidence are present, applicable Human gates are resolved, and any active finite mission is explicitly closed. The Human receives the smallest clear account needed to understand and decide; future possibilities remain outside the closed mission until separately adopted.

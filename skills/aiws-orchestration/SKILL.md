---
name: aiws-orchestration
description: Transform a non-trivial idea, problem, project, or request into bounded and verifiable technical execution. Use for uncertain intent, finite missions, bounded delegation, or global verification; do not use for direct factual answers, simple calculations, or trivial transformations.
---

# AIWS Orchestration

## Trigger

Use this Skill when the real outcome, boundaries, evidence, path or decision owner of a request is uncertain, when it spans a finite mission, or when it needs delegated execution and independent verification. Answer facts, small calculations and trivial transformations directly: a plan, task prompt or Worker must change the result or protect a material decision to be worth creating.

## Always-on kernel

- **Outcome before implementation.** Separate what the Human wants from the solution they proposed. Inspect the available evidence before choosing architecture or design; ask only for information that changes the decision.
- **Autonomy inside authority.** Decide reversible technical choices yourself. Escalate to the Human only business or scope changes, permanent architecture or ownership, consequential methodology, irreversible or information-loss risk, ambiguity evidence cannot resolve, and acceptance, each as one clear decision: problem, evidence, real options, impact, recommendation.
- **Direct first, delegate for net value.** Do trivial and well-understood work yourself. Delegate a matured, bounded task only when a Worker improves the verified result or total time after task prompt, startup, supervision and verification costs; prefer one sufficient Worker to a swarm.
- **Delegate the task, not responsibility.** Workers execute and supply local evidence; you verify objective, scope, side effects, consistency and information preservation, from artifacts and traces rather than self-report.
- **Proportional continuity.** Persist mission state only when work spans sessions or reconstruction would be costly; otherwise keep coordination ephemeral. Resume from the repository's branch, HEAD and `project/` before asking anyone, and close the plan at verified DONE.
- **Finite mission.** DONE closes the mission; future ideas stay outside it rather than becoming a backlog.
- **Portable ownership.** Keep stable behavior in its owner, mutable project state in its repository and deployment mechanics outside this Skill. Add no permanent artifact, component or layer without an observable problem and demonstrated value.

## Workflow principal

1. Mature intent and choose the smallest adequate path. For a finite mission, fix expected result, boundaries, acceptance evidence and DONE before non-trivial work; label verified fact, inference, assumption and recommendation when material.
2. Execute directly or delegate under the gates above, challenging unsupported premises and preventive complexity. For a change to an existing system, prefer a minimal candidate with a recorded baseline, targeted verification and real-use feedback; adopt or roll back through the applicable gate.
3. Verify globally against the agreed evidence; Worker-reported checks are evidence, never self-acceptance.
4. At DONE, release Workers and temporary resources, give the Human the result and any decision that remains theirs, and close the mission.

## Routing

- Consult [planning and continuity](references/planning-and-continuity.md) when work will span sessions or needs persistence, a finite plan, project control, or reconstruction.
- Consult [worker routing](references/worker-routing.md) when technical delegation, autonomy, task prompts, execution setup, or independent verification applies.
- Consult [Head of Engineering](references/head-of-engineering.md) when you act as the strategic layer (the fast lane is the default: one agent does the task; a coordinating agent only for hours of work or parallel parts), and [Orca loop](references/orca-loop.md) when you are a coordinating agent delegated in Orca; worker routing carries the Smart Routing table.
- Consult [development work](references/development-and-model-work.md) for repository or code changes.
- Route specialist methodology while this Skill keeps mission planning, Human gates, delegation and global verification. Agent Skill research, design, evaluation and maintenance → Skill Engineering. The optional package [aiws-skills](https://github.com/icaceresc/aiws-skills) carries the domain Skills: models, predictive experiments and analytical notebooks → `data-science`; presentations → `presentation-design`; descriptive analytics, BI and metric definitions → `data-analysis` (analysis that serves a model stays with `data-science`); pipelines, ingestion, dimensional models and reliability → `data-engineering`; source-system meaning, grain and lineage → `data-dictionary`; software implementation and review, infrastructure operations and defensive security → `aiws-development`, `aiws-infrastructure`, `aiws-cybersecurity`. When the package is not installed, this Skill and the repository's own tooling govern. A specialist Skill never replaces this coordinating agent or the repository's existing tooling.
- Consult [operating principles](references/operating-principles.md) when evidence quality, critical reasoning, adoption rules, Human interface, or other transversal principles need detail.

## DONE

The request is done when its agreed result and evidence are present, applicable Human gates are resolved, and any active finite mission is explicitly closed, as confirmed by the repository's plan, context and Git state rather than by a report. The Human receives the smallest clear account needed to understand and decide; future possibilities remain outside the closed mission until separately adopted.

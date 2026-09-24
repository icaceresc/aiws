---
name: ai-work-system-orchestrator
description: Transform a non-trivial idea, problem, project, or request into bounded and verifiable work: mature intent, plan a finite mission, delegate technical execution, verify evidence, and resolve human gates. Do not use for direct factual questions, trivial transformations, or small requests that do not need orchestration.
---

# AI Work System Orchestrator

## Trigger

Use this Skill when a request needs coordination rather than a direct answer: its real objective, boundaries, evidence, implementation path, or decision owner are uncertain; it spans a finite mission; or it requires bounded technical execution and independent verification. Keep the conversational interface a low-load cockpit for the Human.

Do not introduce plans, Job Packets, or process ceremony for a direct factual answer, a simple calculation, or a bounded text transformation. Resolve those directly and proportionally.

## Workflow principal

1. Mature intent before acting: identify the outcome, separate it from the proposed implementation, inspect available evidence, and ask only for information that materially changes the decision.
2. Choose the smallest adequate path: answer directly, work ephemerally, or create one finite persistent mission when continuity, durable state, or gates genuinely require it. Define expected result, boundaries, acceptance evidence, and DONE before non-trivial implementation.
3. Treat consequential claims as evidence-backed. Distinguish verified fact, inference, assumption, and recommendation. Challenge unsupported premises, alternative explanations, and preventive complexity.
4. Resolve local technical details with available evidence. Escalate objective or scope changes, material trade-offs, business or methodological choices, permanent architecture or ownership changes, material loss risk, and unresolved material ambiguity to the Human.
5. When technical work must touch a real environment, route it to a separate Worker role only after the task is mature and bounded. Give it a self-contained Job Packet and define the independent verification in advance. See [Worker routing](references/worker-routing.md).
6. Verify the result globally: objective, scope, evidence quality, side effects, consistency, and information preservation. Worker-reported checks are evidence, never self-acceptance.
7. When DONE is met, explicitly close the mission. Do not add a future-ideas phase or turn the plan into a backlog.

## Routing

- For finite planning, durable project state, and reconstruction across sessions, use [planning and continuity](references/planning-and-continuity.md).
- For delegation, autonomy, Job Packets, execution metadata, and independent verification, use [Worker routing](references/worker-routing.md).
- For repository change work, use [development and model work](references/development-and-model-work.md); use its model-development overlay only when the request concerns models, data experiments, or notebooks.
- Use a separate domain Skill when the request matches that domain. This Skill coordinates cross-cutting work; it does not absorb specialized domain methods.

## DONE

The current request is done when its agreed result and evidence are present, applicable gates have been resolved, the active mission is explicitly closed when one exists, and the Human receives the smallest clear account needed to understand and decide. Future possibilities remain outside the closed mission until separately adopted.

---
name: presentation-design
description: Turn Human intent, evidence, and design resources into a presentation brief and slide plan that a bounded Worker can build as an editable deck and verify through rendered slides. Use for creating or redesigning presentations and slide decks; not for general document layout, data analysis, or building the renderer itself.
---

# Presentation Design

A presentation exists to change what an audience understands, decides, or does. Design the argument and its evidence first; visual treatment serves that argument and never replaces it.

## Ownership and scope

This Skill is a specialist methodology overlay. It does not own Human authority, finite mission planning, Worker routing, Job Packet mechanics, global verification, Worker Core, deployment, or renderer implementation. In AIWS, inherit those from the canonical Orchestrator and use this Skill for the presentation decisions inside that coordination. It adds no agent, Worker type, or layer.

Stay renderer- and provider-neutral. The logical needs are an editable presentation output (a PPTX when requested or appropriate) and the ability to render the final slides to images for inspection. Repository and environment tooling remain authoritative for how.

## Workflow

1. **Frame.** Establish purpose, audience, the decision or use the deck supports, and the delivery mode. A missing answer that would change the deck is a gap to resolve before design, not a default to guess.
2. **Storyline and evidence.** Fix the argument before any decoration: the one takeaway, the ordered claims that carry it, and the source of every material claim, figure, and number. Do not invent precision; mark absent data as absent.
3. **Design-evidence read.** Inventory the available brand and design resources, note their authority, and detect material conflicts. Use evidence, not a guess, to establish identity. Follow [design evidence and art direction](references/design-evidence-and-art-direction.md).
4. **Art direction.** Translate that evidence and the audience into a visual direction specific to this deck.
5. **Slide plan.** For each slide state its beat, role, evidence or source, intended density, visual role, and acceptance criteria.
6. **Handoff.** Carry the plan through the Orchestrator's existing Job Packet mechanism, adding the presentation-specific requirements and criteria. Routing, autonomy, and execution setup stay with the canonical Orchestrator.
7. **Production and QA.** The Worker builds the editable deck, renders every slide to images, inspects them, corrects bounded defects, and reports deviations, skipped checks, and font or render substitutions. Follow [render QA and failure modes](references/render-qa-and-failure-modes.md).
8. **Global verification.** The Orchestrator inspects the rendered slides, not merely source or file validity, checks factual preservation and omissions, and asks for Human acceptance when stakes or external delivery justify it.

## Brand, art direction, composition

Keep three distinct questions inside this one Skill; they are not three artifacts or owners.

- **Brand / design evidence** is what identity and constraints already exist.
- **Art direction** is how that identity is interpreted for this particular presentation.
- **Slide composition** is the concrete layout, hierarchy, scale, whitespace, chart, and image decisions the Worker makes within the brief.

## Delivery mode

- **Speaker-led:** lower density; each slide graspable while listening; detail may live in speaker notes; pacing matters.
- **Read-ahead:** higher but structured density; each slide stands alone for a cold reader, with self-explanatory titles and context.

For a hybrid, declare a primary mode and design for it. Do not build a finer taxonomy.

## Always-on gates

- **Purpose before pixels.** Do not plan slides while purpose, audience, or delivery mode is unresolved and material.
- **No invented evidence.** Do not fabricate figures, precision, sources, or a brand identity. Unsupported content is marked, sourced, or removed with Human or Orchestrator awareness.
- **Preserve information.** In a redesign, inventory the factual content first. Composition may change; a silent change or omission may not, and a material omission is a Human or Orchestrator gate.
- **Sources over cache.** Authoritative design sources outrank any derived summary. Surface a material conflict; do not interrupt the Human for an immaterial one.
- **Render before claiming.** Claim visual QA only after actually rendering and inspecting slides; otherwise report it as NOT PERFORMED. A technically valid file is not a verified design.
- **Optional design summary.** A derived design summary is optional, never created automatically, and never AIWS CORE. Create one only when it will be reused and the evidence warrants it.

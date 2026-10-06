---
name: presentation-design
description: Turn Human intent, evidence, and design resources into a presentation brief and slide plan that a bounded Worker can build as an editable deck and verify through rendered slides. Use for creating or redesigning presentations and slide decks; not for general document layout, data analysis, or building the renderer itself.
---

# Presentation Design

A presentation is a sequential visual communication experience, not a collection of individually attractive slides. It exists to change what an audience understands, decides, or does. Design the argument and its evidence first; visual treatment serves it and never replaces clarity. Visual interest is welcome when it directs attention or carries meaning.

## Ownership and scope

This Skill is a specialist methodology overlay. It does not own Human authority, finite mission planning, Worker routing, Job Packet mechanics, global verification, Worker Core, deployment, or renderer implementation. In AIWS, inherit those from the canonical Orchestrator; this Skill supplies the presentation decisions inside that coordination. It adds no agent, Worker type, or layer.

Stay renderer- and provider-neutral. The logical needs are an editable presentation output (a PPTX when requested or appropriate) and rendering of the final slides to images for inspection. Repository and environment tooling decide how.

## Workflow

1. **Frame.** Establish only the material inputs: purpose; audience and, when relevant, what they already know; what they should understand, decide, or do afterward; delivery mode; stakes; the target application when material; and the deadline or production time, which sets production depth. A missing answer that would change the deck is a gap to resolve before design, not a default to guess.
2. **Narrative and information design.** Choose the structure from the intent; fix the one takeaway, the ordered reasoning, each slide's beat (its narrative function), on-slide versus notes content, and the source of every material claim and number. Follow [narrative and information design](references/narrative-and-information-design.md).
3. **Design-evidence read.** Inventory the available brand and design resources, note their authority, and detect material conflicts. Use evidence, not a guess, to establish identity. Follow [art direction and composition](references/art-direction-and-composition.md).
4. **Art direction.** Translate that evidence and the audience into a visual direction for this deck, including color and type roles and the grid.
5. **Slide plan.** For each slide state its beat, composition intent, evidence or source, intended density, and acceptance criteria.
6. **Handoff.** Carry the plan through the Orchestrator's existing Job Packet mechanism, adding presentation-specific requirements, criteria, and the stated production constraint. Routing, autonomy, and execution setup stay with the Orchestrator.
7. **Production and QA.** The Worker builds the editable deck grid-first in bounded passes, runs four distinct QA layers, fixes only identified defects, and reports deviations, skipped checks, and render substitutions. Follow [production and QA](references/production-and-qa.md).
8. **Global verification.** The Orchestrator inspects the rendered slides, not merely source or file validity, checks factual preservation and geometry, and asks for Human acceptance when stakes or external delivery justify it.

## Brand, art direction, composition

Three distinct questions, one Skill; not three artifacts or owners.

- **Brand / design evidence** is what identity and constraints already exist.
- **Art direction** is how that identity is interpreted for this particular presentation.
- **Slide composition** is the layout, hierarchy, scale, whitespace, chart, and image decisions the Worker makes within the brief, chosen by what each slide means and placed on a shared grid.

## Delivery mode

- **Speaker-led:** lower density; each slide graspable while listening; detail may live in speaker notes; pacing matters.
- **Read-ahead:** higher but structured density; each slide stands alone for a cold reader, with self-explanatory titles and context.

For a hybrid, declare a primary mode and design for it. Do not build a finer taxonomy.

## Always-on gates

- **Purpose before pixels.** Do not plan slides while purpose, audience, or delivery mode is unresolved and material.
- **No invented evidence.** Do not fabricate figures, precision, sources, or a brand identity. Mark, source, or remove unsupported content with Human or Orchestrator awareness.
- **Preserve information.** In a redesign, inventory the factual content first. Composition may change; a silent change or omission may not, and a material omission is a Human or Orchestrator gate.
- **Sources over cache.** Authoritative design sources outrank any derived summary. Surface material conflicts only.
- **Proportional effort.** Production depth follows the stated deadline and stakes; see [production and QA](references/production-and-qa.md).
- **Defect-driven iteration.** Fix identified defects only; the stop rule is in [production and QA](references/production-and-qa.md).
- **Render before claiming.** Claim visual QA only after actually rendering and inspecting slides; otherwise report it as NOT PERFORMED. A valid file is not a verified design, and a plausible-looking slide is not verified geometry.
- **Optional design summary.** A derived design summary is optional, never created automatically, and never AIWS CORE.

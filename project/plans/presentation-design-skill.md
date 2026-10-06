---
artifact_id: plan_presentation_design_skill
artifact_version: 2
artifact_type: plan
owner: orchestrator_prime
status: active
---

# Presentation design Skill

## Objective

Create and evaluate a portable canonical AIWS domain Skill for designing presentations. It helps the Orchestrator turn Human intent, evidence and design resources into a strong presentation brief and slide plan that a bounded Worker can implement as an editable PPTX and visually verify through rendered slides. The candidate must prove useful before adoption into the distributed Plugin.

Canonical owner: `skills/presentation-design/`, a specialist methodology overlay. It does not own Human authority, finite mission planning, Worker routing, Job Packet mechanics, global verification, Worker Core, deployment or renderer implementation; the canonical Orchestrator retains those. No new agent, layer or Worker type.

## Adopted direction (Human/Orchestrator-decided; not reopened)

- One Skill covers brand/design evidence (what identity exists), art direction (how it is interpreted for this deck) and slide composition (Worker decisions within the brief); no separate artifacts or owners.
- Resource precedence: current request / Job Packet → authoritative design sources → existing organization decks as evidence of practice → optional derived summary → neutral defaults. Sources outrank a derived cache. `DESIGN.md` is optional, not CORE, never created automatically.
- Delivery mode is speaker-led or read-ahead; a hybrid declares a primary mode.
- Renderer- and provider-neutral. If rendering is unavailable, visual QA is NOT PERFORMED.
- Failure modes are observable, not aesthetic bans. Redesign preserves information; material omission is a gate.
- External inspiration contributes synthesized principles only; no verbatim text, code or assets.

## Phases

1. **Candidate construction** - complete. Created only `skills/presentation-design/{SKILL.md,references/design-evidence-and-art-direction.md,references/render-qa-and-failure-modes.md}` and `evals/presentation-design/{cases.json,validate.py}` on `feat/presentation-design`. Eleven synthetic-organization behavioral fixtures cover the eight required behaviors plus hybrid mode, render unavailable and Job Packet handoff. The validator checks frontmatter, sections, workflow steps, links, required rule text, the failure-mode table, provider/renderer/external-source and environment leakage, and a word budget comparable to peer Skills. It was negative-tested. No builder, `distribution/**`, `plugin.json`, README, ARCHITECTURE, Orchestrator, Worker Core, other Skill, Legacy or `dist/` file changed. The candidate is not adopted and not in the Plugin.
2. **Real-use evaluation** - in progress. Exercise the candidate on a real presentation task through Orchestrator → Worker delegation, including rendered-slide inspection, and compare against the fixtures. Revise the candidate on evidence.
   - **Dogfood #1** (real 15-slide ExampleCo executive presentation). Helped: design-evidence reading, factual preservation, storyline before decoration, rendered-slide QA, explicit fact versus inference. Insufficient: visual uplift over an already-strong baseline was moderate rather than transformative; production cost was excessive (about 47 minutes, about 10 render iterations, high token consumption); geometric alignment and centering defects survived; composition stayed close to common title/cards/columns patterns; speaker-led density stayed high; render-engine and font fidelity affected QA. The Human did not approve adoption.
   - **v0.2 refinement** (A2, Human/Orchestrator-authorized, uncommitted on this branch). Reshaped the candidate into `SKILL.md` plus `references/{narrative-and-information-design,art-direction-and-composition,production-and-qa}.md`. Added narrative and information design, a semantic composition grammar, grid-first production, composition principles, typography and color roles, a proportional production budget, bounded passes, four QA layers (factual, geometry, visual/cognitive, render/target application), and seven behavioral fixtures for the demonstrated gaps. Evidence precedence, the gate on equal-precedence contradictions and optional `DESIGN.md` are unchanged. The validator was extended and negative-tested. Still unadopted.
3. **Adoption gate** - pending, Human decision. Decide whether to adopt `skills/presentation-design/` as canonical and package it in the Plugin, with the Orchestrator routing, builder, manifest and README/ARCHITECTURE changes that adoption requires. Nothing is merged to `main` or distributed before this gate.
4. **Independent verification and closure** - pending. Verify one owner per rule, no provider/renderer lock-in, no duplicated Orchestrator or Worker behavior, validators pass, Plugin packaging valid if affected. Then explicitly close the mission.

## Next task

Phase 2, Dogfood #2: a small representative-slide experiment (a handful of slides covering distinct composition intents), not another full deck, run with a stated production constraint and measured for time, iterations, and geometry defects against the Dogfood #1 baseline. No further work is authorized under this plan until then.

## Gates

- The candidate remains on `feat/presentation-design`; it is not merged, adopted or distributed without the Phase 3 Human decision.
- Any change to Worker Core, the Orchestrator kernel or routing, the builders, `distribution/**` or other Skills belongs to adoption and requires its gate.
- A new permanent layer, an organization-specific path or resource, or a hard-coded renderer or provider is a stop condition.
- Any commit, merge, push, tag or deployment beyond the authorized candidate checkpoint requires the applicable authorization.

## Out of scope

- A renderer, PPTX-generation code or tooling choice; provider or model adapters.
- A generated `DESIGN.md` or any design-system artifact.
- Changes to Plugin packaging before adoption.
- A taxonomy of delivery modes beyond speaker-led and read-ahead.
- Using this mission as a container for future improvements.

## DONE

- `skills/presentation-design/` exists as a lean, portable, provider- and renderer-neutral Skill with its two references, owning only presentation methodology.
- The Skill covers framing, storyline and evidence, design-evidence read, art direction, slide plan, handoff through the existing Job Packet, production and rendered-slide QA, and global verification.
- Behavioral fixtures and a deterministic validator exist and pass.
- The candidate has proven useful in real use before any adoption.
- The Human adoption gate is resolved, and any adoption it authorizes passes validation and packaging checks.
- Independent verification passes and this finite plan is explicitly closed.

Future improvement opportunities do not block DONE.

---
artifact_id: plan_presentation_design_skill
artifact_version: 4
artifact_type: plan
owner: orchestrator_prime
status: completed
---

# Presentation design Skill

## Objective

Create and evaluate a portable canonical AIWS domain Skill for designing presentations. It helps the Orchestrator turn Human intent, evidence and design resources into a strong presentation brief and slide plan that a bounded Worker can implement as an editable PPTX and visually verify through rendered slides. The Skill proved useful in real use and the Human approved its adoption into the distributed Plugin.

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
2. **Real-use evaluation** - complete. Exercise the candidate on a real presentation task through Orchestrator → Worker delegation, including rendered-slide inspection, and compare against the fixtures. Revise the candidate on evidence.
   - **Dogfood #1** (real 15-slide ExampleCo executive presentation). Helped: design-evidence reading, factual preservation, storyline before decoration, rendered-slide QA, explicit fact versus inference. Insufficient: visual uplift over an already-strong baseline was moderate rather than transformative; production cost was excessive (about 47 minutes, about 10 render iterations, high token consumption); geometric alignment and centering defects survived; composition stayed close to common title/cards/columns patterns; speaker-led density stayed high; render-engine and font fidelity affected QA. The Human did not approve adoption.
   - **v0.2 refinement** (A2, Human/Orchestrator-authorized, uncommitted on this branch). Reshaped the candidate into `SKILL.md` plus `references/{narrative-and-information-design,art-direction-and-composition,production-and-qa}.md`. Added narrative and information design, a semantic composition grammar, grid-first production, composition principles, typography and color roles, a proportional production budget, bounded passes, four QA layers (factual, geometry, visual/cognitive, render/target application), and seven behavioral fixtures for the demonstrated gaps. Evidence precedence, the gate on equal-precedence contradictions and optional `DESIGN.md` are unchanged. The validator was extended and negative-tested. Committed on this branch.
   - **Dogfood #2** (five representative slides covering distinct composition intents under a shared grid, with a 20-minute production budget). Produced in about 10 minutes; deterministic Geometry QA found and fixed a real 6 pt alignment defect that visual inspection alone missed; the Human preferred the v0.2 result, observed lower token usage, and found no further methodology patch necessary before adoption. Dogfood presentation artifacts and organization-specific design resources are not stored in AIWS.
3. **Adoption** - Human gate **approved** after Dogfood #1 and #2; the decision is not reopened. Implementation complete (A2, Human-authorized): `presentation-design` added to the explicit allowlists of `tools/build_agent_plugin.py` and `tools/build_openai_plugin.py`; Plugin version 0.4.0 -> 0.5.0 (backward-compatible Skill addition); one routing bullet in the Orchestrator Skill; README, ARCHITECTURE and Orchestrator traceability updated. Both builds package the four canonical Skills. Merged to `main` as the adoption commit `ca29beb` (see Phase 4).
4. **Independent verification and closure** - complete. Independent verification of the adopted Skill, its Orchestrator routing and both package builds: **PASS** (one owner per rule, no provider/renderer lock-in, no duplicated Orchestrator or Worker behavior, validators pass, packaging valid). The adoption was fast-forwarded to `main` as `ca29beb` (`origin/main == main`, working tree clean); both builds from `main` package the four canonical Skills at Plugin 0.5.0. The feature branch is fully contained in `main` and is removed as closure cleanup. The Orchestrator closed this mission.

## Next task

None. This plan is closed; no further work is authorized under it.

## Gates

- Resolved: independent verification passed and the Skill is merged to `main` (`ca29beb`).
- Any change to Worker Core, the Orchestrator kernel beyond the single routing line, the builders beyond their allowlists, or methodology redesign is outside the adopted scope and requires its own gate.
- A new permanent layer, an organization-specific path or resource, or a hard-coded renderer or provider is a stop condition.
- Any commit, merge, push, tag or deployment beyond the authorized candidate checkpoint requires the applicable authorization.

## Out of scope

- A renderer, PPTX-generation code or tooling choice; provider or model adapters.
- A generated `DESIGN.md` or any design-system artifact.
- Changes to Plugin packaging beyond the explicit allowlist addition.
- A taxonomy of delivery modes beyond speaker-led and read-ahead.
- Using this mission as a container for future improvements.

## DONE

- `skills/presentation-design/` exists as a lean, portable, provider- and renderer-neutral Skill with its two references, owning only presentation methodology.
- The Skill covers framing, storyline and evidence, design-evidence read, art direction, slide plan, handoff through the existing Job Packet, production and rendered-slide QA, and global verification.
- Behavioral fixtures and a deterministic validator exist and pass.
- The candidate has proven useful in real use before any adoption (met: Dogfood #1 and #2).
- The Human adoption gate is resolved (met: approved), and the adoption it authorizes passes validation and packaging checks (met: validators and both builds pass; independent verification PASS).
- Independent verification passes and this finite plan is explicitly closed (met: independent PASS; merged to `main` at `ca29beb`; mission closed).

Future improvement opportunities do not block DONE.

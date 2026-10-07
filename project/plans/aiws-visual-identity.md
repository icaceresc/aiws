---
artifact_id: plan_aiws_visual_identity
artifact_version: 2
artifact_type: plan
owner: orchestrator_prime
status: active
---

# AIWS visual identity

## Objective

Give AIWS a Human-approved canonical visual identity, roll it out to the repository and the OpenAI Plugin, and preserve the visual evolution that led to it as non-authoritative history. This mission changes visual identity only; it does not change AIWS architecture, semantics or methodology.

Owners: `assets/` holds the current identity (`banner.png` canonical banner; `logo.png` canonical AIWS medallion/logo). `legacy/visual-history/` holds the non-authoritative visual history. These aesthetics belong to visual identity/assets, never to Orchestrator Skill behavior.

## Human-approved visual semantics

- **A.I.W.S.** = the whole system.
- **ORCHESTRATOR** = the giant central, Master-Mold-inspired entity.
- **WORKERS** = the smaller, Sentinel-inspired agents.

Visual language: pixel art; retro sci-fi / mecha; magenta, violet, fuchsia, electric blue; integrated role typography (A.I.W.S. as system identity, ORCHESTRATOR and WORKER as role identifiers); cute but imposing; strong central character hierarchy.

## Phases

1. **Visual-history curation + canonical banner** - complete on `feat/aiws-visual-identity`. The Human-approved banner (corrected ORCHESTRATOR typography and hand refinement after a first candidate was blocked) is versioned byte-for-byte at `assets/banner.png` and displayed at the top of the root `README.md`. `legacy/visual-history/` preserves the Orchestrator Prime logo and four AIWS-generated iterations, and references the Master Mold homage instead of duplicating it. No third-party reference artwork entered the repository. `assets/logo.png` was left unchanged in this phase.
2. **AIWS medallion/logo** - complete on `feat/aiws-visual-identity`. The Human-approved AIWS medallion (1254x1254 PNG with transparent background; the banner's A.I.W.S. lettering in a restrained pixel-medallion form) is versioned byte-for-byte as the canonical logo at `assets/logo.png`. The former Orchestrator Prime logo remains preserved as Legacy at `legacy/visual-history/assets/orchestrator-prime-logo.png`. The builders, Plugin manifest and `dist/` are unchanged; Plugin remains 0.5.0.
3. **Repository + OpenAI Plugin visual rollout** - pending. Roll the canonical `assets/logo.png` out through the Plugin build: version decision, OpenAI interface assets, brand colors, composer icon strategy, rebuild and deployment validation.
4. **Independent verification + closure** - pending.

## Next task

Phase 3: repository + OpenAI Plugin visual rollout.

## Gates

- Each phase is authorized separately; the Human approves every canonical visual asset.
- The OpenAI builder consumes `assets/logo.png` directly; the deployed Plugin 0.5.0 keeps its previously built logo until the Phase 3 rollout, which owns any rebuild and version change.
- Plugin manifest/version, builders and `dist/` changes belong to Phase 3 and need their own authorization.
- Merge to `main` requires its own authorization.

## Out of scope

- Any change to AIWS architecture, Skills, Worker Core or methodology.
- Storing third-party reference material (reference sheets, typefaces, image-search captures) in the repository.

## DONE

- The canonical banner is tracked and displayed in the root README.
- Meaningful visual history is preserved as non-authoritative Legacy without third-party reference material.
- An approved AIWS medallion/logo replaces `assets/logo.png` and is rolled out to the Plugin.
- Independent verification passes and the work is integrated through the applicable gate.

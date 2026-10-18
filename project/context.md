---
artifact_id: context_ai_work_system
artifact_version: 35
artifact_type: context
owner: orchestrator_prime
status: active
---

# AI Work System — Current context

## 1. Current adopted system

AIWS is a portable method for turning Human intent into bounded, verifiable technical work. The Human retains material decisions; the Orchestrator matures intent, owns scope, gates, and global verification; the Worker executes bounded technical work and provides local evidence without self-acceptance.

`skills/ai-work-system-orchestrator/` is the canonical portable owner of general Orchestrator behavior: its kernel and references own planning, Worker delegation, development, project-control convention, and reusable adoption principles. `skills/model-development/` is the canonical portable owner of CRISP-DM Model Development methodology. `skills/semantic-data-dictionary/` is the canonical portable owner of the Semantic Data Dictionary specialist methodology. `skills/presentation-design/` is the canonical portable owner of the Presentation Design specialist methodology (Orchestrator-side; the Orchestrator keeps Human authority, planning, routing and global verification). `worker/worker_core.md` supplies the separate canonical Worker-side behavior. `project/context.md` and one finite active plan control mutable repository-local state; they are reconstructive and do not replace stable owners. An optional Deployment Adapter owns environment-specific routing and restrictions. Verification is evidence-based, with facts distinguished from inference where material.

The AI Work System repository and its source are private by default. This is a repository/source-distribution boundary; it does not remove or alter the Semantic Data Dictionary specialist's own `DEV → Human review → downstream compatibility/sanitization → PUBLIC` publication lifecycle where that topology exists, since that lifecycle concerns the artifacts the specialist produces, not the visibility of this repository. AIWS's own `project/` is tracked in Git (a Human-approved application of the project-level tracking decision, not a universal mandate); if repository publication status changes materially, tracked project-control content must be consciously reviewed before publication.

`ARCHITECTURE.md` is the adopted North Star: portable Skills, logical capabilities/resources, automated evals, and optional MCP bindings remain evolving primitives. Today, the implemented system is the Human/Orchestrator/Worker model, protocols, project control, Worker Core, and the Deployment Adapter pattern.

## 2. Current portable candidates

`skills/ai-work-system-orchestrator/`, `skills/model-development/`, `skills/semantic-data-dictionary/`, and `skills/presentation-design/` are adopted canonical portable Skills with harness-neutral fixtures and deterministic structural validators under `evals/`. Semantic Data Dictionary's remediation (downstream functional-contract handling, DEV/PUBLIC specialist ownership, behavioral eval coverage, relationship evidence vocabulary, regression safeguards, ownership boundaries, traceability, and executable validators) is complete and passed independent re-verification; the Human canonical-adoption gate approved it. Historical Orchestrator Prime and Model Development sources, including the former `semantic_data_dictionary_protocol.md`, are preserved under `legacy/` and are non-authoritative; compatibility redirects at former general Orchestrator paths, including `orchestrator/knowledge/semantic_data_dictionary_protocol.md`, contain no methodology.

## 3. OpenAI migration status

Orchestrator Prime Custom GPT is the historical behavioral reference implementation. Automatic GPT-to-Plugin migration was exploratory and is not a system owner. The AI Work System Plugin is built from Git and packages the four canonical Skills (Orchestrator, Model Development, Semantic Data Dictionary, Presentation Design), including the independently verified Model Development and Presentation Design improvements (`fc2a044`, `b74aa54`, `b913da1`). Version **0.6.1 is Human-accepted and integrated** through PR #6 in `main` at `a76b40c0bfa5c3618c8fd78ae64d5e8b27349680`, with successful post-merge CI. The enabled local Codex channel `aiws-local` is updated through `codex plugin add`; its 19 installed files match canonical/generated sources and a fresh read-only session loaded the installed Skill and references. Direct account inspection now confirms the private ChatGPT Plugin is **0.6.1**, ID `Plugin_570485c0828c8191b70f013acaed562a`, release `pluginrel_6ad4b8f33b788191b6ee9727350766c1`. Its 20-file published archive has 17 Skill Markdown files and the logo byte-identical to canonical sources, a valid canonical root manifest, and the preserved legacy overlay with synchronized version/branding. **Effective loading in a new ChatGPT conversation is not yet verified.** Publication inspection alone does not satisfy that check. The exposed remote cache is not manually edited or treated as a separate reinstall target. Behavioral model-response evals and real rendered-slide testing for the earlier specialist changes were not performed; the Human accepted that limitation. OpenAI-specific packaging belongs to that deployment, never to the portable CORE.

## 4. Empirical deployment findings

- Plugin import was valid in ChatGPT.
- Skill-body load canary: PASS in Chat and Work.
- Explicit-reference load canary: PASS in Chat and Work.
- Natural reference-routing canary: planning PASS / PASS, worker PASS / PASS, development PASS / PASS, operating PASS / PASS (Chat / Work).

These observations provide no current evidence of a packaging or progressive-disclosure-routing failure in those cases. Behavioral responses remain probabilistic and may differ by surface and context; Chat and Work are not thereby established as behaviorally equivalent.

## 5. Not sources of truth

`dist/**`, diagnostic canaries, ChatGPT UI state, the auto-migrated legacy Plugin, conversation history, and generated ZIPs are not sources of truth. `dist/` is disposable output of the two current builders and is not a release archive; AIWS release history is reconstructed from Git commits, the package manifest version and, once adopted, Git tags/releases.

## 6. Mission status

[Consolidate and migrate the current AI Work System to its portable North Star without losing adopted useful behavior](plans/portable-north-star-consolidation.md) is **completed**. Independent verification passed and the Human canonical-owner gates adopted the portable Orchestrator, CRISP-DM Model Development, and Semantic Data Dictionary Skills. All three historical authorities are preserved as non-authoritative Legacy, and the AI Work System Plugin (portable and OpenAI deployment builds) packages all three canonical Skills. No double SSOT remains for general orchestration, Model Development, or Semantic Data Dictionary. The Orchestrator explicitly closed this finite mission after independent verification confirmed every DONE criterion was satisfied.

The repository/source-distribution boundary is private by default; this does not alter the Semantic Data Dictionary specialist's own `DEV → Human review → downstream compatibility/sanitization → PUBLIC` publication lifecycle where that topology exists.

## 7. Repository hygiene and ownership audit mission

[Leave the AI Work System repository without known tracked artifacts that lack a demonstrable function, without known duplicate ownership, and with source/generated/Legacy/operational roles explainable from evidence](plans/repository-hygiene-and-ownership-audit.md) is **completed**. The Human-approved cleanup removed the obsolete one-Skill OpenAI and standalone packaging paths and `orchestrator/cheatsheet.md`; the cheatsheet's unique handoff rule now lives in the canonical planning reference, and the Semantic Data Dictionary Legacy target is tracked. The supported deployment builds are the three-Skill portable and OpenAI Plugin packages. Independent verification passed and confirmed every DONE criterion was satisfied; the Orchestrator explicitly closed this finite mission.

## 8. Project workspace and Human-UX conventions mission

[Adopt a minimal, portable and dogfooded convention separating durable project state, ephemeral agent work and Human-facing communication; preserve efficient Worker delegation metadata; and leave AIWS ready for use from ChatGPT through its Plugin](plans/project-workspace-and-human-ux-conventions.md) is **completed**. The Orchestrator Skill's planning reference owns the explicit `project/` tracking decision and the optional Git-ignored `scratch/` workspace, its operating principles own Human-first representation and Human- vs agent-facing optimization, and its worker-routing reference owns the Worker/session/model/effort/mode setup that precedes the Job Packet. AIWS's own `project/` is tracked in Git by Human decision. Plugin 0.4.0 packages the three canonical Skills. Real Orchestrator → Worker delegation through the Plugin was exercised, independent verification passed, and the Orchestrator closed this finite mission with every original DONE criterion satisfied.

## 9. Presentation design Skill mission

[Create and evaluate a portable canonical AIWS Skill that turns Human intent, evidence and design resources into a presentation brief and slide plan a bounded Worker can build as an editable PPTX and verify through rendered slides](plans/presentation-design-skill.md) is **completed**. Phase 1 (candidate) and Phase 2 (real-use evaluation) were completed: Dogfood #1 exposed excessive cost and surviving geometry defects, v0.2 added grid-first composition, Geometry QA, composition intents and a proportional production budget, and Dogfood #2 produced five representative slides in about 10 minutes against a 20-minute budget, with deterministic Geometry QA catching a real 6 pt alignment defect; the Human preferred the result and approved adoption. `skills/presentation-design/` is a canonical specialist Skill (Orchestrator-side methodology overlay), routed from the Orchestrator Skill and packaged in both builds; Plugin 0.5.0 (four canonical Skills) is on `main`, merged by fast-forward at `ca29beb`. Independent verification passed and the Orchestrator explicitly closed this finite mission with every DONE criterion satisfied. No presentation artifacts or organization-specific design resources are stored in AIWS.

## 10. Master Mold historical legacy mission

[Preserve Master Mold inside AIWS as curated, sanitized, non-authoritative historical lineage](plans/master-mold-legacy.md) is **completed**. `legacy/master-mold/` holds a curated README and lineage document and an approved original pixel-art homage (`assets/master-mold-lineage.png`, a historical/emotional tribute, not architecture); the root `README.md` lists it as a Legacy area. It is non-authoritative Legacy, not a Skill, Worker type or owner. The original repository and private raw archive remain untouched and outside AIWS, and no AIWS architecture changed. Independent verification passed (VERDICT: PASS) and the mission was integrated into `main` by fast-forward.

## 11. AIWS visual identity mission

[Give AIWS a Human-approved canonical visual identity, roll it out to the repository and the OpenAI Plugin, and preserve its visual evolution as non-authoritative history](plans/aiws-visual-identity.md) is **completed**. The adopted identity: `assets/banner.png` (canonical banner, displayed in the root `README.md`), `assets/logo.png` (canonical AIWS medallion, also the Plugin composer icon on light and dark themes) and `assets/social-preview.png` (GitHub social preview derived from the banner; upload deferred while the private repository's settings do not offer it). Plugin 0.5.1 carries the medallion with `brandColor` `#0338E0` and `brandColorDark` `#0B80F8`. Human-approved semantics: A.I.W.S. = whole system, ORCHESTRATOR = central giant, WORKERS = small agents; the visual language is owned by visual identity/assets, not by Orchestrator Skill behavior. `legacy/visual-history/` preserves the visual evolution, including the former Orchestrator Prime logo, as non-authoritative Legacy. Independent verification passed after a cross-platform ZIP reproducibility fix (both builders sort members by POSIX path; the portable builder sets `create_system = 3`), and Windows and WSL builds reproduce identical hashes. Plugin 0.5.1 was deployed live and the Human live visual validation passed. The mission was integrated into `main` by fast-forward. No AIWS architecture changed.

## 12. Engineering governance stage 1 mission

[Engineering governance — stage 1](plans/engineering-governance-stage1.md) is **completed**. The Human authorized and performed the merge of [PR #2](https://github.com/icaceresc/ai-work-system/pull/2) into `main` at `0813aaf1dd07cd5ac9c1a096ff8c1ab9a99d0dd4`; Codex verified the merge and [post-merge run 39030859852](https://github.com/icaceresc/ai-work-system/actions/runs/39030859852), event `push` to `main`, with `aiws-checks` SUCCESS. Portable development/continuity rules, proportional Orchestrator evals, and this repository's CI are integrated; independent review passed. Under the Human's explicit finalization instruction, the Orchestrator verified DONE and closed the finite mission. `main` remains without technical protection, structural checks do not demonstrate real agent behavior, and this mission made no new Plugin publication or deployment. Worker Core, the Orca deployment, other Skills, and package metadata retain their owners and behavior. The formal closure record was prepared on the isolated branch `chore/engineering-governance-stage1-closure` and presented through [PR #3](https://github.com/icaceresc/ai-work-system/pull/3), separately from implementation PR #2. Review and integration authorization for the closure PR belong to the Human and ChatGPT Planner.

## 13. Official fuchsia identity mission

[Official fuchsia identity](plans/official-fuchsia-identity.md) is **completed**. The Human adopted the fuchsia medallion at `assets/logo.png` (SHA-256 `7714bb39373cd3aec4a3b695ce0b1f17b7d47eca09dc713491d218ec28df451a`), accepted limited legibility at 32 px, retained the existing banner including cyan accents, and approved `#CF02C0` / `#F500FB` for light/dark OpenAI branding. The Human merged [PR #4](https://github.com/icaceresc/ai-work-system/pull/4) into `main` at `a5edc8e094dc352fbf9ee4009e00fbb28bbe62d0`; finalization verified that exact integrated tree and [post-merge run 39076918061](https://github.com/icaceresc/ai-work-system/actions/runs/39076918061), event `push` to `main`, with `aiws-checks` SUCCESS. Under the Human's explicit finalization instruction, the Orchestrator verified DONE and recorded closure. This supersedes the blue source identity, not the unchanged live Plugin installation; source manifest remains `0.6.0`, with no deployment or version change. Independent Claude Code review found no blockers; Antigravity ended with authentication `401` before reporting and remains a failed attempt. History stays in Git without a duplicate canonical asset; the completed plan preserves acceptance evidence and real limits. The documentation-only closure record was prepared on isolated branch `chore/official-fuchsia-identity-closure`; its review and integration follow the repository's PR process with explicit Human authorization, separately from implementation PR #4.

## 14. Selective distribution synchronization

[Selective distribution synchronization](plans/selective-distribution-synchronization.md) is **active, both 0.6.1 publications verified; final ChatGPT load check pending**. Codex installation/load evidence and independent inspection of the published ChatGPT archive are recorded in the active plan. Worker Core files and marketplace registration remain unchanged; no reinstall or publication was repeated during final verification. The prior global-configuration fingerprint change remains unexplained, and Codex's repository-root read-only sandbox limitation remains explicit. No broader preservation or load coverage is claimed. The documentation is prepared on the existing isolated branch/PR #7; no additional integration is authorized or performed. Mission status remains active and `active_plan` stays set until effective ChatGPT loading is evidenced and applicable final acceptance is resolved. No efficiency-lab continuation, Claude Orchestrator distribution or other scope expansion is included.

## Reconstruction

Read this context, then its `active_plan` if one is set, then only the named owners needed for the next task; never reconstruct state from chat history.

active_plan: plans/selective-distribution-synchronization.md

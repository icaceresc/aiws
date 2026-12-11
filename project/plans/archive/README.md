# Archived plans

Completed mission plans (`status: completed`), moved out of `project/plans/` so the working folder shows only the plan that is active and a few historical layouts. Nothing was rewritten: every plan keeps its evidence, and Git history follows the move (`git log --follow`).

Rules: a finished mission's plan is moved here by the pull request that closes it (or later); a plan with `status: active` stays in `project/plans/`; the active-plan pointer in `project/context.md` never points into this folder.

| Plan | Mission |
|---|---|
| [`aiws-visual-identity.md`](aiws-visual-identity.md) | AIWS visual identity |
| [`architecture-baseline.md`](architecture-baseline.md) | Plan — Architecture baseline |
| [`consolidate-current-aiws-state.md`](consolidate-current-aiws-state.md) | Consolidate current AIWS state |
| [`data-analysis-skill.md`](data-analysis-skill.md) | DA-001 — Data Analysis Skill v0 |
| [`engineering-governance-stage1.md`](engineering-governance-stage1.md) | Engineering governance — stage 1 |
| [`jp-aiws-09202-13-simple-memory.md`](jp-aiws-09202-13-simple-memory.md) | JP-AIWS-09202-13 — Simple Agent Memory |
| [`jp-aiws-09202-final.md`](jp-aiws-09202-final.md) | JP-AIWS-09202-FINAL — The Software Garden (official release of AIWS v0.9.202) |
| [`jp-aiws-09203.md`](jp-aiws-09203.md) | JP-AIWS-09203 — Polish 0.9.202 (patch release v0.9.203) |
| [`jp-aiews-09300.md`](jp-aiews-09300.md) | JP-AIWS-09300 — AIWS 0.9.300: AIE's first product, fully integrated with Orca |
| [`jp-aiws-09301.md`](jp-aiws-09301.md) | JP-AIWS-09301 — "Tell your agent to install it": AIWS self-install, including the Orca bot |
| [`jp-aiws-09302.md`](jp-aiws-09302.md) | JP aiws-stable-2026-11-23 — AIWS 0.9.302: stable, lean and installable on the work workstation |
| [`jp-aiws-09400.md`](jp-aiws-09400.md) | JP-AIWS-09400 — AIWS 0.9.303 → 0.9.400: from strong guides to working sensors |
| [`jp-aiws-09500-research.md`](jp-aiws-09500-research.md) | JP-AIWS-09500-R — AIWS 0.9.500: research, dogfooding of 0.9.400 and first changes |
| [`jp-aiws-09500-steps456.md`](jp-aiws-09500-steps456.md) | JP-AIWS-09500 steps 4 to 6 — closure and start checks, local event record, reviewer brief |
| [`jp-aiws-09500-validation.md`](jp-aiws-09500-validation.md) | JP-AIWS-09500 — Guard en Codex, informes y regresiones |
| [`jp-aiws-antigravity-09303.md`](jp-aiws-antigravity-09303.md) | JP aiws-antigravity-2026-11-23 — AIWS 0.9.303: Antigravity as a verified third channel |
| [`jp-aiws-092-final-release.md`](jp-aiws-092-final-release.md) | JP-AIWS-092 — Renaissance final release |
| [`jp-aiws-092-fire-corrective.md`](jp-aiws-092-fire-corrective.md) | JP-AIWS-092 — fire test corrective mission |
| [`jp-aiws-092-fire-test.md`](jp-aiws-092-fire-test.md) | JP-AIWS-092 — independent fire test |
| [`jp-aiws-09201-final.md`](jp-aiws-09201-final.md) | JP-AIWS-09201-FINAL — Implement and deploy Project Persistence (A.I.W.S. 0.9.201) |
| [`jp-aiws-09201-implement.md`](jp-aiws-09201-implement.md) | JP-AIWS-09201-IMPLEMENT — Project Persistence Automation (candidate 0.9.201) |
| [`jp-aiws-09501.md`](jp-aiws-09501.md) | JP AIWS 0.9.501 — back to AI Work System (AIWS) and the Smart Routing hotfix |
| [`jp-aiws-public.md`](jp-aiws-public.md) | jp-aiws-public — AIWS ready to go public, agnostic |
| [`jp-aiws-rename.md`](jp-aiws-rename.md) | JP aiws-rename — the repository is called aiws; READMEs redesigned for phone |
| [`master-mold-legacy.md`](master-mold-legacy.md) | Master Mold historical legacy |
| [`official-fuchsia-identity.md`](official-fuchsia-identity.md) | Official fuchsia identity |
| [`openai-aiws-plugin.md`](openai-aiws-plugin.md) | OpenAI AI Work System Plugin |
| [`openai-orchestrator-skill-branding.md`](openai-orchestrator-skill-branding.md) | OpenAI Orchestrator Skill branding |
| [`openai-skill-icon-normalization.md`](openai-skill-icon-normalization.md) | OpenAI Skill icon normalization |
| [`orchestrator-always-on-kernel.md`](orchestrator-always-on-kernel.md) | Strengthen portable Orchestrator always-on kernel |
| [`orchestrator-skill-pre-eval-revision.md`](orchestrator-skill-pre-eval-revision.md) | Orchestrator Skill pre-eval revision |
| [`persist-architectural-north-star.md`](persist-architectural-north-star.md) | Plan — Persist Architectural North Star |
| [`portable-aiws-plugin.md`](portable-aiws-plugin.md) | Portable AI Work System plugin candidate |
| [`portable-north-star-consolidation.md`](portable-north-star-consolidation.md) | Consolidate and migrate the current AI Work System to its portable North Star without losing adopted useful behavior |
| [`presentation-design-skill.md`](presentation-design-skill.md) | Presentation design Skill |
| [`project-workspace-and-human-ux-conventions.md`](project-workspace-and-human-ux-conventions.md) | Project workspace, ephemeral agent work and Human-first UX conventions |
| [`repo-local-continuity.md`](repo-local-continuity.md) | Plan — Repo-local continuity (v1.0.1) |
| [`repository-hygiene-and-ownership-audit.md`](repository-hygiene-and-ownership-audit.md) | Repository hygiene and ownership audit |
| [`selective-distribution-synchronization.md`](selective-distribution-synchronization.md) | Selective distribution synchronization |
| [`semantic-data-dictionary-skill-revision.md`](semantic-data-dictionary-skill-revision.md) | Semantic Data Dictionary Skill Revision |
| [`semantic-data-dictionary-skill.md`](semantic-data-dictionary-skill.md) | Semantic Data Dictionary Skill Candidate |
| [`windows-workstation-bootstrap.md`](windows-workstation-bootstrap.md) | Workstation Bootstrap v1 |

Names: on the AIEWS to AIWS rename (plan `jp-aiws-half`, step R1) the text and file names here were normalized to AIWS, except four plans whose subject is the names themselves and that keep the old wording: `jp-aiews-09300.md`, `jp-aiws-09501.md`, `jp-aiws-rename.md`, `jp-aiws-public.md`. The original wording of the others is in Git history before that commit.

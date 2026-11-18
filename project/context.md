# A.I.W.S. — current context

**Adopted version: 0.9.2 Renaissance**, approved by the Human in JP-AIWS-092-FINAL and officially published at [v0.9.2](https://github.com/icaceresc/ai-work-system/releases/tag/v0.9.2), source commit `9d1d2438353d9b4baf7346b94fe80cf0501fabec`. The Renaissance mission is completed. Final control-only closure follows the release commit without changing its packages. Only main remains locally/remotely; experimental history is recoverable from the protected backup.

## Owners and working method

Two canonical foundations: `skills/aiws-orchestration/` owns orchestration; `worker/aiws-worker.md` owns Worker behavior. Four essential capabilities: Orchestration, Worker Core, Intelligent Routing and Project & Scratch / Persistence. Nine specialist Skills complement orchestration without adding foundations or coordination layers. Native deployment belongs to `deployment/`; manifests/builders to `distribution/` and `tools/`. Generated `dist/` is not source authority.

The Human retains strategic decisions and acceptance. Job Packets bound delegated work. Requested settings differ from observed settings; missing evidence is UNKNOWN. AIWS tracks `project/` in Git by Human decision; ephemeral work belongs in ignored `scratch/`. Native authentication, user settings, free OpenCode models and Orca Skills must be preserved.

## Adopted limits

The first integral fire test is **FAIL**, preserved in `evals/four-pillars/jp092-fire-evidence/REPORT.md` and the protected raw archive. Later CORE corrections are adopted without another fire test. Intelligent Routing remains heuristic; mathematical optimality, statistical reliability and economic/quota savings are unmeasured. Trace-detector false positives/negatives remain accepted with semantic review (`evals/four-pillars/jp092-corrective/review-2.md`). These limits authorize no new optimization mission.

## Release and recovery

See `distribution/RELEASE-0.9.2.md` and [the completed final-release plan](plans/jp-aiws-092-final-release.md) for package hashes, verification and rollback. Release CI passed; downloaded assets match approved bytes. Claude Code, Codex (global and Orca account homes), Antigravity and OpenCode have official 0.9.2, verified structurally and in fresh sessions with ten Skills. Orca remains functional; its Skills and native model settings are preserved. OpenCode settings remain unchanged. GitHub repository access remains private. Full history, reflogs, worktree changes and raw evidence are in a verified user-protected external backup: `C:/Users/<user>/.aiws/backups/renaissance-final-20261115-a7d3`. Never publish that backup or private runtime transcripts.

ChatGPT requires updating the existing Plugin, preserving its identity, permissions and integrations. Local preparation does not establish account installation. Historical decisions are in `project/plans/` and Git; prior context is preserved in Git at `58fba88:project/context.md`.

active_plan: project/plans/jp-aiws-09201-final.md

## Optional external DLC — diagram-design (Human authorization: 2026-11-16)

The Human authorizes **read-only use of the methodology** from [cathrynlavery/diagram-design](https://github.com/cathrynlavery/diagram-design) (reviewed commit `f6db0decea96de66b901331a0f79a8d4b147ebae`, Skill v2.6, MIT) as an optional external DLC for comprehensible diagrams, including ExampleCo CHURN Gold lineage, schema and Tableau handoff. It remains external to AIWS's ten canonical Skills and is never an automatic dependency or authority expansion.

For corporate work, generate self-contained offline diagrams with no remote fonts, scripts or data transmission and no personal records. This approval covers consulting the pinned instructions and writing task-authorized local diagram drafts; it does **not** authorize installing plugins, running third-party scripts, changing agent configurations, auto-updating to a new commit, uploading corporate data, or broadening per-mission permissions. Further execution or installation requires a separate source and permission review under Skill Engineering.

## Candidate 0.9.201 — continuity hook (pending Human decision)

Branch `candidate/aiws-09201` adds the optional `aiws-continuity` plugin (`deployment/continuity/`): a read-only Claude Code/Codex SessionStart hook that injects the active `project/plans/` mission, silent without one. `project/` remains the only source of truth; the setup engine, Worker Core and main packages are unchanged; Antigravity keeps the instruction method. The Human decides acceptance, integration and removal of the synthetic Codex trust entries; evidence: `evals/aiws-09201/REPORT.md` and [the completed plan](plans/jp-aiws-09201-implement.md).

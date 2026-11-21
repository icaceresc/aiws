# AIEWS (A.I.W.S.) — current context

**Adopted version: AIEWS 0.9.202 The Software Garden**, released under the Human's GO (JP-AIEWS-09202-FINAL) at [v0.9.202](https://github.com/icaceresc/ai-work-system/releases/tag/v0.9.202), annotated tag on `587228624a1bd7df4e91a63bedc45e37e70d2848` (fast-forward of `main`); control-only closure follows it. Only `main` remains locally and on GitHub; every former candidate branch (JP-AIWS-09202 to JP-AIEWS-09202-13) is recoverable from the verified bundle `C:/Users/<user>/.aiws/backups/aiews-09202-final-branches-20261121.bundle` (`git clone --mirror <bundle>`; sha256 in the `.sha256` file beside it). Branch names cited in the sections below refer to that bundle. [Completed plan](plans/jp-aiews-09202-final.md). It keeps 0.9.201 Project Persistence, adds experimental Agent Memory and restores the Evidence Loop verifier; the technical identifier stays `ai-work-system`. Previous release: [v0.9.201](https://github.com/icaceresc/ai-work-system/releases/tag/v0.9.201) (`945df5c`).

## How we work (permanent, Human decision 2026-11-20)

**Make it exist. Make it work. Make it better.**

- **Rigor, sin burocracia** — rigor, without bureaucracy.
- **Excelencia, sin perfección** — excellence, without perfectionism.
- **Autonomía, sin irresponsabilidad** — autonomy, without irresponsibility.

These mottos describe how AIE works and stay in every future AIEWS version: README, release notes and this context.

## Owners and working method

Two canonical foundations: `skills/aiws-orchestration/` owns orchestration; `worker/aiws-worker.md` owns Worker behavior. Four essential capabilities: Orchestration, Worker Core, Intelligent Routing and Project & Scratch / Persistence. Nine specialist Skills complement orchestration without adding foundations or coordination layers. Native deployment belongs to `deployment/`; manifests/builders to `distribution/` and `tools/`. Generated `dist/` is not source authority.

The Human retains strategic decisions and acceptance. Job Packets bound delegated work. Requested settings differ from observed settings; missing evidence is UNKNOWN. AIWS tracks `project/` in Git by Human decision; ephemeral work belongs in ignored `scratch/`. Native authentication, user settings, free OpenCode models and Orca Skills must be preserved.

## Adopted limits

The first integral fire test is **FAIL**, preserved in `evals/four-pillars/jp092-fire-evidence/REPORT.md` and the protected raw archive. Later CORE corrections are adopted without another fire test. Intelligent Routing remains heuristic; mathematical optimality, statistical reliability and economic/quota savings are unmeasured. Trace-detector false positives/negatives remain accepted with semantic review (`evals/four-pillars/jp092-corrective/review-2.md`). These limits authorize no new optimization mission.

## Release and recovery

See `distribution/RELEASE-0.9.2.md` and [the completed final-release plan](plans/jp-aiws-092-final-release.md) for package hashes, verification and rollback. Release CI passed; downloaded assets match approved bytes. Claude Code, Codex (global and Orca account homes), Antigravity and OpenCode have official 0.9.2, verified structurally and in fresh sessions with ten Skills. Orca remains functional; its Skills and native model settings are preserved. OpenCode settings remain unchanged. GitHub repository access remains private. Full history, reflogs, worktree changes and raw evidence are in a verified user-protected external backup: `C:/Users/<user>/.aiws/backups/renaissance-final-20261115-a7d3`. Never publish that backup or private runtime transcripts.

ChatGPT requires updating the existing Plugin, preserving its identity, permissions and integrations. Local preparation does not establish account installation. Historical decisions are in `project/plans/` and Git; prior context is preserved in Git at `58fba88:project/context.md`.

active_plan: none

## Optional external DLC — diagram-design (Human authorization: 2026-11-16)

The Human authorizes **read-only use of the methodology** from [cathrynlavery/diagram-design](https://github.com/cathrynlavery/diagram-design) (reviewed commit `f6db0decea96de66b901331a0f79a8d4b147ebae`, Skill v2.6, MIT) as an optional external DLC for comprehensible diagrams, including ExampleCo CHURN Gold lineage, schema and Tableau handoff. It remains external to AIWS's ten canonical Skills and is never an automatic dependency or authority expansion.

For corporate work, generate self-contained offline diagrams with no remote fonts, scripts or data transmission and no personal records. This approval covers consulting the pinned instructions and writing task-authorized local diagram drafts; it does **not** authorize installing plugins, running third-party scripts, changing agent configurations, auto-updating to a new commit, uploading corporate data, or broadening per-mission permissions. Further execution or installation requires a separate source and permission review under Skill Engineering.

## Project Persistence (0.9.201)

Every AIWS-managed repository has `project/context.md` and `project/plans/`; `deployment/setup/aiws_setup.py init` creates them idempotently. The `aiws-continuity` plugin (`deployment/continuity/`) gives Claude Code, Codex, Antigravity and OpenCode one read-only core: READ at session start, VERIFY at turn end, `check` on demand. Hooks never write, close or approve; the mission's writer keeps that duty. It is installed by the setup engine as `continuity:*` beside the hook-free main plugin. Codex runs its hooks only after the Human trusts them with `/hooks`; OpenCode reports turn-end findings at the next user turn. Evidence: `evals/aiws-09201/evidence/final-acceptance.md` and [the completed plan](plans/jp-aiws-09201-final.md). The three synthetic Codex trust entries recorded in `evals/aiws-09201/REPORT.md` still await the Human's removal decision.

## AIEWS 0.9.202 Simple Agent Memory (JP-AIEWS-09202-13, completed, candidate not published)

Branch `candidate/aiews-09202-13-simple-memory` from `ee1fc5e` ([completed plan](plans/jp-aiews-09202-13-simple-memory.md); evidence `evals/aiews-09202-13/REPORT.md`; release note `distribution/RELEASE-0.9.202.md`). By Human decision the certified-learning line (JP-08 to JP-12, NOT READY) is abandoned for a practical memory. One local SQLite + FTS5 store per workstation (`~/.aiws/memory/memory.db`), carried by the `aiws-continuity` hook plugin (`hooks/aiews_memory.py`): automatic recall at session start, a once-per-session save reminder at turn end, read-only review, Human-gated forget with restore, portable export/import with SHA-256 and integrity check; scopes per project. `hooks/aiws_project.py` completes `project/` only in adopted repositories. The JP-12 verifier lives byte-identical in `deployment/evidence-loop/`. Nine live scenarios PASS with Claude Code and Antigravity by hooks; Codex in Orca recalls automatically since the Human trusted the hooks with `/hooks` in Orca's managed account home (plugins junctioned to `~/.codex`, trust per home). Agents maintain memory autonomously (tag, merge, forget with history, snapshots and restore); only the Human can purge. The candidate is installed on this workstation (all components PASS; back to 0.9.201 with `aiws_setup.py rollback`, repeated per apply, first backup `20261120T225448973597Z`, or `apply` from `v0.9.201`). Publication awaits the Human's GO; `main` is unchanged.

## Next: AIEWS 0.9.300 (not started)

The Human will direct 0.9.300 from Orca through a Strategic Companion they configure (name, personality and settings belong to the user; none is an official AIEWS identity). Hierarchy: Human → Strategic Companion → Project Orchestrators → Workers. AIEWS Core provides Project Persistence, Agent Memory, Evidence Loop, Orchestration and Smart Routing, and stays independent of Orca, models and providers; the Companion uses Orca's native capabilities before new integrations. No 0.9.300 mission or plan exists until the Human starts one.

# AI Work System (AIWS) — current context

AIWS is a general-purpose, open-source system (`icaceresc/aiws`) that makes agentic work more reliable and verifiable. Rules live in code where a check can enforce them, in short instructions where judgment is needed. Keep this file short: the session-start hook includes it whole or not at all.

**Adopted version: AIWS 0.10.1** ([release note](../distribution/RELEASE-0.10.1.md), tag `v0.10.1`). Releases 0.9.300 to 0.9.501 spelled the name AIEWS; setup is a clean install and migrates neither AIEWS nor 0.9.2 ([upgrade](../docs/upgrade-from-0.9.md)).

active_plan: project/plans/jp-aiws-half.md

## How we work (permanent, Human decision 2026-11-20)

**Make it exist. Make it work. Make it better.**

- **Rigor, sin burocracia** — rigor, without bureaucracy.
- **Excelencia, sin perfección** — excellence, without perfectionism.
- **Autonomía, sin irresponsabilidad** — autonomy, without irresponsibility.

These mottos stay in every future AIWS version: README, release notes and this context.

## Roles and owners

Fast lane: one agent does the task directly; a coordinating agent only for hours of work or parallel parts; independent cross-family review only for risk (public code, security, data, anything irreversible); the guard, checks, CI and the Human's decisions stay in every lane.

Human (decides) → Head of Engineering (Orca bot: task prompts, gates, evidence review, never executes) → agent(s). The Core depends on no tool, model or provider.

One owner per rule: `worker/` Worker behavior; `skills/` orchestration and `skill-engineering` (domain Skills: [aiws-skills](https://github.com/icaceresc/aiws-skills)); `integrations/orca/` routing, bot profile; `deployment/` setup, continuity, Evidence Loop; `tools/`, `distribution/` checks, builds (`dist/` is not source). Merging: [auto-merge policy](../docs/auto-merge-policy.md).

## Limits and runtime

- Publication and releases are the Human's. Ephemeral work: ignored `scratch/`; private terms: ignored `local/`.
- First fire test FAIL ([report](../evals/four-pillars/jp092-fire-evidence/REPORT.md)); 0.9.400 closed its credential exposure. Accepted limits are in the release notes and authorize no new mission.
- Setup owns `~/.aiws`, never deletes old homes; undo: `aiws_setup.py rollback --backup <id>`. Codex hooks need `/hooks` trust after plugin changes. Memory, events: [continuity](../deployment/continuity/README.md).
- History: tags `archive/pre-half-cut`, `archive/evals-2026-12`; `CHANGELOG.md`. Checks from recurring corrections: idea from Lauren Tan's brainmaxxing (MIT, no text copied).

## diagram-design (Human authorization, 2026-11-16)

Optional: **read-only use of the methodology** of [diagram-design](https://github.com/cathrynlavery/diagram-design) at `f6db0decea96de66b901331a0f79a8d4b147ebae` (MIT) for local diagrams; not a dependency. Corporate work: offline, self-contained, no remote resources, transmission or personal records. **Not** authorized: installing plugins, third-party scripts, agent configuration changes, auto-update, uploading corporate data, broader permissions.

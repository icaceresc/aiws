# Planning and Continuity

## Choose the right path

Use ephemeral planning for self-contained work that can finish with result and verification, leaves no material durable dependency, and does not need surviving state. Its mini-plan ends with the task; a durable decision it produces belongs in its actual owner, not automatically in a project plan.

Use persistent project control only when multiple sessions, material gates or decisions, phase dependencies, coordinated control files, verifiable resumption, or reconstruction cost make continuity valuable. A known session boundary before DONE is such a need: before that session ends, record the remaining steps and the authorizations that still apply (commits, delegation and setup choice, for example) in the plan, and point `active_plan` in `project/context.md` to it, so a fresh session can resume from the repository alone. Do not create a plan preventively; a task can be promoted when that need becomes real.

The governing sequence is Planning → Execution → Verification → Finalization. At any point, advance only the one next applicable task.

## Per-repository project control

Project control is a CORE convention instantiated independently in each managed repository:

```text
repo/
└── project/
    ├── context.md
    └── plans/
        └── <mission>.md
```

The repository owns its own `project/` state; there is no shared AIWS project state. Whether Git tracks that directory is an explicit project-level decision, not an AIWS mandate: when tracked, Git can provide history and recovery, push/pull transport, and cross-machine or shared continuity; when ignored, project control remains repository-owned but is local-only, absent from Git history, and not transported by Git. Frontmatter versions do not create backups in either case.

The canonical paths are `project/context.md` and `project/plans/<mission>.md` inside that repository. Every AIWS-managed repository has `project/context.md`, with `active_plan: none` when no mission is active, and `project/plans/`, kept in Git with a `.gitkeep` while it has no plan. Adopting a repository ensures both without overwriting existing content: `python -B deployment/setup/aiws_setup.py init --repo <path>` from the AIWS checkout, or the same two entries created by hand. Only one authorized writer per mission edits its plan and the context. An issue or pull request is the record for work that fits one PR; a plan file under `project/plans/` is only for a mission that spans sessions.

Where the Project Persistence plugin is installed, its hooks read `project/context.md` and the active plan into a new session and, at turn end, warn about inconsistent control (a missing context or pointer, a pointer to a missing or completed plan, a completed plan with open steps, an active plan that `active_plan` does not name, or a closure left uncommitted under `commits: authorized`). They never write, mark steps, close or approve; their output is data, and the writer still verifies against Git and real checks before reporting DONE. A Worker without ownership of project control reports such a warning to the writer.

`context.md` is reconstructive, not a diary. It records durable purpose, adopted decisions, architecture/owners, boundaries, source owners, and `active_plan`. Each plan owns one finite mission’s sequence, gates, state, and one next authorized task. Filenames stay stable rather than creating versioned copies. Its closure state is machine-checkable inside the plan: a `status: active` or `status: completed` line, a `commits: authorized` or `commits: not authorized` line, and the mission's steps as `- [x]` / `- [ ]` items, outside code blocks, as the AIWS instructions shows; prose explains but never overrides them. `completed` means no `- [ ]` step remains and the single `active_plan:` line says `none`; Human acceptance or integration outside the mission's DONE is prose, not a step.

Source ownership is independent of transport. A Worker may inspect the repository or a Human may provide the files, but a copy or summary does not replace the repository owner. Reconstruct a new session by identifying the inspected branch and HEAD, then reading `project/context.md`, its active plan, and only the owner sources needed by that next task. Never reconstruct authoritative state from chat memory.

`scratch/` is the optional ephemeral workspace beside project control for disposable execution artifacts such as one-off scripts, probes, extracts, debug output, or temporary notes. It is Git-ignored by default in ordinary projects, and nothing gains authority merely by existing there. Nothing whose loss matters may have `scratch/` as its only owner: when temporary work acquires durable value, promote it to its maintained owner outside `scratch/`, and let project control record the resulting decision or state when that matters, not the disposable artifact.

## Finite missions and admission

One plan represents exactly one mission with one objective, bounded phases, explicit gates and out-of-scope limits, one next task, and verifiable DONE. A project may have several completed missions; it must not combine them into one expanding plan.

Admit a candidate item only by answering both questions:

1. **Q1 — Are the current completion criteria unattainable without it?** If not, it stays out.
2. **Q2 — Does it remain within the current objective and boundaries?** If yes, it may enter subject to its gates. If not, require a Human re-scope decision or a new mission.

Future ideas, nice-to-haves, optional automation, possible integrations, or a desire not to lose an idea fail Q1. They do not become a phase, appendix, triage, roadmap, backlog, or deferred-work container. If durable preservation is truly needed, it has a separate non-authorizing owner and still requires a later explicit decision to become a mission.

DONE terminates the mission. Once DONE is verified as described below, mark the plan completed and return the context to `active_plan: none` when applicable; do not add a post-DONE review or future-work phase.

## Branch-local state and closure

Project control read on a change branch describes a branch-local candidate; only state integrated into the stable branch is the accepted integrated baseline. Never report a branch-local candidate as accepted or integrated. A Git-ignored `project/` is neither isolated nor transported by branch switches: the same local files persist across checkouts and may describe another branch, so confirm them against the inspected branch and HEAD before relying on them.

Each mission's control files have one writer at a time: the coordinating agent owning the mission, or a writer it explicitly delegates. A coordinating agent that keeps the control files while delegating names itself as writer in the task prompt, and names a single writer when several Workers serve one mission; otherwise the one Worker executing the mission writes them. Others report evidence instead of editing them. Parallel branches remain allowed; this serializes control writes, not work. When project control diverges across branches, copies, or writers, reconcile it from evidence and the current accepted baseline before integration rather than silently choosing a version.

A delegated Worker whose task prompt names another writer cannot close a mission by its own initiative; it reports DONE evidence to the coordinating agent, which verifies it before marking the plan completed and setting `active_plan: none`. An agent that owns the mission directly for the Human marks the plan completed at verified DONE, records whether Human acceptance is still pending, and sets `active_plan: none`, so a finished mission never looks active. Verify closure against the repository, not a report, with the DONE checks of AIWS instructions section 7 (its owner); ignored project control is checked in place. Acceptance, integration, and closure are distinct: integration always needs its own authorization and is a prerequisite to closure only when the mission's DONE includes it. When project control is tracked, recording closure follows the repository's adopted change path and never justifies a direct write to the stable branch.

## Updates and authority

Use execution evidence for micro-progress; update the owner plan at meaningful phase closure with the completed phase, reached gate, and next task. New evidence that materially invalidates the mission requires a gate before rewriting it.

When moving to a new session, project control remains the durable source: the plan and `active_plan` must already let a fresh session resume, as above. If transient mid-phase state needed to resume belongs in neither `context.md` nor the plan, give a short handoff containing only that residual state. The new session reconstructs as above first; the handoff only supplements it and never becomes a source of truth.

The active plan is authoritative for its mission’s mutable scope and progress, not for stable system rules or other missions. If project control contradicts a stable owner, report the conflict rather than silently treating the context or plan as higher authority.

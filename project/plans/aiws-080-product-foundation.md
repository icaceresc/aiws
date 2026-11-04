---
artifact_id: plan_aiws_080_product_foundation
artifact_version: 1
artifact_type: plan
owner: aiws_orchestrator
status: candidate
baseline: b2655aa95ed0f41f8b150e3069d6ce095a97815e
---

# AIWS 0.8.0 — Product Renaissance

## Objective

Ship a simpler, standards-driven, comprehensible AI Work System 0.8.0 while retaining useful validated methodology and preserving historical source in Git history. The product exposes two user-facing families: Orchestrator distributions and Worker Core deployments. The portable methodology remains canonical, not duplicated per agent.

## Human decisions approved on 2026-11-04

- Adopt 0.8.0 as a meaningful release of product structure and multi-agent operability, not just a version bump.
- Five intended Orchestrator distribution destinations: ChatGPT, Codex, Claude Code, Antigravity and OpenCode.
- Four intended Worker Core destinations: Codex, Claude Code, Antigravity and OpenCode.
- Remove `legacy/` from the new release tree; preserve its emotional and historical contents in Git history, without rewriting or deleting historical commits.
- Audit every current directory and file for a defensible owner and purpose. Retain, merge, relocate or remove only after dependency and historical-reference checks.
- Keep Orca the preferred optional multi-agent coordination runtime, not a portable-core dependency.
- Build understanding for the creator and future collaborators: explain the product, sources, generated packages, install paths and verification.

## Current evidence and baseline

- `main` HEAD at mission creation: `b2655aa95ed0f41f8b150e3069d6ce095a97815e`, AIWS version 0.7.1.
- The repository already implements five canonical Orchestrator Skills, one portable `worker/worker_core.md`, OpenAI and Claude distribution builders, Windows bootstrap for Codex/Claude/Antigravity, specialist evals and CI.
- `distribution/README.md` currently supports exactly two distribution targets (OpenAI and Claude); Antigravity and OpenCode distributions are not yet implemented.
- The current tree contains 105 tracked files, including 18 under `legacy/` and 6 non-authoritative `orchestrator/` redirects. These counts are audit scope, not a deletion mandate.
- Neither new platform is presently demonstrated to have a functioning AIWS native distribution plus Worker Core by this audit.

## Product and ownership constraints

- Exactly one canonical owner for each general behavioral rule or specialist methodology. Preserve source neutrality: `skills/` owns Orchestrator methodologies; `worker/worker_core.md` owns Worker behavior.
- Plugins are user-facing installations/adapters, not five copies of the source; ChatGPT and Codex may continue sharing a package builder if their requirements remain compatible.
- OpenCode may load portable Skills and instructions natively; only add executable JavaScript plugins if a tested capability demands it.
- Use only the native, current, supported mechanisms of each target; no invented installation flags, hidden privileged access, or credential transfer.
- A plugin can be present alongside the Worker Core on a single agent; task assignment defines its role. Native permission modes and AIWS autonomy gates remain separate.
- Treat self-improvement as controlled development with reproducible tests, evidence, independent review and Human approval, not autonomous self-publishing.
- Respect repository-approved toolchains, isolated branches, PR review, required checks and explicit integration authorization.
- Keep source, generated packages, temporary material and private configuration separate. Do not package `project/`, `legacy/`, secrets or unrelated source files.
- No subscription purchase, account changes, secret read, customer data access, installation on another workstation, stable-branch merge, tag or published release is authorized by this plan alone.

## Phases and one next task

1. **Inventory & source ownership (ACTIVE):** Inspect all tracked files, entrypoints, consumers, build/CI dependencies and current platform contracts. Produce a concise keep/change/remove matrix and a creator-facing explanation. Confirm link/reference breakage before any removal. Outcome: defensible scope and dependency map.
2. **Minimal product architecture (BLOCKED by phase 1):** Refine public vocabulary and conceptual structure around Orchestrator distributions and Worker Core deployments. Choose the smallest directory changes that reduce real ambiguity. Human A3 gate on material ownership/path restructuring before implementation.
3. **Platform distribution adapters (BLOCKED):** Keep existing OpenAI/Claude builds working. Develop/verify Antigravity and OpenCode distribution mechanisms and their canonical Skill parity, only where supported by verified current CLI/schema.
4. **Worker Core adapters & workstation support (BLOCKED):** Extend installation and verification to OpenCode; verify installed Codex, Claude, Antigravity remain unchanged. Keep one canonical Worker Core.
5. **Removal and consolidation (BLOCKED):** Remove `legacy/` from the current release tree after demonstrating it stays retrievable by baseline Git commit. Evaluate `orchestrator/` redirects and completed-plan or documentation redundancy individually. Update only current references; preserve historical records as historical records.
6. **Real-use evaluation and release gate (BLOCKED):** Build and validate all packages; run CI, fresh-session native-load canaries, at least one supervised A0 and one bounded A1 Orca Job Packet for each new Worker, verify no regression and independently review the diff. Human approves integration, deployment, version bump and release publication separately.

**Next authorized task:** Perform read-only inventory and produce evidence-backed ownership/removal proposals for the existing 0.7.1 tree; no broad cleanup before this audit.

## Verification / DONE

- The release has a readable product map explaining inputs, outputs, owners, installation, execution, and how to upgrade/roll back.
- Five intended Orchestrator destinations have validated packages or native Skill distributions with observed load evidence; four intended Workers have native Worker Core loading with observed task-execution evidence. Unavailable target capabilities are not falsely marked PASS.
- Each retained tracked file has a documented or inferable necessary purpose; there are no known duplicate behavior owners or broken references.
- The `legacy/` path is absent from the 0.8.0 release tree and the predecessor history can still retrieve it.
- Canonical Skill parity, package membership, platform validations, Windows bootstrap tests and required CI pass; failures remain blockers unless the Human explicitly accepts the risk.
- Human has reviewed the result, approved the release, and the plan is closed after integration and publication evidence. Version `0.8.0` is not declared released until then.

## Stop conditions

- A proposed removal would erase unique adopted methodology or required operational evidence.
- A referenced file, CLI behavior, permission requirement or plugin schema cannot be verified.
- A platform cannot actually load the proposed package or local credentials are necessary.
- Unrelated or dirty work is detected on a real working checkout; changes exceed mission scope.
- Review/CI fails, or a material architecture decision has not passed the Human gate.

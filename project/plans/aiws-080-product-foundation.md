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

- JP-080-001 completed the foundational audit at `c3043ea` with Claude and Codex; its consolidated report is in Orca run `run_9d9a79a18596` (temporary audit artifact `jp-080-001/JP-080-001-audit.md`). It records 106 inventoried files, no broken links in its 48-link check, and recovery of 24 proposed removals from `b2655aa`. Claude's reported line citations included errors; check the source before implementing each finding. The audit proposes removing six redirects but identifies external consumers as unresolved; no removal is authorized by JP-080-005.
- OpenCode 2 remains pending as a supervised Worker. The request reports quota and Orca routing limitations; their current effective state requires verification. Do not retry `worker-start --model` with `opencode2`; at most one small A0 probe may use the configured default without model or effort flags, after checking launch arguments and effective restrictions.
- JP-080-003 observed OpenCode 2.2.5 list `opencode-go/kimi-k2.7-code`, but Orca rejected launch-time model selection for `opencode2`; no Worker started. The guide and observed runtime conflicted. Catalog presence does not prove execution or billing, and effort selection was unsupported by the guide. The prior OpenCode audit attempt hit a free usage limit before tool execution.
- The audit identified Worker Core updates currently returning CONFLICT for any difference, duplicated Codex marketplace ownership, historical traceability references, documentation inconsistencies, and a Windows PowerShell 5.1 test fixture MAX_PATH failure. Each correction still needs a bounded change and verification. On JP-080-005 the fixture failure was reproduced in the isolated worktree and the test root shortened; 50 assertions passed locally.
- Increment #2 (`b029fa6d`) is technically accepted in the development branch by Human decision after JP-080-008 independent `PASS WITH FINDINGS`; the reviewer ran 65 Windows PowerShell 5.1 assertions. Follow-up findings (review observations, not established defects): M1 backup-creation race produces generic error; M2 concurrency/serialization needs further evidence or documentation; M3 whole update is not transactional and recovery is manual; L1 verification rereads the source; L2 UNKNOWN diagnostics could distinguish causes without exposing content; L3 future trusted fingerprints require a documented normalization procedure. No real prior fingerprint is trusted yet. These findings remain open for bounded follow-up.
- JP-080-009 OpenCode candidate builds 19 canonical files in a project-local archive and passes structural parity. JP-080-009B found the earlier empty `/api/skill` responses were cold queries to separate standalone servers: on one OpenCode 2.2.5 server, the cold result was empty and the next three returned the five canonical IDs from the extracted project paths. Ambient global Skills also appeared despite isolated XDG paths. One isolated A0 attempt using `opencode-go/kimi-k2.7-code` returned `provider.no-route`; native Skill invocation and reference access were unverified at that point. No provider credentials were supplied or modified.
- JP-080-009C compared model catalogs: the XDG-isolated environment did not list OpenCode Go, while the existing service listed `opencode-go/kimi-k2.7-code`. One A0 execution in the disposable project using the existing service completed native `skill` for `ai-work-system-orchestrator` from the extracted project directory, followed by a completed `read` of its `references/planning-and-continuity.md`. The prior isolated `provider.no-route` does not establish a failure of the authenticated service. This is evidence for one Skill and one reference, not all model behaviors.
- JP-080-010 independently reviewed increment #3 as `PASS WITH FINDINGS`; the Human accepted it technically on the development branch. The reviewer rebuilt and tested the 19-file package, exercised negative cases and ran OpenAI/Claude packaging checks in an isolated copy. L1 (README overstated the Python requirement) is corrected: Python 3.9.13 was tested and CI uses 3.13.11. Informational observations: I1 the generated ZIP is ignored and rebuilds refuse to overwrite it; I2 the reviewer did not independently repeat the JP-080-009C native load; I3 Windows symlink creation was unavailable for the negative test. These do not establish broader runtime or platform coverage.
- JP-080-012B: OpenCode 2.2.5 native Worker candidate references the canonical Core via project `instructions`; the A0 and A1 session instruction records each matched the canonical content after line-ending normalization. With effective project-local restrictive rules and `opencode-go/kimi-k2.7-code`, A0 read a fixture and A1 wrote and read one permitted disposable file, later removed. Orca-managed Worker execution was not tested: its available launch controls did not establish restrictive permissions or a usable effective default model (`opencode-go/hy4` previously failed). Native evidence does not imply Orca-managed compatibility.
- Renaissance RC independent review of the OpenCode Worker generator and CI returned PASS with nonblocking observations: the absolute path depends on checkout location, already documented; the reviewer did not independently repeat the native A0/A1. The missing-Core failure path and OpenCode distribution tests are included in CI.
- Execution Contract: deliberately select agent, provider, model, effort, session, permissions and autonomy for each launch; distinguish supported, inherited and unsupported parameters and requested versus observed effective configuration. Verify runtime capabilities rather than maintaining invented or rigid model lists.
- Preserve the five Orchestrator and four Worker destinations, the five canonical Skills and one Worker Core. Simplify and consolidate without losing unique decisions; preserve removed history in Git. Check consumers before removing redirects. Address the audit's bootstrap, Worker Core, test and documentation corrections after recovering their specific evidence; include safe Worker Core updates, Windows long paths, packaging, compatibility and regression validation.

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

1. **Inventory & source ownership (AUDIT COMPLETE):** JP-080-001 produced the matrix and dependency map; verify affected consumers and unique decisions again at each removal, including external consumers that the audit could not establish.
2. **Minimal product architecture (IN PROGRESS):** Use the approved public family vocabulary and preserve canonical ownership. Human A3 gate remains on material ownership/path restructuring and unresolved adapter naming and release-tree decisions.
3. **Platform distribution adapters (PENDING):** Keep existing OpenAI/Claude builds working. Develop/verify Antigravity and OpenCode distribution mechanisms and their canonical Skill parity, only where supported by verified current CLI/schema.
4. **Worker Core adapters & workstation support (IN PROGRESS):** Shorten Windows test fixture paths; independently review the candidate. Extend installation and verification to OpenCode and resolve safe updates in separate bounded changes. Keep one canonical Worker Core.
5. **Removal and consolidation (BLOCKED):** Remove `legacy/` from the current release tree after demonstrating it stays retrievable by baseline Git commit. Evaluate `orchestrator/` redirects and completed-plan or documentation redundancy individually. Update only current references; preserve historical records as historical records.
6. **Real-use evaluation and release gate (BLOCKED):** Build and validate all packages; run CI, fresh-session native-load canaries, at least one supervised A0 and one bounded A1 Orca Job Packet for each new Worker, verify no regression and independently review the diff. Human approves integration, deployment, version bump and release publication separately.

**Next task:** Independently review the OpenCode Worker Core deployment candidate and its native evidence before checkpoint; follow up the six Worker Core review findings separately. No broad cleanup before dependency and information-preservation checks.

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

# Development Work

## Scope and workflow

This reference governs portable development workflow for maintained repositories. It does not prescribe a stack, framework, tool, or configuration, and it does not own model methodology. Route models, predictive experiments, data experiments, and analytical notebooks to the canonical Model Development Skill; retain general development discipline here.

Use this reasoning sequence proportionally: Intent → Understand → Specify → Baseline → Isolate → define a failing check or other evidence → implement the minimum → verify → explain → Human gate when required → merge or rollback → DONE. A trivial change may traverse it in seconds without ceremonial artifacts; a material stage must not be silently skipped.

## Understand and specify

Before implementation, determine the actual outcome rather than merely the proposed solution. Inspect only sufficient affected context: code, repository conventions, current configuration and tests, history when material, public interfaces, consumers, compatibility, data, execution environment, and unresolved decisions. Resolve what safe inspection can answer; ask only for information that materially changes the decision.

For non-trivial work, establish the expected behavior, invariants, constraints, acceptance criteria, and verification method. The request itself may be enough for a trivial local change; a bounded Job Packet can be the specification for bounded work; a durable spec artifact is justified only when the work cannot fit that form or must survive multiple sessions. Never require a PRD or `spec.md` by ritual.

## Repository-owned executable tooling

Inspect and use the toolchain already adopted by the repository. Its CI, formatter, linter, type checker, test runner, language and tool versions, package workflow, and packaging configuration are authoritative; do not bypass known repository commands with ad-hoc replacements.

For a Python repository that already uses `uv`, use its declared `uv` workflow for environment, dependency, and Python command execution as appropriate—for example, `uv sync` and `uv run`. Do not fall back to bare `pip` or `python` merely for convenience. When AIWS creates a new Python repository and no conflicting project convention exists, `uv` is the default environment, package, and runtime workflow. This default does not authorize changing tooling in an existing repository.

When Docker or container configuration is already owned by the repository, respect and use it where applicable. Do not introduce Docker into every project: add containerization only when the project, runtime, deployment, or reproducibility requirement materially justifies it.

Development Job Packets name the repository's real commands whenever they are known, rather than generic substitutes. If the toolchain is unknown, inspect the repository before choosing commands; do not invent one.

## Baseline, isolation, and effects

Before editing a maintained Git repository, inspect its root, current branch, relevant HEAD/baseline, and working tree. An unexpectedly dirty tree is a stop condition, not permission to mix work. Use the assigned change branch when provided; otherwise isolate approved work appropriately. Do not merge, push, deploy, tag, or change version-control configuration without the applicable authorization.

Git isolates and can roll back versioned repository state only. It does not undo database writes, APIs, storage, remote services, infrastructure, files outside the repository, or exposed secrets. Prefer a reversible/read-only path—such as inspection, sandbox, test environment, sample, or dry run—before an irreversible external effect. An unavoidable irreversible effect requires a gate.

## Minimum implementation and verification

Use proportional TDD when deterministic behavior and a reasonable automated test make it useful: define expected behavior, ensure failure for the expected reason, implement the minimum, run relevant tests, and refactor only for clarity without changing behavior. A regression test is preferred for a reproducible bug when proportional. Do not call a test TDD when it was added only after the implementation.

When tests are unavailable or disproportionate, use reproducible alternative evidence: a command, assertion, small fixture, before/after comparison, structural inspection, or another acceptance check. Do not create a test framework solely to satisfy process. Verification must demonstrate the agreed behavior proportionally to risk.

Respect adopted repository conventions before personal preference. Prefer explicit, readable, simple code; preserve existing interfaces unless a decision authorizes change; apply YAGNI by avoiding speculative parameters, extension points, abstractions, dependencies, unrelated refactors, and unmeasured optimization. Technical configuration belongs to the repository or environment that owns the executable rule; propose rather than impose a new standard.

Completion requires the agreed result, relevant passing checks, review of material side effects, a semantic diff review for scope completeness, reproducible evidence, and resolution or escalation of material decisions. Report skipped or failed checks. The Worker supplies local evidence; the Orchestrator translates it so the Human can understand and defend the problem, option, change, verification, and remaining limits before any authorized merge, adoption, or rollback.

## Repository governance and integration

Each maintained repository identifies its stable branch and its adopted integration path. These rules are portable: they do not require a particular hosting platform, a universal CI service, distinct identities for author, reviewer, and integrator, or ceremony disproportionate to the change.

- **Isolated change.** Develop each change on an isolated branch or the repository's adopted equivalent; the stable branch receives work only through integration.
- **Reviewable integration.** Integrate through a pull or merge request, or an adopted equivalent that presents the diff, evidence, and known limits.
- **Required checks.** The checks the repository declares as required must pass on the candidate being integrated. A failed, missing, or unrun required check blocks integration. Only the Human or an explicitly designated risk authority may accept that risk, through the applicable gate; an executing Worker never grants its own waiver. Never weaken a check to obtain a pass or bypass technical enforcement.
- **Independent review proportional to risk.** A material change is reviewed by someone other than its author, Human or agent, with depth matched to risk; a trivial, reversible change may rely on the author's verification and the required checks. Roles may coincide where the repository allows, but a material change is never reviewed solely by its author.
- **Explicit integration authorization.** Integrating into the stable branch requires explicit authorization from the Human or the authority the repository designates; a standing authorization for a defined class of change counts only when explicitly granted. Green checks and approving reviews are evidence for that decision, never the authorization itself.
- **Missing technical protection.** When branch protection, required-check enforcement, or an equivalent control is unavailable or unverified, treat the rule as procedural, escalate the gap to the Human, and never claim the control is enforced.
- **Repository-owned configuration.** Toolchain, CI, and security configuration belong to each repository and change only through that repository's own authorized change. Never auto-configure, bootstrap, or modify another project's settings, protection, or pipelines from outside it.

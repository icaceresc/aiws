# Development Work

## Scope and workflow

This reference owns mission boundaries and integration governance for repository work. Route software implementation, debugging, review and testing methodology to the optional AIWS Development Skill (`aiws-development`, package `aiws-skills`), and models, predictive experiments, data experiments and analytical notebooks to Data Science (same package). Without the package this Skill and the repository's own tooling govern. Neither specialist changes the Human gates or repository-owned tooling.

Use this reasoning sequence proportionally: Intent → Understand → Specify → Baseline → Isolate → define a failing check or other evidence → implement the minimum → verify → explain → Human gate when required → merge or rollback → DONE. A trivial change may traverse it in seconds without ceremonial artifacts; a material stage must not be silently skipped.

## Understand and specify

Before implementation, determine the actual outcome rather than merely the proposed solution. Inspect only sufficient affected context: code, repository conventions, current configuration and tests, history when material, public interfaces, consumers, compatibility, data, execution environment, and unresolved decisions. Resolve what safe inspection can answer; ask only for information that materially changes the decision.

For non-trivial work, establish the expected behavior, invariants, constraints, acceptance criteria, and verification method. The request itself may be enough for a trivial local change; a bounded task prompt can be the specification for bounded work; a durable spec artifact is justified only when the work cannot fit that form or must survive multiple sessions. Never require a PRD or `spec.md` by ritual.

## Repository-owned executable tooling

Route executable tooling decisions, including `uv sync`, `uv run` and conditional Docker use, to the optional AIWS Development Skill (`aiws-development`, package `aiws-skills`) when installed. Honor the repository's existing toolchain and do not change it without the applicable authorization.

Development task prompts name the repository's real commands whenever they are known, rather than generic substitutes. If the toolchain is unknown, inspect the repository before choosing commands; do not invent one.

## Baseline, isolation, and effects

Before editing a maintained Git repository, inspect its root, current branch, relevant HEAD/baseline, and working tree. Work on the assigned change branch, or create one from the current HEAD before writing a material change or anything that will be committed; only a trivial uncommitted edit the Human requested may be made in place on the stable branch. A dirty tree is never permission to mix work: leave changes you did not make untouched and out of your commits, and stop only when the change cannot be separated from them safely; never stash, reset, clean, or overwrite them to proceed. Do not merge, push, deploy, tag, or change version-control configuration without the applicable authorization.

Git isolates and can roll back versioned repository state only. It does not undo database writes, APIs, storage, remote services, infrastructure, files outside the repository, or exposed secrets. Prefer a reversible/read-only path—such as inspection, sandbox, test environment, sample, or dry run—before an irreversible external effect. An unavoidable irreversible effect requires a gate.

## Verification and completion

Require proportional evidence for the agreed behavior and material side effects, including a semantic diff review. When a failing check is used as evidence, establish failure for the expected reason. Proportional TDD is useful when deterministic behavior and reasonable automation permit it; a test added only after implementation is not TDD. Assess unnecessary scope and complexity against YAGNI. The Worker supplies local evidence; Orchestration verifies it against the mission, reports skipped or failed checks, and escalates material decisions. Development owns implementation and testing practice; no green check alone authorizes integration.

## Repository governance and integration

Each maintained repository identifies its stable branch and its adopted integration path. These rules are portable: they do not require a particular hosting platform, a universal CI service, distinct identities for author, reviewer, and integrator, or ceremony disproportionate to the change.

- **Isolated change.** Develop each change that will be integrated on an isolated branch or the repository's adopted equivalent; the stable branch receives work only through integration.
- **Reviewable integration.** Integrate through a pull or merge request, or an adopted equivalent that presents the diff, evidence, and known limits.
- **Required checks.** The checks the repository declares as required must pass on the candidate being integrated. A failed, missing, or unrun required check blocks integration. Only the Human or an explicitly designated risk authority may accept that risk, through the applicable gate; an executing Worker never grants its own waiver. Never weaken a check to obtain a pass or bypass technical enforcement.
- **Independent review proportional to risk.** A change that carries risk (public code, security, data, anything irreversible) is reviewed by someone other than its author, Human or agent, with depth matched to the risk; any other change, including a substantial reversible one, may rely on the author's verification and the required checks. Roles may coincide where the repository allows, but a risky change is never reviewed solely by its author.
- **Explicit integration authorization.** Integrating into the stable branch requires explicit authorization from the Human or the authority the repository designates; a standing authorization for a defined class of change counts only when explicitly granted. Green checks and approving reviews are evidence for that decision, never the authorization itself.
- **Missing technical protection.** When branch protection, required-check enforcement, or an equivalent control is unavailable or unverified, treat the rule as procedural, escalate the gap to the Human, and never claim the control is enforced.
- **Repository-owned configuration.** Toolchain, CI, and security configuration belong to each repository and change only through that repository's own authorized change. Never auto-configure, bootstrap, or modify another project's settings, protection, or pipelines from outside it.

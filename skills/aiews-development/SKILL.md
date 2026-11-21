---
name: aiews-development
description: Implement, debug, review and test software changes while preserving behavior, compatibility and maintainability. Use for application and library engineering; route service operations to infrastructure, dedicated security assessment to cybersecurity, and data or predictive methodology to the relevant specialist.
---

# Development

Deliver the smallest understandable software change that satisfies a verified need. Inherit the mission, Worker authority, repository rules and Human gates; this Skill grants no permission to commit, deploy, access systems, install dependencies or change external state.

1. Establish the observable result, invariants, consumers and constraints. Inspect the actual affected code, interfaces, conventions and tests; investigate a reported failure before choosing a remedy. Treat unknown behavior as unknown.
2. Identify the narrow change and effects across boundaries: callers, versions, concurrency, storage, remote requests and failures. Preserve public contracts unless a change is authorized. Distinguish reversible repository edits from persistent and external effects.
3. Choose proportional evidence before changing code. For a reproducible defect, prefer a regression check that fails for the defect, then passes after the minimum fix. Cover meaningful boundaries and error paths; avoid tests that merely duplicate implementation. When tests are unavailable or disproportionate, use reproducible alternative evidence such as a command, assertion, small fixture, before-and-after comparison, structural inspection or another acceptance check, and report its limitations. Do not create a test framework solely to satisfy process.
4. Implement using the established toolchain and ownership. Prefer explicit code and existing facilities; do not add a dependency, configuration, abstraction or refactor without a demonstrated need and required authorization. Measure before optimizing. Technical configuration belongs to the repository or environment that owns it; propose rather than impose a new standard. Validate input at the relevant boundary and use established security controls; route material security questions to cybersecurity.
5. Verify the behavior and relevant compatibility, review the diff and side effects, and report commands, outcomes and untested risks. Do not weaken, disable or bypass a required check to obtain a pass; a failed, missing or unrun required check blocks integration unless the Human or designated risk authority explicitly accepts the risk through the applicable gate. Report failures rather than granting your own waiver; if a test is incorrect, demonstrate and report why instead of changing it merely for green. A green build alone does not establish correct behavior. Independent review and integration authorization follow the applicable project gate.

## Repository-owned executable tooling

Inspect and use the toolchain already adopted by the repository. Its CI, formatter, linter, type checker, test runner, language and tool versions, package workflow, and packaging configuration are authoritative; do not bypass known repository commands with ad-hoc replacements.

For a Python repository that already uses `uv`, use its declared `uv` workflow for environment, dependency, and Python command execution as appropriate—for example, `uv sync` and `uv run`. Do not fall back to bare `pip` or `python` merely for convenience. When AIEWS creates a new Python repository and no conflicting project convention exists, `uv` is the default environment, package, and runtime workflow. This default does not authorize changing tooling in an existing repository.

When Docker or container configuration is already owned by the repository, respect and use it where applicable. Do not introduce Docker into every project: add containerization only when the project, runtime, deployment, or reproducibility requirement materially justifies it.

## Decisions that change outcomes

- A retry can repeat an external effect even if the caller timed out. Use a stable operation identity and receiver-side deduplication where supported; otherwise limit retries and disclose/reconcile the remaining ambiguity. A local lock or successful HTTP response alone does not establish exactly-once execution.
- For concurrency, specify the invariant and the conflicting interleaving before choosing a lock, transaction or optimistic check. Test the failure and recovery paths when material.
- For a change to an interface or persisted format, identify existing readers/writers and migration and rollback compatibility. A source-code revert cannot undo already-written data.
- In review, prioritize correctness, security, compatibility, maintainability and missing evidence. Cite the affected location and a concrete consequence; distinguish a demonstrated defect from a hypothesis. Do not invent failures.
- Coordinate deployment readiness and recovery with infrastructure; cybersecurity owns threat assessment, not a replacement for ordinary secure implementation.

A simple local edit needs only proportionate checks; a high-impact or externally visible change needs corresponding evidence and gates.

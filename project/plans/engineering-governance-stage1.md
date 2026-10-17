---
artifact_id: plan_engineering_governance_stage1
artifact_version: 4
artifact_type: plan
owner: orchestrator
status: completed
---

# Engineering governance — stage 1

## Objective and authority

Implement minimal portable engineering governance across AIWS-managed repositories and CI specific to this repository. The Human authorized implementation and publication, then authorized and performed the merge of PR #2. Following the Planner's post-merge verification, the Human explicitly authorized formal mission closure in these two project-control files. The integrated result and applicable DONE evidence are verified below. The Human subsequently authorized recording and publishing the closure, which was prepared on an isolated branch and presented through [PR #3](https://github.com/icaceresc/ai-work-system/pull/3), separately from implementation PR #2. That publication authorization did not authorize merge of PR #3, deployment, tags, protection/settings changes, or changes to another repository.

## Baseline and owners

- Implementation baseline: local and remote `main` at `a0bf644d96512a0af6ecc17b84f5fdd1a1a5ad7d`, initially clean; candidate branch `feature/engineering-governance-stage1`.
- Integrated baseline: `main` at `0813aaf1dd07cd5ac9c1a096ff8c1ab9a99d0dd4`, synchronized and clean before creating `chore/engineering-governance-stage1-closure`. The isolated branch was used for the formal closure record presented through PR #3, separately from implementation PR #2.
- Portable policy: existing `skills/ai-work-system-orchestrator/references/development-and-model-work.md` and `planning-and-continuity.md`.
- Evaluation: existing `evals/ai-work-system-orchestrator/` fixtures, traceability, and validator.
- Local binding: new `.github/workflows/aiws-checks.yml`; one stable `aiws-checks` job for PRs targeting `main` and pushes to `main`.
- Project state: this plan and `project/context.md`, written by Codex as Technical Orchestrator. Worker Core, other Skills, Orca deployment, builders, and package manifest remain unchanged.
- Native model/permission defaults are inherited by Orca workers; Job Packets bound their authority and file ownership. These instructions do not establish a sandbox.

## Phases

1. **Baseline and bounded design — complete.** Verified canonical owners, clean baseline, and Python 3.13.11; all four existing validators pass. No remote protection or CI execution is claimed.
2. **Candidate implementation — complete.** Claude implemented the two portable references and three existing Orchestrator eval files. Codex implemented the workflow and project state, then refined the executing Worker's waiver restriction and its matching fixture/validator guard. File ownership was disjoint during execution.
3. **Local verification and independent review — complete with resource exception below.** Codex reran the four validators and both builders, checked six controlled negative mutations, packages/manifests/sources, workflow security, and the full diff/scope. Antigravity independently reviewed CI and the portable policy/evals: PASS, no material findings. Both PR and post-merge CI subsequently passed.
4. **Publication and final acceptance — complete.** The eight-file implementation was committed as `41f81fd5a3e91e497c1e3c960ee8705a75b6dcdb`, published, and integrated through Human-authorized PR #2. Codex independently confirmed the merge and successful PR/push CI. The Human authorized formal closure; the Orchestrator verified DONE and marked this plan completed with `active_plan: none`. The two-file closure record was prepared on an isolated branch and presented through PR #3 under Human publication authorization; this did not reopen the completed mission or create another phase.

## Acceptance evidence

- Portable guidance covers stable branches, isolated changes, reviewable PR/MR or equivalent, proportional independent review, required checks, explicit integration authority, and missing technical-control escalation without imposing a provider or shared infrastructure.
- Continuity distinguishes branch-local and integrated state, serializes project-control writes, reconciles divergent evidence, and permits closure only after applicable verification and acceptance; integration is required for closure only when part of the mission's DONE.
- Proportional fixtures and a controlled negative case fail for the intended reason; deterministic checks are not proof of real model behavior.
- Four validators and two builders pass on the candidate; generated packages have exactly their allowlisted contents, byte-identical source references, valid manifests, and no project, eval, workflow, Worker, or deployment files. Repeated local builds reproduce ZIP hashes in the same environment.
- Workflow pins verified full action SHAs, uses Python 3.13, `contents: read`, no secrets or persisted checkout credentials, no write permissions or privileged PR execution, and an explicit timeout. Actual GitHub Actions execution passed for both the PR and the push to `main`.
- Independent review findings are addressed or explicitly unresolved; coordinator-owned Orca resources were released or a runtime ownership exception was recorded. Worker Core and Orca deployment were preserved. The implementation is integrated; the closure branch changes only the two authorized project-control files and leaves `main` at the integrated baseline.

## Integrated completion evidence — 2026-10-17

- [PR #2](https://github.com/icaceresc/ai-work-system/pull/2): MERGED at 12:00:45 UTC; merge commit `0813aaf1dd07cd5ac9c1a096ff8c1ab9a99d0dd4`. Codex verified the API result and synchronized local `main`, `origin/main`, and HEAD to this commit before isolating closure.
- [PR run 39028889478](https://github.com/icaceresc/ai-work-system/actions/runs/39028889478): `pull_request`, candidate head `41f81fd5a3e91e497c1e3c960ee8705a75b6dcdb`, `aiws-checks` SUCCESS.
- [Post-merge run 39030859852](https://github.com/icaceresc/ai-work-system/actions/runs/39030859852): `push` to `main`, head `0813aaf1dd07cd5ac9c1a096ff8c1ab9a99d0dd4`, completed SUCCESS. Its single `aiws-checks` job passed Python setup/baseline, all four validators, both builders, package/source verification, clean-checkout guard, and cleanup (12:00:50–12:01:11 UTC).
- All scoped DONE evidence is satisfied: portable rules and proportional fixtures are integrated, repository CI passed on PR and stable-branch push, independent review is recorded, and the Human authorized integration and formal closure. No live-agent compliance or technical branch protection is claimed. The pre-publication UNKNOWN statements below are historical and superseded for runner/action execution by these real runs.

## Verified pre-publication candidate evidence — 2026-10-17

- Local Python 3.13.11: all four `evals/*/validate.py` commands PASS. Six in-memory mutations are rejected with exit 1 for the intended missing policy/waiver concept or missing fixture behavior; maintained-source hashes are unchanged. These are structural checks, not live-agent compliance tests.
- Both existing builders PASS; repeated builds in this environment produce identical ZIP SHA-256 values: portable `ba6f6e6ea122cdac11dad9f4a6e4eef22db19b363db342f73282b294820ce9fa`, OpenAI `f796df8af70b8b7c606c47f9249c5d48fd0b9e924dea9a8d79cd2fb8d1696446`.
- The workflow's exact package-verification script passes locally: portable 18 files, OpenAI 19, exact allowlists, no duplicates, valid ZIP integrity, byte-identical planned sources and valid OpenAI manifest. Only the two portable references change among packaged inputs; metadata, builders, Worker Core, deployments and other Skills match `main`. Workflow, project, eval and deployment files remain excluded.
- Official GitHub release/tag/commit and action-manifest inspection verified `actions/checkout` v7.0.1 at `3d3c42e5aac5ba805825da76410c181273ba90b1` and `actions/setup-python` v7.0.0 at `5fda3b95a4ea91299a34e894583c3862153e4b97` before pinning. Both use Node 24. YAML unique-key/trigger/permission checks, Bash syntax for every run block, and inline Python syntax PASS. No new dependency is installed. Hosted-runner/action execution and remote check status are UNKNOWN without push; the clean-checkout guard cannot pass against this intentionally uncommitted candidate.
- Orca 1.4.229 run `run_d01260dab05b`: Claude implementation `task_72b8071bec32` / `ctx_408dbce63459` succeeded; Antigravity CI review `task_039dca56e6d0` / `ctx_5ee892403aa7` and independent portable review `task_60de97158f79` / `ctx_1c680d25cdb2` succeeded. Review completion `msg_092cfb26b1a2` reports PASS with no material defects. Native model/effort defaults were inherited; Orca model metadata is null, so exact effective configuration and comparable consumption are not established. The Antigravity terminal displayed Gemini 4 Argon / medium; this is UI evidence, not complete runtime metadata.
- Antigravity's final dispatch is released with `closed_agent_terminal` and captured output. Claude release was retained with `user_takeover`, `processAction: none`; Orca reports user ownership and no coordinator cleanup action. Its closure is BLOCKED by that ownership boundary and was not forced. No reclaimable worker terminals remain; the previous Antigravity dispatch shares the terminal already closed by its final dispatch.
- During final wording review, the waiver guard initially retained its old literal and correctly failed; Codex aligned it with the new restriction and reran all validators, six negatives and both builders successfully. No guard was removed to obtain PASS. No material independent-review finding remains open.

## Gates, limits, and recovery

The Human owns adoption, changes to security configuration, risk acceptance, and integration authorization. Codex owns technical verification and this explicitly authorized formal closure. Neither a green check nor a review grants permission to integrate. The GitHub branch API still reports `main` as `protected: false`; enforcement remains procedural. Protection was outside this stage and is not a new mission or deferred phase of this plan.

Manifest version 0.6.0 is unchanged. This mission did not publish or deploy a new Plugin. Structural checks do not prove real agent behavior; exact model metadata and comparable consumption were not established. Managed-runner/action execution is now verified by real CI, but required-check enforcement is not active. ZIP reproducibility was checked within the same local environment, not as equal Windows/Linux checkout hashes.

This closure reconciled the integrated branch-local publication state with the verified merge and post-merge CI, following the Human's explicit finalization instruction. The mission is completed; its closure record was prepared on an isolated branch and presented through PR #3 under the Human's publication authorization and the adopted change path. No closure write was made directly to `main`.

Historical negative checks used in-memory substitutions without changing maintained sources. No material verification failure remains open. This closure preserves the recorded Orca ownership exception and known limits; it adds no protection work, infrastructure decision, or backlog.

## Next task

None — mission completed. The two-file closure record was presented through PR #3; review and authorization to integrate that PR belong to the Human and ChatGPT Planner.

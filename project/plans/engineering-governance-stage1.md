---
artifact_id: plan_engineering_governance_stage1
artifact_version: 2
artifact_type: plan
owner: orchestrator
status: active
---

# Engineering governance — stage 1 candidate

## Objective and authority

Prepare a minimal, verified candidate for portable engineering governance across AIWS-managed repositories and CI specific to this repository. The Human authorized implementation on an isolated branch, proportional fixtures, existing validator/build execution, and independent review, then explicitly authorized recording exactly these eight files, publishing the candidate branch, opening a PR to `main`, and checking real GitHub Actions results. Final acceptance belongs to the Human and ChatGPT Planner. Merge, deployment, tags, protection/settings changes, and changes to another repository remain unauthorized.

## Baseline and owners

- Baseline: local and remote `main` at `a0bf644d96512a0af6ecc17b84f5fdd1a1a5ad7d`, initially clean; candidate branch `feature/engineering-governance-stage1`.
- Portable policy: existing `skills/ai-work-system-orchestrator/references/development-and-model-work.md` and `planning-and-continuity.md`.
- Evaluation: existing `evals/ai-work-system-orchestrator/` fixtures, traceability, and validator.
- Local binding: new `.github/workflows/aiws-checks.yml`; one stable `aiws-checks` job for PRs targeting `main` and pushes to `main`.
- Project state: this plan and `project/context.md`, written by Codex as Technical Orchestrator. Worker Core, other Skills, Orca deployment, builders, and package manifest remain unchanged.
- Native model/permission defaults are inherited by Orca workers; Job Packets bound their authority and file ownership. These instructions do not establish a sandbox.

## Phases

1. **Baseline and bounded design — complete.** Verified canonical owners, clean baseline, and Python 3.13.11; all four existing validators pass. No remote protection or CI execution is claimed.
2. **Candidate implementation — complete.** Claude implemented the two portable references and three existing Orchestrator eval files. Codex implemented the workflow and project state, then refined the executing Worker's waiver restriction and its matching fixture/validator guard. File ownership was disjoint during execution.
3. **Local verification and independent review — complete with resource exception below.** Codex reran the four validators and both builders, checked six controlled negative mutations, packages/manifests/sources, workflow security, and the full diff/scope. Antigravity independently reviewed CI and the portable policy/evals: PASS, no material findings. Remote CI remains UNKNOWN.
4. **Publication and final acceptance — active, Human gate approved for publication only.** Record the eight-file candidate, publish `feature/engineering-governance-stage1`, open its PR to `main`, and inspect actual Actions results on the published revision. The PR owns publication identifiers and remote-run evidence, distinguished from the pre-publication evidence below. Keep this plan active and `active_plan` set until applicable final acceptance and DONE are verified; green CI or publication does not authorize merge or closure.

## Acceptance evidence

- Portable guidance covers stable branches, isolated changes, reviewable PR/MR or equivalent, proportional independent review, required checks, explicit integration authority, and missing technical-control escalation without imposing a provider or shared infrastructure.
- Continuity distinguishes branch-local and integrated state, serializes project-control writes, reconciles divergent evidence, and permits closure only after applicable verification and acceptance; integration is required for closure only when part of the mission's DONE.
- Proportional fixtures and a controlled negative case fail for the intended reason; deterministic checks are not proof of real model behavior.
- Four validators and two builders pass on the candidate; generated packages have exactly their allowlisted contents, byte-identical source references, valid manifests, and no project, eval, workflow, Worker, or deployment files. Repeated local builds reproduce ZIP hashes in the same environment.
- Workflow pins verified full action SHAs, uses Python 3.13, `contents: read`, no secrets or persisted checkout credentials, no write permissions or privileged PR execution, and an explicit timeout. Its commands run locally; actual GitHub Actions execution remains UNKNOWN without push.
- Independent review findings are addressed or explicitly unresolved; coordinator-owned Orca resources are released or a runtime ownership exception is recorded. Worker Core and Orca deployment match baseline. `main` is unchanged, index empty, and only authorized candidate files differ.

## Verified pre-publication candidate evidence — 2026-10-17

- Local Python 3.13.11: all four `evals/*/validate.py` commands PASS. Six in-memory mutations are rejected with exit 1 for the intended missing policy/waiver concept or missing fixture behavior; maintained-source hashes are unchanged. These are structural checks, not live-agent compliance tests.
- Both existing builders PASS; repeated builds in this environment produce identical ZIP SHA-256 values: portable `ba6f6e6ea122cdac11dad9f4a6e4eef22db19b363db342f73282b294820ce9fa`, OpenAI `f796df8af70b8b7c606c47f9249c5d48fd0b9e924dea9a8d79cd2fb8d1696446`.
- The workflow's exact package-verification script passes locally: portable 18 files, OpenAI 19, exact allowlists, no duplicates, valid ZIP integrity, byte-identical planned sources and valid OpenAI manifest. Only the two portable references change among packaged inputs; metadata, builders, Worker Core, deployments and other Skills match `main`. Workflow, project, eval and deployment files remain excluded.
- Official GitHub release/tag/commit and action-manifest inspection verified `actions/checkout` v7.0.1 at `3d3c42e5aac5ba805825da76410c181273ba90b1` and `actions/setup-python` v7.0.0 at `5fda3b95a4ea91299a34e894583c3862153e4b97` before pinning. Both use Node 24. YAML unique-key/trigger/permission checks, Bash syntax for every run block, and inline Python syntax PASS. No new dependency is installed. Hosted-runner/action execution and remote check status are UNKNOWN without push; the clean-checkout guard cannot pass against this intentionally uncommitted candidate.
- Orca 1.4.229 run `run_d01260dab05b`: Claude implementation `task_72b8071bec32` / `ctx_408dbce63459` succeeded; Antigravity CI review `task_039dca56e6d0` / `ctx_5ee892403aa7` and independent portable review `task_60de97158f79` / `ctx_1c680d25cdb2` succeeded. Review completion `msg_092cfb26b1a2` reports PASS with no material defects. Native model/effort defaults were inherited; Orca model metadata is null, so exact effective configuration and comparable consumption are not established. The Antigravity terminal displayed Gemini 4 Argon / medium; this is UI evidence, not complete runtime metadata.
- Antigravity's final dispatch is released with `closed_agent_terminal` and captured output. Claude release was retained with `user_takeover`, `processAction: none`; Orca reports user ownership and no coordinator cleanup action. Its closure is BLOCKED by that ownership boundary and was not forced. No reclaimable worker terminals remain; the previous Antigravity dispatch shares the terminal already closed by its final dispatch.
- During final wording review, the waiver guard initially retained its old literal and correctly failed; Codex aligned it with the new restriction and reran all validators, six negatives and both builders successfully. No guard was removed to obtain PASS. No material independent-review finding remains open.

## Gates, limits, and recovery

The Human owns adoption, changes to security configuration, risk acceptance, and any integration authorization. Codex owns technical verification and bounded implementation decisions within this approved stage. Neither a green check nor a review grants permission to integrate. Remote branch protection remains outside this stage; the preceding A0 inspection found plan-restricted protection endpoints, so this candidate must not claim protection is active.

Package source content changes, but manifest version 0.6.0 is retained for this unpublished candidate. No Plugin publication or behavioral/model evaluation is performed. Action provenance is verified against the official repositories; managed-runner compatibility and remote enforcement remain subject to real CI execution in a separately authorized shipping step.

The publication gate does not resolve final adoption or integration. At final review, reconcile this branch's project control with the then-current stable baseline and inspect the PR's latest head and check results. Only after explicit acceptance and any separately authorized integration required by DONE may the Orchestrator record completion and set `active_plan: none`, through the adopted change path. Do not pre-record completion, write closure directly to `main`, or add a post-DONE phase. If remote CI fails, report the failed step and required correction; never present local PASS as remote PASS or bypass the check.

On an unexpected dirty tree, authority conflict, out-of-scope change, unverified action SHA, or critical failed verification, stop the affected action and report evidence. Controlled negative tests use in-memory substitutions and do not mutate maintained sources. Recovery before acceptance consists of scoped local corrections or reverting only this candidate after authorization; do not weaken controls to obtain a passing result. Do not turn later deployment or infrastructure decisions into a backlog under this plan.

## Next task

Complete the authorized publication and remote-check verification, then present the PR and evidence to the Human and ChatGPT Planner for final acceptance. No merge or closure is authorized by this publication gate.

---
artifact_id: plan_windows_workstation_bootstrap
artifact_version: 3
artifact_type: plan
owner: technical_orchestrator
status: completed
---

# Workstation Bootstrap v1

## Contract and baseline

Human-authorized evaluation, minimal design and candidate implementation for Windows
onboarding of an AIE teammate. Deliver a single documented, idempotent entry point
under `deployment/windows/`, supported installation mechanisms, safe Worker Core and
optional Codex plugin integration, and a reviewable PR with evidence and limitations.

Baseline revalidated clean on `main` at
`9ac2c8507a9387b98bd100043ac7e4a4e23e43d6`; candidate isolated on
`feature/windows-bootstrap-v1`. The request to prepare the PR authorizes its necessary
candidate commit and branch publication; it does not authorize merge, software rollout,
distribution publication, or changes to the Human's installed environment.

Stable Skills, Worker Core, package manifests and builders remain unchanged.
No new package manager/framework, orchestration layer, optional-provider mandate,
credentials, permissions changes, Claude-as-Orchestrator work or token optimization.

## Minimal design and ownership

- `deployment/windows/bootstrap.ps1` owns Windows checks, explicit selected-agent
  installation, conservative file creation and verification. Default is diagnosis;
  installation requires an explicit mode and agent list, and supports `WhatIf`.
- Vendor native installers own external software installation. Git and Orca initial
  graphical installation, authentication, effective loading and actual inference
  remain explicit manual steps. No silent flags or dependency commands are guessed.
- `worker/worker_core.md` stays the sole canonical Worker owner. Existing incompatible
  instructions are preserved; differences are identified by hashes without disclosure.
- The existing OpenAI builder owns optional local plugin packaging. Standard Codex
  marketplace/installation commands own registration and enabled-state changes.
  Existing disabled/stale/other-channel installations and marketplace ownership
  conflicts stop automation rather than overwriting or duplicating personal setup.
- `deployment/windows/README.md` owns operation, sources, unavoidable manual steps
  and evidence boundaries. Tests run without new test dependencies.

## Evidence and phases

1. Inspection/design: complete. Official primary sources and installed help confirmed
   native Windows installers for Codex, Claude and Antigravity, preservation flags for
   Antigravity, native instruction paths, Codex marketplace/plugin CLI JSON commands,
   Orca's graphical installer and version-matched guides. Sources are linked in the
   deployment README; no installers were executed during inspection.
2. Candidate implementation: present. Script, isolated scenarios, documentation, root
   discovery link and a Windows CI job are scoped to this deployment.
3. Local verification: passed. Fifty isolated assertions cover all required scenarios
   plus manifest/membership drift, disabled plugins, unsupported CLI JSON, marketplace
   ownership, preservation flags and installer failure cleanup. Real Check and Verify
   passed for all three existing providers, their Worker Core files, Orca guides/runtime
   and the local plugin, without installation. All four canonical Skill validators pass.
   Both existing builders passed in an isolated temporary copy (18 portable / 19 OpenAI
   files), with ZIP membership, integrity and source-byte checks; deployment files stay
   excluded. The live `dist/openai` marketplace was not rebuilt. `git diff --check` passes.
   A first sandbox test launch was blocked by its execution-policy view; the identical
   command passed outside it under existing CurrentUser RemoteSigned, without a policy
   change. Native Windows PowerShell 5.1 is tested; PowerShell 7 is not locally installed.
4. Integration and delivery closure: the Human merged [PR #8](https://github.com/icaceresc/ai-work-system/pull/8)
   at `1ec9ac8b69819611697573840bbca865b1b684ff` on 2026-10-20 UTC.
   [Post-merge CI 39345301837](https://github.com/icaceresc/ai-work-system/actions/runs/39345301837)
   succeeded on that exact SHA. Both canonical checks and Windows tests passed;
   the Windows job exercised Windows PowerShell 5.1 and PowerShell 7.
   GitHub records no separate submitted review; do not invent independent-review
   evidence. Human integration and the current explicit closure instruction are
   distinct from those technical checks. The requested installer-delivery result
   is present, integrated and bounded DONE is satisfied.
5. Real installations: the Human reports that User A and User B are operating well
   and use a Codex Worker on their own machines to install anything still missing.
   This is Human-attested real-use success. This executor has not independently
   verified their software versions, effective instruction loading, permissions,
   installation logs or completion of all additional installations. No new test
   sessions, third-party installs or access to their credentials were performed.
   No pending hotfix was found among open PRs/issues or local divergent commits.

Tests must cover empty, partial and configured workstations, instruction conflict,
manual dependency, repeated execution, selected user paths, configuration preservation,
dry run, unsupported inventory, and plugin/marketplace safety. New-machine vendor
installation and authentication are not established by simulation.

## Closure boundary

The original DONE covers delivery of a single documented, verified installer and
its reviewable PR. That delivery is integrated and is now formally closed under
the Human's explicit closure instruction. It does not require completing every
optional installation on every teammate's workstation, nor does it certify an
independent audit of those machines. Their current operational feedback is retained
above with its provenance and limits; no new development mission or backlog is opened.

This closure record was prepared and submitted through
[PR #9](https://github.com/icaceresc/ai-work-system/pull/9) to the Planner/Human
review gate. During preparation, authorization permitted a documentary branch and
PR publication, without automatic merge. Branch/resource deletion, software
installation and distribution publication were outside that preparation scope.

The reconciliation audit found both candidate commits already included in
`origin/main`, a clean tracked/untracked Git tree, one worktree and no stashes.
Installed/local-generated AIWS 0.6.1 and normalized native Worker Core copies match
the unchanged canonical sources, so no reinstall is needed. Ignored scratch work
and historical retained Orca resources are preserved; unknown liveness is not exit.

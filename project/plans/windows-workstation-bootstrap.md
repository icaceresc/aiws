---
artifact_id: plan_windows_workstation_bootstrap
artifact_version: 2
artifact_type: plan
owner: technical_orchestrator
status: awaiting_review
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
4. Review: [draft PR #8](https://github.com/icaceresc/ai-work-system/pull/8) is prepared
   against `main`. Its live checks own the CI verdict for the latest candidate commit.
   Human independent review is required for this material change;
   no independent reviewer or new Worker has been launched under this request.
   CI results are evidence, not Human acceptance or merge authorization.

Tests must cover empty, partial and configured workstations, instruction conflict,
manual dependency, repeated execution, selected user paths, configuration preservation,
dry run, unsupported inventory, and plugin/marketplace safety. New-machine vendor
installation and authentication are not established by simulation.

## Gates, DONE and next task

DONE for this candidate requires a single documented mechanism, passing proportional
checks, and a PR carrying evidence and known limits. Human review/acceptance remains
separate; merge and distribution rollout require their own authorization. A real
onboarding with User B may happen only after candidate approval and his consent.

Next gate: independent Human review of PR #8 and its current CI checks. The candidate
deliverable is prepared; no merge or software deployment is authorized.
Do not close this mission by self-acceptance.

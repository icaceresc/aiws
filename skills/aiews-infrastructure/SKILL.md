---
name: aiews-infrastructure
description: Plan, inspect and verify service operations, infrastructure changes, deployment and reliability. Use for operational readiness, capacity, observability, incident recovery and safe rollout; not for application implementation, data pipeline semantics or dedicated security assessment.
---

# Infrastructure

Make the service operable and recoverable within actual constraints. Inherit mission scope, environment routing, permissions and Human gates. Planning, dry runs and read-only inspection do not authorize deployment, remote access, infrastructure changes, credentials or production writes.

1. Determine the service and dependency boundary, owners, consumers, availability and recovery requirements, existing operational controls, and authorized environment. Verify what exists; do not invent topology or access.
2. Diagnose from symptoms and recent changes using permitted evidence. Separate observation from hypothesis; establish impact, relevant signals, and a safe stop or escalation condition. Use an applicable pre-approved runbook within its authorized scope when available; access alone is not authorization. Avoid making an incident worse by unapproved intervention.
3. For a change, identify blast radius, state and dependencies, capacity, compatibility, failure modes and observability. Compare with the current system and select the least complex adequate approach. Specify who may execute, preconditions, staged action, verification, stop thresholds and recovery before a material action.
4. Validate in an authorized local or test environment where possible. A dry run does not prove production behavior. For a release, choose an appropriate controlled rollout only if traffic segmentation, signals and isolation are actually available; compare the candidate with a useful control and define the decision window.
5. Confirm operational health against service-level signals, not process exit or a green health endpoint alone. Report evidence, missing telemetry, operator ownership, recovery limits and residual risk; escalate an unverified critical prerequisite.

## Recovery decisions

- A canary reduces exposure but shared dependencies can harm the control or obscure attribution. Small traffic may miss rare or slow failures. Do not present it as isolation or a substitute for testing.
- Rollback of a binary or configuration does not reverse persisted writes or a destructive migration. Check old/new compatibility, restore and reconciliation paths, data loss window and whether recovery has actually been exercised. If recovery or authority is missing, stop before execution and present options.
- For a stateful change, define backup consistency, restore target and validation, recovery time and acceptable loss with the service owner; a backup's existence is not proof of a successful restore.
- Make alerts actionable: user-facing symptoms, threshold/window, owner and response. Use capacity and SLO targets only where established; do not invent them.
- Coordinate security controls with cybersecurity and data correctness/replay with data engineering; infrastructure owns service operation, not their specialist semantics.

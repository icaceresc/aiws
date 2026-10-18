---
artifact_id: plan_selective_distribution_synchronization
artifact_version: 2
artifact_type: plan
owner: technical_orchestrator
status: active
---

# Selective distribution synchronization

## Objective and authority

Align the active AIWS distributions with one canonical accepted source, without
unnecessary reinstalls, architecture changes or interference with other projects.
The Human authorized preparation, an isolated branch, commits, branch publication
and a preparation PR. This stage does not authorize accepting the final version,
merging, updating/publishing distributions, or changing permanent configuration.
Codex owns this mission's project-control writes and local technical verification;
the Human retains the material gates and overall acceptance.

## Baseline and candidate

- Verified clean local `main`, HEAD and remote `main`:
  `72b4e5ce28709959118cbfe5e66fef6a82cc2d35`.
- Isolated candidate: `chore/selective-distribution-sync`.
- Stable owners remain `skills/`, `worker/worker_core.md`,
  `distribution/agent-plugin/plugin.json` and the two existing package builders.
- Candidate manifest: **0.6.1**, pending Human acceptance. A patch is sufficient:
  this releases previously adopted governance, continuity and visual changes;
  it introduces no new Skill, interface or breaking change. Reusing 0.6.0 would
  leave different content under an indistinguishable version. No minor/major
  capability increment is demonstrated.

## Verified targets and preservation boundaries

| Target | Observed owner/state | Minimum authorized preparation |
|---|---|---|
| ChatGPT | Private USER plugin `Plugin_570485c0828c8191b70f013acaed562a`, live 0.6.0, release `pluginrel_6ad0317295188191b029642e328b7ea8`; root and legacy overlay both have blue branding; governance/continuity references are old | Prepare canonical OpenAI package and a publication delta preserving existing identity, audience, capabilities, prompts and metadata; refresh release ID before any future guarded update |
| Codex local | `ai-work-system@aiws-local` enabled; marketplace source is `C:/Dev/ai-work-system/dist/openai`; marketplace entry points to `./ai-work-system` | Prepare outside the live source path; after authorization replace only the generated plugin/archive and use the supported refresh/install path, preserving marketplace registration and policy |
| Codex remote snapshot | `created-by-me-remote/ai-work-system/0.6.0` is exposed in the session; account-plugin linkage/refresh mechanism is not independently established | Record differences and verify the supported refresh route; never patch caches or infer that cached presence requires a separate reinstall |
| Worker Core | Codex `.codex/AGENTS.md` and Antigravity `.gemini/config/AGENTS.md` are byte-identical to canonical; Claude `.claude/CLAUDE.md` differs only by line endings | Preserve all three. Antigravity per-surface effective loading remains unverified; no speculative reinstall |

Both Codex snapshots lack the new sections in
`references/development-and-model-work.md` and `planning-and-continuity.md` and
retain blue branding/logo. Other packaged Skill Markdown matches canonical text.
The account source also contains `.codex-plugin/plugin.json`, a platform-side
overlay absent from the canonical builders' outputs. It is not a new repository
owner: any future account delta must synchronize its duplicated version/branding
while preserving its additional existing fields. Do not upload an unexamined full
replacement that loses this metadata.

## Phases and gates

1. **Inspection and bounded candidate — complete.** Verified owners and targets;
   set candidate version and reconstructive project state only. Allowed tracked
   changes: this plan, `project/context.md` and the existing portable manifest.
2. **Local verification and preparation PR — complete.** Ran all four existing
   validators, both existing builders with process-local output redirection into
   `scratch/selective-distribution-sync/candidate/`, exact package/source checks,
   manifest/branding/logo checks, repeat-build hashes and semantic scope review.
   Publish the isolated branch and PR without integrating. Preserve concrete
   evidence and report hosted CI status rather than assuming it from local PASS.
3. **Version and integration gate — Human, pending.** Accept or revise 0.6.1 and
   authorize integration of the reviewed candidate. Green checks do not authorize
   integration. A version revision requires regeneration/reverification.
4. **Selective distribution updates — Human authorization required.** After
   accepted integration, reverify exact source/inputs and current target releases;
   publish/update only the named distributions. Preserve account identity/audience
   and local marketplace registration. Reconcile remote cache by its supported
   channel; do not assume direct cache edits or a third distribution. No provider
   executable, permissions or configuration change is implicitly authorized.
5. **Validation and closure — gated by actual results.** Compare published/loaded
   manifests, source bytes and branding against the same integrated baseline;
   distinguish uploaded release from effective installation/session load. Verify
   preserved Worker Core and record limits. Close only after applicable acceptance
   and verified publication outcomes, using the adopted isolated PR path for
   tracked closure records; then return context to `active_plan: none`.

## Evidence and limits

Preparation verification on Python 3.13.11 passed:

- All four existing `python -B evals/<skill>/validate.py` commands PASS.
- Both unmodified builders ran twice with only their output globals redirected
  in memory into the isolated candidate directory. Exact ZIP allowlists, duplicate
  and CRC checks, all member/source bytes, version 0.6.1, OpenAI extension and
  canonical logo checks PASS. Repeated hashes match within this environment.
- Portable: 18 members, SHA-256
  `7f52c205f19c91fa8e6e30c6d8ac65165d46d120340e14fe8b0f53f99daf33d2`.
- OpenAI: 19 members, SHA-256
  `435c7988e2f4a45c29cfc3d3fce3a29499a7de32b63b0226a3a72cc0ee0fd1e3`.
- Sorted source-input hash-map fingerprint (both builders, manifest, Skills and
  logo): `ac1a48d79dbb93da6af63589af09982c0249988eec4f49c02f94c6b5ccef2a32`.
  These packaged inputs differ from the verified baseline only in the manifest
  version; governance, continuity and fuchsia assets were already adopted there.
- All 17 account Skill Markdown files were read from the same live release and
  compared with canonical text. Exactly the two identified references differ.
  The partial account-update ZIP contains those two references, the canonical logo,
  root manifest and existing legacy overlay (five members), with version and
  branding synchronized. Extra overlay fields, including defaultPrompt, remain
  unchanged. Its SHA-256 is
  `f491b041bfd5a161cdc36d469d4651d5e25337e4efee02715591c0e669a17f21`.
- Hash snapshots confirm 63 files in the live local distribution, both existing
  Codex caches and three Worker instruction installations remained unchanged.
- Semantic review limits tracked changes to this plan, reconstructive context
  and the existing manifest; no policy, builder, Skill or Worker source changed.

Candidate ZIPs are under
`scratch/selective-distribution-sync/candidate/{portable,openai,account-update}/`.
They and the diagnostic verification script/input hash-map are disposable evidence,
not new sources of truth or a release archive. Durable reproduction uses the
existing builders from the reviewed source; recreate the account delta from a
fresh account snapshot before any guarded publication if the release changes.
Do not run builders against the live local marketplace during preparation.

The authorized candidate branch was published and presented as draft
[PR #6](https://github.com/icaceresc/ai-work-system/pull/6), without integration.
Commit `88a1b29` contains the verified packaged-input candidate; the subsequent
project-control update does not change any packaged input. Hosted CI on the final
PR head must be checked before integration; local PASS is not its substitute.
Existing validators prove
structural/fixture properties, not live agent behavior. Reproducibility is verified
only within this local environment, not as equal Windows/Linux checkout hashes.
No deployment or runtime/session reload is claimed during preparation.

## Stop conditions and scope

Stop on unexpected repository dirt, contradictory owners, changed target release,
unexplained metadata loss, required-check failure or a need to broaden scope.
Keep changes away from live `dist/openai` and installed caches until publication
authorization. No Worker Core, Skills, routing/autonomy policy, branch protection,
provider executable, Orca, dependency or efficiency-lab changes. No functional
multiagent test is included in this bounded synchronization mission.

## DONE

The selected active distributions are verified against one accepted integrated
canonical source; authorized publication/install outcomes and effective loading
are validated or material exceptions explicitly accepted; preserved components
remain intact; the Orchestrator verifies overall completion and applicable Human
acceptance; tracked closure follows the repository's change path and
`project/context.md` returns to `active_plan: none`.

The current preparation stage ends at the candidate PR and Human gate, not DONE.

## Next task

Human review of PR #6: accept or revise the proposed version, authorize integration
when the final candidate checks pass, and separately authorize distribution updates.
The preparation stage is complete. The mission remains active; no distribution
update is authorized by this preparation stage.

---
artifact_id: plan_selective_distribution_synchronization
artifact_version: 5
artifact_type: plan
owner: technical_orchestrator
status: completed
---

# Selective distribution synchronization

## Objective and authority

Align the active AIWS distributions with one canonical accepted source, without
unnecessary reinstalls, architecture changes or interference with other projects.
The Human authorized preparation, an isolated branch, commits, branch publication
and a preparation PR. The Human subsequently accepted 0.6.1, integrated PR #6 and
expressly authorized publication/update of the ChatGPT and Codex distributions.
The current continuation assigns the local Codex update to Codex and reserves
the private ChatGPT update to ChatGPT's own mechanism after the Human attaches
the validated ZIP. Do not duplicate that account publication from this executor.
Unrelated permanent configuration and permission changes remain outside scope.
Codex owns this mission's project-control writes and local technical verification;
the Human retains the material gates and overall acceptance.

## Baseline and candidate

- Verified clean local `main`, HEAD and remote `main`:
  `72b4e5ce28709959118cbfe5e66fef6a82cc2d35`.
- Isolated candidate: `chore/selective-distribution-sync`.
- Stable owners remain `skills/`, `worker/worker_core.md`,
  `distribution/agent-plugin/plugin.json` and the two existing package builders.
- Accepted version: **0.6.1**. A patch is sufficient:
  this releases previously adopted governance, continuity and visual changes;
  it introduces no new Skill, interface or breaking change. Reusing 0.6.0 would
  leave different content under an indistinguishable version. No minor/major
  capability increment is demonstrated.

## Verified targets and preservation boundaries

The table records preparation-time observations; current publication results are
recorded under Authorized local publication evidence below.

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
3. **Version and integration gate — complete.** The Human accepted 0.6.1 and
   integrated PR #6 at `a76b40c0bfa5c3618c8fd78ae64d5e8b27349680`.
   GitHub API, remote `main`, synchronized local `main` and successful
   [post-merge CI](https://github.com/icaceresc/ai-work-system/actions/runs/39122710988)
   confirm that exact source. Green checks were evidence, not authorization.
4. **Selective distribution updates — complete.** The local `aiws-local` channel
   is updated and verified as described below. ChatGPT published 0.6.1 via its own
   mechanism; direct account source/archive inspection confirms the exact new
   private release and contents. No publication or installation was repeated in
   final verification. Account identity/audience and marketplace registration are
   preserved. No manual cache edits or unrelated configuration changes are authorized.
5. **Validation and closure — complete.** Independent distribution/source checks,
   the recorded Codex fresh-session load and the Human-provided ChatGPT
   fresh-conversation `skills__read` evidence satisfy bounded DONE. Preserved
   component checks and known limits remain explicit. The Technical Orchestrator
   records completed status and `active_plan: none` in the existing PR #7;
   integration of the closure documentation remains reserved to the Human.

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
No deployment or runtime/session reload was performed during preparation.

## Authorized local publication evidence

- Revalidated the integrated source's full package-input hash map against the
  prepared candidate: identical. Both existing builders regenerated the standard
  `dist/` outputs; portable/OpenAI hashes remain the values recorded above.
- `codex plugin add ai-work-system@aiws-local --json` installed **0.6.1** through
  the supported client mechanism, returning
  `C:/Users/<user>/.codex/plugins/cache/aiws-local/ai-work-system/0.6.1`.
  The subsequent scoped plugin list reports installed and enabled. No manual
  cache writes or marketplace edits were performed.
- All 19 installed files match the canonical/generated OpenAI package byte for
  byte, including manifest version, both updated references, fuchsia logo and
  colors. Marketplace registration and the three Worker Core files retain their
  pre-publication hashes. Existing executables were not updated.
- Fresh Codex verification (runtime-issued session ID recorded in diagnostic
  evidence) used the
  installed plugin as its working root with sandbox `read-only`. Successful
  tool outputs loaded `plugin.json`, the exposed installed Orchestrator Skill,
  and both canonical references, confirming governance, waiver and closure rules.
  Only the local 0.6.1 AIWS source was exposed in that fresh catalog. This is a
  bounded load check, not a general behavioral eval or multiagent experiment.
- The first probe, rooted at the repository with sandbox `read-only`, exposed
  0.6.1 but could not read the external installed cache (Access is denied). The
  second probe succeeded with its working root inside the plugin, retaining
  read-only permissions. No bypass, ACL or permanent permission change was used.
  Repository-root read-only access to that external cache is not proven.
- A preservation assertion detected a changed fingerprint of global Codex
  configuration excluding the target plugin entry during the installation window.
  The cause is not established; no direct configuration edit or restoration was
  performed. The target enablement and marketplace registration remain correct.
  Both later probes recorded no changes to top-level configuration sections.
  Do not claim all unrelated global configuration was independently preserved.
- Before ChatGPT's publication, account metadata reported 0.6.0 and the old release ID.
  The five-file ZIP was revalidated against the integrated source, including
  manifest/legacy-overlay consistency and preservation of additional metadata:
  `C:/Dev/ai-work-system/scratch/selective-distribution-sync/candidate/account-update/ai-work-system-update.zip`.
  Its SHA-256 remains `f491b041bfd5a161cdc36d469d4651d5e25337e4efee02715591c0e669a17f21`.
  Recheck the current release immediately before ChatGPT's guarded update.

## Final publication verification and closure

- The Human reported successful publication of 0.6.1. Independent account reads
  confirm ID `Plugin_570485c0828c8191b70f013acaed562a`, current release
  `pluginrel_6ad4b8f33b788191b6ee9727350766c1`, USER scope and PRIVATE audience.
- The source inventory has exactly 20 files. All 19 textual files were read from
  that same current release without missing or size-limited contents. The complete
  published archive was downloaded for binary verification and inspected without
  extracting or executing its contents.
- All 17 published Skill Markdown files and `assets/logo.png` match canonical
  sources byte for byte; no line-ending normalization was needed. Logo SHA-256:
  `7714bb39373cd3aec4a3b695ce0b1f17b7d47eca09dc713491d218ec28df451a`.
- Root `plugin.json` passes the existing OpenAI manifest validator against the
  integrated portable manifest. `.codex-plugin/plugin.json` is semantically
  identical to the validated account-update overlay, preserving additional
  metadata while synchronizing 0.6.1 and fuchsia colors `#CF02C0` / `#F500FB`.
- The published inventory is exactly the canonical 19-file OpenAI distribution
  plus the preserved platform overlay. Its archive SHA-256 is
  `694e4a99cc84749645dfbb2330a754ddcd5a746691b093fbbbfdfb2d38d0b53c`;
  this is the platform archive, not the original partial update ZIP.
- Reinspection confirms the 19 installed local Codex files still match the
  canonical/generated package; Worker Core and marketplace registration retain
  their preservation hashes. No already-synchronized component was reinstalled.
- Canonical implementation `main` remains `a76b40c0`; PR #7 is still open and
  its closure documentation remains branch-local. Only the
  existing plan and context are changed. No merge is authorized or performed.
- **ChatGPT fresh-conversation load: PASS on Human-provided evidence.** The Human
  reports that a new ChatGPT conversation loaded the principal Skill and
  `development-and-model-work.md` and `planning-and-continuity.md` through
  `skills__read`. The response specifically confirmed `Repository governance and
  integration` and `Branch-local state and closure`, including integration
  authorization, independent verification and finite mission closure. The Human
  also reports a favorable preliminary Strategic Planner assessment. This is
  evidence supplied by the Human about functional tool reads, not a Codex claim
  to have directly observed the conversation or a Worker approving its own work.
  No raw conversation transcript, resource URI or conversation ID was supplied;
  none is invented. Combined with independent release and source-byte checks,
  this satisfies the bounded effective-load criterion without a new experiment.
- Known limits remain explicit: the global configuration fingerprint changed
  during the earlier installation window without established cause, and Codex's
  successful read-only load probe used the plugin as cwd. No restoration, bypass,
  unsupported causal attribution or broad preservation claim is introduced here.

On 2026-10-19, the Technical Orchestrator reconstructed the clean existing PR #7
branch at `b01e439` after the interrupted session, evaluated the supplied load
evidence against the preceding independent checks, and determined DONE satisfied.
The Human explicitly instructed documentary closure if the evidence was sufficient.
The existing plan is therefore marked completed and context returns to
`active_plan: none`. No additional publication, installation, experiment or scope
is needed. The known limits constrain the claims of this synchronization; closure
does not resolve the unexplained configuration fingerprint or claim unrestricted
sandbox access or general agent compliance. This closure record remains subject
to Human review and explicit authorization to integrate PR #7; no merge is done.

Structured final-verification evidence is in
`scratch/selective-distribution-sync/final-publication-verification.json`;
the account source snapshot and downloaded archive are temporary diagnostics.
No signed download URL is persisted in project control.

Diagnostic logs and a structured result are under
`scratch/selective-distribution-sync/` (`local-publication-result.json`, install
listing, preservation fingerprints and both fresh-session logs). They are
disposable evidence; this plan owns the durable outcome and limits. This progress
record is on an isolated continuation branch; it does not assert integration of
its own documentation update into the stable branch.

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

The Technical Orchestrator verified the scoped completion criteria:

| Criterion | Evidence and result |
|---|---|
| One accepted canonical source | Human-accepted 0.6.1 integrated at `a76b40c0`; post-merge CI PASS |
| Selected distributions aligned | Codex's 19 installed files and ChatGPT's 20 published files verified as documented above |
| Effective loading | Codex fresh-session tool-output verification; Human-provided ChatGPT fresh-conversation `skills__read` PASS |
| Preservation and honest limits | Worker Core/marketplace hashes preserved; global configuration uncertainty and sandbox limitation retained |
| Finite closure and adopted change path | Existing plan completed, context `active_plan: none`, documentation-only update in the same PR #7; Human merge authorization pending |

## Next task

None — synchronization mission completed. PR #7 presents its documentary closure
for Human review and integration authorization; that authorization is separate
from mission execution and is not a new phase. No merge without the Human.

---
artifact_id: plan_claude_distribution_and_branding
artifact_version: 1
artifact_type: plan
owner: technical_orchestrator
status: awaiting_review
---

# Native Claude distribution and A.I.W.S. display branding

## Authorized contract

The Human authorized retiring the generic distribution locally and in the remote
source, maintaining the universal Worker Core unchanged, creating/installing a native
Claude Code distribution and displaying A.I.W.S. across distributions, especially the
ChatGPT mention picker. No general methodology rewrite or Worker Core change is needed.
Baseline: clean `main` at `d0dab9114e5f0a33f291ef870bc03971a7e7cf24`;
candidate branch: `feat/claude-plugin-aiws-branding`.

Source changes use a reviewable PR; no automatic merge or public distribution release.
Personal Claude installation and the supported local Codex refresh are within the
requested scope. ChatGPT archive delivery is separate from account installation.

## Decisions and bounded implementation

- Release candidate 0.6.2 changes packaging/presentation, not canonical Skill behavior.
- `distribution/plugin.json` owns shared identity/version metadata without being a
  generic distribution. OpenAI and Claude Code are the only supported build targets.
- Claude uses `.claude-plugin/plugin.json`, a README, the canonical logo and the same
  four Skills/references. Its marketplace is generated outside the one-plugin ZIP.
- The display name is A.I.W.S.; the technical ID stays `ai-work-system` to preserve
  installation identity and supported command namespacing. Claude documentation
  explicitly distinguishes these. ChatGPT's exact rendered `@` mention is a host UI
  observation, not a result established by editing JSON or package validation.
- Retire the old generic builder/source folder and its active generated directory/ZIP.
  Do not erase Git history, unrelated scratch evidence or installed caches manually.
- Update the existing bootstrap's metadata path and CI consumers of the retired builder.
  Worker Core, canonical Skills and assets retain their exact source bytes.

## Evidence and next task

Both the native Claude package and marketplace passed strict installed-CLI validation
with no errors, warnings or directory findings. Both target archives passed exact
allowlist/source-byte/branding checks. Four canonical Skill validators and the 50
isolated Windows bootstrap assertions passed. Package reproducibility and final CI
are checked on the candidate before handoff.

Personal installation succeeded via `claude plugin marketplace add` and
`claude plugin install --scope user`; `claude plugin details` reports A.I.W.S. 0.6.2
and exactly four Skills, with no agents/hooks/MCP/LSP components. Codex was refreshed
via `codex plugin add`. Its enabled 0.6.2 cache has 19/19 canonical files; Claude's
enabled user-scoped cache and effective local source have 20/20 canonical files.
The non-AIWS configuration hashes and all three native Worker Core hashes stayed
unchanged. No inference session or credential inspection was used for verification.

The former generic directory, ZIP, builder and source directory were removed after
checking that the local generated artifacts contained only the known canonical files.
The remote source removal is proposed through the candidate PR; accepted `main`
remains 0.6.1 until Human-authorized integration. Historical records/caches were not
edited to erase lineage. The OpenAI ZIP is ready for the Human to import in ChatGPT;
neither account installation nor exact rendered `@A.I.W.S.` has been independently
observed. Client display/mention behavior must not be inferred from filenames.

Next gate: independent Human/Planner review of the source PR and its checks, followed
by explicit integration authorization. No automatic merge or public release.

## DONE

Only OpenAI and native Claude distributions remain in the candidate; both reproducibly
package canonical Skills under A.I.W.S. branding; Claude is installed and inventoried;
Codex's enabled local copy matches its updated source; Worker Core is preserved; a
reviewable PR and ChatGPT-ready OpenAI archive carry evidence and remaining host UI
limitations. Do not claim ChatGPT installation or functional inference without evidence.

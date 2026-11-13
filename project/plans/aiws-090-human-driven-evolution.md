# JP-AIWS-090 — Human Driven capability evolution

Status: **candidate branch created, discovery/audit pending**. Stable baseline: `main` at `d9b4d6b1c9678d6ae34005d084d5124e7783ca2c` (published release `v0.8.3` remains immutable). Scope approved by Human for **candidate development and evaluation**, not integration or release.

## Mission
Produce a reviewable, evidence-backed **A.I.W.S. 0.9.0 candidate** that improves the reusable methodology of canonical Skills, makes the Orchestrator/Worker/Skill Engineering architecture intelligible, tests specialized skill quality, and presents the Human Driven philosophy proudly without sacrificing a short README.

**Human-facing principles:** Human Driven · More Signal, Less Noise · Make it exist, make it work, make it better · Rigor, sin burocracia · Autonomía, sin irresponsabilidad · Excelencia, sin perfección.

## Adopted boundaries
- Preserve the stable `main` branch, `v0.8.3` tag and release, installed agent versions, plugin identity, and all existing data.
- Work and verify only on this candidate branch; use PR, independent review, required CI, and a final Human gate before any merge, tag, version rollout or public visibility change.
- Preserve compatibility for existing Skill IDs, package manifests, references and Worker Core installation. User-facing name proposals may be adopted in candidate; technical rename is not automatic and requires migration/alias and behavioral validation.
- A user-friendly **data triad** (Engineering / Analysis / Science) and **IT triad** (Development / Infrastructure / Security) are information architecture, not a quota forcing new Skills.
- `skill-engineering` owns researching/evaluating Skills; Orchestrator owns scope/delegation/gates, Worker Core owns worker behavior. Do not duplicate authority.
- Inspect `project/context.md` reconstruction metadata: currently its historical `active_plan` points to an older mission; reconcile only from evidence, without rewriting history or making the candidate appear adopted.
- No proprietary employer data, customer database extracts, credentials or corporate environment configuration enters this repository, external research services, or evaluation fixtures.

## Ordered bounded phases
1. **Inventory and audit (A0):** consume the already-requested JP canonical Skill audit when available; independently inspect baseline source and six specialist Skills, Skill Engineering, Worker Core and package/discovery contracts. Report actual overlap, regressions, missing ownership and evaluation gaps.
2. **Target design and admission (A0 → A2):** use Skill Engineering's admit / investigate / evaluate / adopt criteria. Assess specialist naming and compatibility, Model Development versus broader Data Science, Development as separate skill versus existing governance, and candidate Infrastructure and defensive Cybersecurity. Reject duplicates. Specify exact proposed ownership, tests and migration before editing identifiers.
3. **Candidate implementation (A1/A2 by bounded JP):** improve incumbent methodologies only for demonstrated gaps; add specialist Skills only if admission evidence warrants. Provide a lightweight markdown semantic data dictionary: root `README.md` navigation and one object page per table/view by default. Optional source/bronze/silver/gold organization documents actual layers and lineage, not imagined ones; source systems are not automatically Bronze storage.
4. **Identity and docs:** concise README with a clear 3-part core mental model, optional Skills and DLC, Human Driven philosophy and working multilingual landing-page links. Preserve archive and stable install instructions; document actual version/candidate status.
5. **Verification and Human gate:** predefine comparable 0.8.3 baseline and representative/held-out tasks per material change; run source/structural checks, full distribution parity, Windows/Linux setup checks, verified runtime discovery where available, and independent review matched to risk. Publish Draft PR candidate plus a compact decision brief. Human alone approves final integration and release.

## Acceptance
- No regressions in authority, Human gates, job packets, scope or plugin distribution; 0.8.3 stable unchanged.
- Each canonical Skill has a documented owner, entry conditions, exclusions, and evidence-backed minimal guidance.
- Every new Skill has an admitted recurring decision, non-overlapping ownership, reviewed source/provenance, bounded tests and meaningful observable utility; an unjustified proposal is rejected.
- Technical rename decisions include every integration surface (routes, tests, readmes, packaging, references, installers and backward compatibility), not search-and-replace.
- Dictionary stays lightweight for simple projects, supports evidence/uncertainty/curation/lineage, and scales to real medallion structures without mandating a lakehouse.
- The Human can understand the architecture and proceed through a verified installation.
- The candidate is reviewable and checked; **candidate DONE does not equal release DONE**.

## One next task
**Receive/read JP-AIWS-090-A audit and reconcile it against live `main`, then propose a bounded implementation sequence with named gates.** Do not implement speculative Skills or rename technical IDs before that evaluation.

## Explicitly out of scope
New agent runtime/orchestrator services, universal Skill installation promises, cloud deployments, software production rollouts, data migrations, mass DLC import, ongoing monitoring, or automatic merging/releasing.

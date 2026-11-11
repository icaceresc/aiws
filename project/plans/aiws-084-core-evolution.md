# JP-AIWS-084 — 0.8.3 candidate

Status: resumed under the Human scope correction; the prior behavioral experiment remains **NOT READY**, while 0.8.3 components have independent acceptance paths. Sole plan writer: Execution Orchestrator. Human retains integration, publication and release decisions.

## Outcome and boundaries

Develop and verify a portable Skill Engineering candidate, a bounded evidence-backed Data Analysis improvement, and a README explaining the approved architecture. Start at `f6cab5a597e36e7faaf599e25af4694ab7d7eb51`; preserve PR #15 and the 083 evidence. Do not modify Worker Core, install extensions, publish, merge, push, tag or release. One implementation round, one comparative evaluation and at most one material directed correction.

## Gates and sequence

1. Reconstruct baseline, packaging and 083 evidence; inspect external expertise and potential reuse. Research is read-only; README has a separate bounded owner.
2. Before editing Data Analysis, document material decision gaps, fixed observable criteria and synthetic cases. An independent reviewer defines a held-out case without seeing candidate results. Compare baseline and candidate under as equivalent conditions as available; retain prompts, responses and limitations.
3. Implement only justified candidate methodology and necessary routing and distribution changes. Demonstrate Skill Engineering through an external reuse decision.
4. Verify diagrams rendered, existing package/build checks, retained Skills and Worker Core, and actual discoverability where possible without installation. Obtain an independent final review. Record failures and uncertainty rather than weakening criteria.
5. Report GO or NO GO for Human review; leave release and integration to the Human.

## Delegation and current state

- Worktree: `feat/aiws-084-v083-core-evolution`, clean at creation from the approved baseline. Original checkout and its untracked evidence remain untouched.
- Antigravity: research reported in [research evidence](aiws-084-research.md). OpenCode 2: README implementation reported complete; global review pending. The independent reviewer defined the held-out case before candidate results.
- Evaluation protocol was recorded before the Data Analysis edits; its original frozen state was not separately hashed or committed. Results and limitations are in [evaluation](aiws-084-evaluation.md); [independent review](aiws-084-independent-review.md) found the original acceptance rule unmet. At that stop no 0.8.3 package, routing or manifest changes had been made; no installation, PR, merge, publication or release occurred.

## Human scope correction and current continuation

Human authorized Skill Engineering acceptance independently of the inconclusive Data Analysis experiment, one directed Data Analysis correction, integration and one final independent review. No further benchmark campaign is authorized. The experimental result remains NOT READY.

The Data Analysis candidate now explicitly requires checking period, population, definition and filter scope before asserting a contradiction. Its new recommendations were checked against the preserved research and primary sources on EDA, uncertainty, axis truncation and color; no behavioral improvement is claimed. The implementation requires final independent directed review; revert the candidate if that review finds it unsuitable.

Integration added the seventh Skill to routing, candidate manifest, builders, parity verification and setup inventories. Initial builds and most checks passed; two checks failed because redirecting temp files inside the checkout conflicts with tests that explicitly require outside-checkout paths. This cause is plausible from inspection, not proof they would pass elsewhere. No active installation was performed. Final packages must be rebuilt after the latest Skill edits. A new-session discovery test must not install anything; report honestly if unavailable.

The four packages were rebuilt after the source corrections. The plugin parity, OpenCode distribution, worker-config and six existing Skill validators passed. The Antigravity distribution test and one setup test still failed when their fixtures required temporary paths outside the checkout; a separate read-only path-guard check rejected a hypothetical outside path, but does not turn the original tests into PASS. The Skill creator's PyYAML-dependent validator remained unavailable; the repository's packaging checks validated frontmatter without adding dependencies.

Fresh-session discovery, without installation or manual loading, was observed in OpenCode 2 dispatch `ctx_a9777914196a`: the existing AIWS Skills appeared, but `skill-engineering` did not. Thus the source is present in all candidate packages, but automatic discovery in that active environment is **not established**. This is expected to require a supported distribution installation or a runtime configured to expose the candidate, neither of which was authorized. Do not equate package membership with live discovery.

## Skill Engineering practical admission: diagram design

Decision: use the existing Mermaid authoring path for this mission; do not build a diagram tool or incorporate an external package into the core. The explicit deliverable requires maintainable Mermaid, while [diagram-design](https://github.com/cathrynlavery/diagram-design) describes an optional HTML/SVG diagram capability and a specific visual direction. That capability may be worth evaluating as an external extension for a future task needing those outputs; it is not needed to satisfy this one. Its MIT license and active repository are visible in [GitHub metadata](https://api.github.com/repos/cathrynlavery/diagram-design); scripts, fonts, data access and compatibility still require review for any proposed use. Its own output and claimed runtime compatibility are not proof of fitness in our environment. No installation or code execution was authorized or performed.

This applies the candidate's direct-versus-external-versus-build decision to a real mission constraint. It demonstrates a useful decision path and owner boundary, not measured behavioral superiority over an unguided agent. The separate research matrix discusses `ultrademo` and `rea`; neither solves an authorized need in this mission, so both are deferred rather than rebuilt or installed.

## README render and boundary evidence

The README worker reported visual inspection. Subsequent inspection of its Orca transcript shows two Mermaid blocks sent to `mermaid.ink`, HTTP 200 image responses (61,603 and 100,170 bytes), and image-read tool calls for both. This is a worker-reported render and inspection, not independent visual acceptance; the renders were not preserved in the worktree. The transcript also shows the worker wrote a rendering script and images to the system temporary directory outside the authorized worktree. That exceeded the delegated write scope and Environment Adapter filesystem boundary. Do not interpret that as authorization for later external writes. The source diagrams contain repository documentation rather than private client data.

## Final review, corrections and remaining gates

The [final independent review](aiws-084-final-review.md) accepts Skill Engineering on methodology and practical utility, and Data Analysis as a useful guidance correction without behavioral efficacy claims. It finds structural package parity but identifies unresolved live discovery and test conditions. It requires removing two misleading README arrows and clarifying the canonical status of the candidate; the coordinator removed the `built on` arrows, used invisible layout links, and labeled the Skill group as the 0.8.3 candidate. An evidence-return arrow was added to direct execution. The coordinator rendered and visually inspected both corrected Mermaid blocks locally: `scratch/mission-flow-final.png` SHA-256 `df99e2b3d17388700a3a61877378edba333da63d7d0000ab3b11b5bbb8f155ad`; `scratch/aiws-architecture-final.png` SHA-256 `f457c6ab9c3ec923c0f425c31c847155e5dc371dd911f54fc89a326b17ece203`. The Mermaid source persists in README; PNGs are ignored scratch evidence. The cached Mermaid CLI 12.2.0 source entrypoints and package metadata were inspected; TEMP, TMP and Chrome profile were confined to scratch, with background networking and name resolution disabled by browser flags. This is not a full dependency audit or a system-wide proof of zero network activity.

GitHub reported the `v0.8.2` release published on 2026-11-10; README now states that fact and no longer asserts unverified cross-platform byte parity for 0.8.3. The originally described stable catalog remains 0.8.2; 0.8.3 is a source candidate only.

The final reviewer independently confirmed package checks, six existing validators, the two original temp-bound failures, and separate checks of their remaining guard assertions. A Windows `PermissionError` in setup tests was reproduced intermittently (one of two full reviewer runs; isolated reruns passed). Do not claim CI passes or assert a root cause. The two complete tests and automatic discovery remain outstanding for an environment where the necessary writes or installation are specifically authorized.

Security incident clarification: the earlier worker sent both repository Mermaid blocks to `mermaid.ink` without explicit authorization; this was an external transmission, albeit of documentation rather than client data. Its earlier render used default TEMP/TMP and possible outside writes cannot be audited. A subsequent render used a cached, previously downloaded Mermaid CLI; its claim that no downloaded executable ran was inaccurate. No installation was performed. These incidents remain documented rather than silently treated as resolved; the continuation confines its intended outputs to the worktree.

**Disposition:** candidate prepared for Human inspection, not release-ready. Structural integration and methodological reviews passed with stated limits. Discovery without installation failed to expose the new Skill, two original tests remain failing under the filesystem constraint, and post-review README corrections were locally verified but not subjected to another independent review. No merge, tag, push, installation or release is authorized.

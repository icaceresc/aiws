# JP-AIWS-091 — Safe Worker upgrade

**State:** 0.9.1 candidate under review, not adopted or released. Base: `0f86ec0b704767da1f9266010241f8ec760dd4ac`; branch `fix/aiws-091-safe-worker-upgrade`, Draft PR #18.

The Human authorized a 0.9.1 corrective mission covering readable diagrams, legacy review and safe local agent upgrades. The first Worker installer change at `ac92b449986b8c4cd603c521d07951e9ffdb9e68` passed independent source review and [Linux and Windows CI](https://github.com/icaceresc/ai-work-system/actions/runs/43482308482). This candidate adds explicit adapter failure cases, named diagrams, retirement of repository-internal legacy redirects, and 0.9.1 package metadata. The 0.9.0 release remains the adopted installation source until a separate release gate.

The installer must identify a known Worker and an explicitly approved adapter-loading instruction, preserve local instruction bytes, back up and verify before replacement, detect intervening edits and restore exact prior bytes on rollback. Unknown compositions must remain conflicts. Agent-specific paths and adapter content must not be copied to this repository.

**Human scope change:** synchronize the existing private ChatGPT Plugin, currently 0.8.3, with the final 0.9.1 version by updating the same Plugin, not creating a new identity. Explicitly remove obsolete installed paths outside the ten canonical Skills. Do not update ChatGPT yet: first obtain version approval and verify the final OpenAI package. Preserve the separate Human gate for integration and release.

Behavioral and Outcome Evals remain UNKNOWN. Preserve 0.8.3 and 0.9.0 releases and JP-090 history.

**Next gate:** complete candidate checks and seek a second independent review. Only afterward plan controlled per-agent deployment, read-only diagnosis of actual files, and a restorable trial without credentials or corporate data. Stop concurrent writers; do not update the agent executing the installation. Real CLI upgrade, discovery, rollback, actual GitHub rendering and ChatGPT update remain UNKNOWN. A separate Human decision is required before integration and release.

Candidate evidence: the six historical `orchestrator/` files were redirects with no unique methodology; internal active consumers were not found and their historical sources remain in Git. External consumers remain UNKNOWN. SVGs were inspected in an approximate local browser rendering at desktop and 350 px image width, not on GitHub. The four README local links and SVG XML were checked. Four 0.9.1 packages were built and checked for canonical source parity in a temporary checkout; no package was installed or published. CI and the final installer suite are reported on PR #18 for the resulting commit. The linked-adapter guard has a simulated test and a real symlink test; the latter was skipped locally because Windows did not permit creating a symlink. Windows junction behavior remains unverified.

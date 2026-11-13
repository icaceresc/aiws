# JP-AIWS-091 — Safe Worker upgrade

**State:** first implementation, bounded to local code and isolated tests. Base: `0f86ec0b704767da1f9266010241f8ec760dd4ac`; branch `fix/aiws-091-safe-worker-upgrade`.

The Human authorized a 0.9.1 corrective mission covering readable diagrams, legacy review and safe local agent upgrades. This first execution covers only the Worker installer and regression tests. No real installation, integration or publication is authorized at this stage. Stop after verification for independent review; a separate Human gate precedes integration and release.

The installer must identify a known Worker and an explicitly approved adapter-loading instruction, preserve local instruction bytes, back up and verify before replacement, detect intervening edits and restore exact prior bytes on rollback. Unknown compositions must remain conflicts. Agent-specific paths and adapter content must not be copied to this repository.

**Human scope change:** synchronize the existing private ChatGPT Plugin, currently 0.8.3, with the final 0.9.1 version by updating the same Plugin, not creating a new identity. Explicitly remove obsolete installed paths outside the ten canonical Skills. Do not update ChatGPT yet: first obtain version approval and verify the final OpenAI package. Preserve the separate Human gate for integration and release.

Behavioral and Outcome Evals remain UNKNOWN. Preserve 0.8.3 and 0.9.0 releases and JP-090 history.

# A.I.W.S. 0.9.2 — Renaissance

**Human Driven. AI Powered.**

Two canonical foundations, AIWS Orchestration and AIWS Worker Core, support four essential capabilities: orchestration, bounded Worker execution, Intelligent Routing, and Project & Scratch / Persistence. Specialist Skills provide complementary technical methods without new coordination layers.

Compared with 0.9.1, this release clarifies autonomous routing across agents, models and effort, separates requested from observed execution settings, strengthens secret-safe environment inspection, and makes authorized continuation and structured mission closure explicit. Installer recognition of the exact prior 0.9.2 candidate permits a safe upgrade; unknown customized instructions remain protected.

## Install or update

Use the source at tag `v0.9.2`, Git, Python 3.9+ and a configured agent. Follow [INSTALL.md](../INSTALL.md):

```text
python -B deployment/setup/aiws_setup.py plan
python -B deployment/setup/aiws_setup.py apply --yes
python -B deployment/setup/aiws_setup.py verify
python -B deployment/setup/aiws_setup.py verify --live
```

Review the plan before apply; live checks use fresh sessions and quota. A previously authorized update needs no repeated permission. Preserve native authentication, models, configuration and Orca Skills. No external MCP or executable third-party plugin is required. Start new sessions after updating.

Codex and ChatGPT use the OpenAI plugin package; Claude Code uses its native plugin. Antigravity and OpenCode distributions contain the canonical Skills in their native layouts. The Worker Core is installed separately through each agent's native instructions. Orca remains an optional coordination runtime. Structural equality and a fresh-session load are bounded evidence, not a guarantee of future agent behavior.

## Release assets and integrity

The release attaches `ai-work-system-0.9.2-{openai,claude,antigravity,opencode}.zip`, `ai-work-system-0.9.2-worker.md` and `SHA256SUMS`. Plugin archives contain only allowlisted manifests, Skills/references and branding assets. They exclude project controls, evaluation traces, synthetic fixtures, credentials and private workstation data. GitHub's automatic source archive is the repository source, not an installable plugin archive. `SHA256SUMS` identifies every attached distribution; the annotated tag identifies its source commit.

## Known limitations accepted for this release

- The first integral fire test remains **FAIL**. Subsequent CORE corrections were reviewed, but that behavioral test is not repeated or retrospectively converted to PASS. [Historical record](../evals/four-pillars/jp092-fire-evidence/REPORT.md).
- Intelligent Routing is heuristic and context dependent. No mathematical optimum, statistical reliability improvement or economic/quota savings have been established.
- The trace analyzer has known false positives and false negatives: [review 2](../evals/archive/four-pillars/jp092-corrective/review-2.md). Semantic review remains necessary; a detector PASS is not proof of no exposure.
- Effective agent effort, instruction provenance and consumption remain UNKNOWN where the runtime does not expose evidence. Fresh-session quotes alone do not prove internal instruction precedence.
- ChatGPT account installation must be verified in ChatGPT. Local package preparation does not update the account.

## Rollback

The installer records an exact backup ID and rollback command under the personal AIWS home. Use that ID rather than assuming that `latest` is the intended checkpoint:

```text
python -B deployment/setup/aiws_setup.py rollback --backup <recorded-id>
```

Rollback refuses changed or unknown content rather than overwriting it. Restart agent sessions afterwards. For repository recovery use the verified private Git bundle and full worktree archives recorded in the final-release plan. Those archives can contain private data and must not be uploaded as release assets. The previous published distribution is `v0.9.1`; rollback of instructions cannot reverse external actions already performed by an agent.

## Existing ChatGPT Plugin

Update the existing A.I.W.S. Plugin with the official OpenAI ZIP; do not create another Plugin. Preserve its technical ID `ai-work-system`, account identity, permissions and valid integrations. Record the source tag/commit and SHA-256 from the release. After upload, verify the new account release/version and load the Skill in a new ChatGPT conversation. This local mission delivers the archive and provenance; it makes no claim of account installation.

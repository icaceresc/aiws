# AIEWS v0.9.300 — AIE's first product, at home in Orca

**Human Driven · AI Powered · Evidence Verified.** Make it exist. Make it work. Make it better.

*Rigor, sin burocracia · Excelencia, sin perfección · Autonomía, sin irresponsabilidad.*

Status: **candidate (not yet published).** AIEWS is AIE's first product (AIE = Analytics, Intelligence and Engineering): the AI work system that produces reliable, verifiable results. 0.9.300 keeps the 0.9.203 capabilities (Project Persistence, experimental Agent Memory, Evidence Loop, Orchestration, Worker Core) and makes Orca their official home.

## What changes

- **Rename.** AIWS / A.I.W.S. becomes **AIEWS**. Skills `aiews-*` (still ten), plugins `aiews` and `aiews-continuity` in the `aiews-local` marketplace, `deployment/setup/aiews_setup.py`, hooks `aiews_*`, `worker/aiews-worker.md`, runtime home `~/.aiews` (`AIEWS_HOME` sets it). Repository: `icaceresc/aie-ws` (renamed at release; GitHub redirects the old name). Release assets: `aiews-0.9.300-{antigravity,claude,codex,continuity,opencode}.zip`.
- **Orca is the official home and primary channel.** Orca launches the agent CLIs, which load the native AIEWS plugins and Worker Core; every Orca bot, orchestrator and worker gets AIEWS with no Orca-specific code. The Core stays portable. See [deployment/orca](../deployment/orca/README.md).
- **Strategic Companion** (a profile any Orca bot adopts with a short SOUL block; not an identity), the **Project Orchestrator loop** and the **Smart Routing table**: Human → Companion → one Orchestrator per mission → Workers. See [strategic-companion](../skills/aiews-orchestration/references/strategic-companion.md), [orca-loop](../skills/aiews-orchestration/references/orca-loop.md) and [smart-routing](../deployment/orca/smart-routing.md). Routing remains a heuristic; savings are unmeasured.
- **ChatGPT retired as a channel.** The OpenAI/ChatGPT package, its upload instructions and its channel are gone; Codex keeps its own plugin (`tools/build_codex_plugin.py`, `dist/codex/`). History stays in Git (v0.9.203 and earlier).
- **Migration.** `aiews_setup.py apply` copies the Agent Memory store from `~/.aiws/memory` to `~/.aiews/memory` once (automatic, atomic, verified by integrity, counts and hash, safe against concurrent sessions), installs the renamed plugins and only then retires the legacy `aiws-*` plugins and hooks. `~/.aiws` is kept untouched; `AIEWS_HOME` sets the new home and `AIWS_HOME` only names the 0.9.203 home, which is read, never written. Memories written by still-open 0.9.203 sessions after the copy come over with `aiews_memory.py migrate --merge` (run it after restarting sessions). The project scope follows the repository rename with `aiews_memory.py rescope --from --to --reason --origin [--dry-run]` (`rescope --undo <batch> --reason <why>` reverts it). `verify` has a `split-brain` component that fails while a legacy hook still points at `~/.aiws/memory`.

## Install or update

`git clone --branch v0.9.300 https://github.com/icaceresc/aie-ws.git`, then `python -B deployment/setup/aiews_setup.py plan` (changes nothing), `apply --yes` and `verify`. Start new agent sessions afterwards.

On a workstation with Orca, Codex has two homes (the system `~/.codex` and Orca's managed Codex account home under Orca's app data), and the 0.9.203 Codex plugin is retired only after you trust the renamed hooks. Install in this order: `apply --yes`; then Orca's home with `CODEX_HOME` set for that command only (PowerShell: `$env:CODEX_HOME = "<Orca managed Codex account home>"; python -B deployment/setup/aiews_setup.py apply --agents codex --yes; Remove-Item Env:CODEX_HOME`; bash: `CODEX_HOME="<...>" python -B deployment/setup/aiews_setup.py apply --agents codex --yes`); you type `/hooks` in **each** Codex home and trust the `aiews-continuity` hooks; `apply --agents codex --yes` again in each home (retires 0.9.203); `aiews_memory.py migrate --merge` after restarting old sessions; `verify`. Until then `verify` reports `trust:codex` as `MANUAL` and `split-brain` as `FAIL` for Codex only, which is expected. [INSTALL.md](../INSTALL.md) has the exact steps.

The release attaches `aiews-0.9.300-{antigravity,claude,codex,continuity,opencode}.zip`, `aiews-0.9.300-worker.md`, `SOURCE.json` and `SHA256SUMS`. The annotated tag identifies the source commit.

## Return to 0.9.203

- **Undo the installation:** `python -B deployment/setup/aiews_setup.py rollback --backup <id>` for **every** apply, in reverse order, all of them (all-or-nothing; the Orca-home apply's rollback with the same `CODEX_HOME`), then `verify`. A backup records its `CODEX_HOME` and refuses another. Rollback first reinstalls 0.9.203 from the untouched `~/.aiws` channels, then removes AIEWS; the new `~/.aiews` store is kept.
- **Do not reinstall from a v0.9.203 checkout to go back:** that installer manages only `aiws-local`, so it does not revert 0.9.300 and both plugin sets would stay active.
- **Memories:** the 0.9.203 store in `~/.aiws` is untouched. To carry memories written under 0.9.300 back, run `aiews_memory.py export --out <file>` and then `import --merge <file>` (never a plain `import`, which replaces the store). Removing `~/.aiws` is the Human's decision.

## Known limits

The 0.9.202 and 0.9.203 limits still apply (see [RELEASE-0.9.202.md](RELEASE-0.9.202.md)): Agent Memory is experimental; Codex needs `/hooks` trust per Codex home; macOS and Linux agent sessions are not exercised. Smart Routing is a heuristic and quota or cost savings are unmeasured. Orca facts were verified on Orca 1.4.265 and may change with it; Orca plugins and automations are optional and not used. Bot templates are built into Orca, so the Companion is adopted with a SOUL block, not a template.

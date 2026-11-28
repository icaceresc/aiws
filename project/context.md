# AIE-WS (AIEWS) — current context

**In progress: AIEWS 0.9.500 — research, dogfooding of 0.9.400 and first changes** ([plan](plans/jp-aiews-09500-research.md), evidence and the proposed Job Packet in `evals/aiews-09500/`), on the candidate branch `release/0.9.500` (from `main` `2a34a14`). Nothing of it is adopted until the Human integrates that branch.

**Adopted version: AIEWS 0.9.400 — from strong guides to working sensors** ([release note](../distribution/RELEASE-0.9.400.md), [plan](plans/jp-aiews-09400.md)), released by the owner at [v0.9.400](https://github.com/icaceresc/aie-ws/releases/tag/v0.9.400) (`main` `2a34a14`, 2026-11-28 UTC) and installed on the personal PC for Claude Code, Codex and Antigravity: command guard and exposure sensor in the three agents, token meter and baseline, live Evidence Loop (pre-commit gate and turn-end check), mechanical report check in the orchestration flow, shorter session-start load; OpenCode removed; Orca-owned fixes written as requests ORCA-1 to ORCA-6 (`deployment/orca/orca-requests.md`).

**Previous: AIEWS 0.9.303 — Antigravity verified as a third channel** ([release note](../distribution/RELEASE-0.9.303.md), [plan](plans/jp-aiews-antigravity-09303.md)): the setup engine's Antigravity channel (Worker Core, `aiews`, `aiews-continuity`, live probe) was verified end to end, `agy` absent is skipped cleanly, Orca starts Antigravity workers, no trust step was needed; Claude Code and Codex unchanged. Previous: **AIEWS 0.9.302 — lean, quiet and installable**, released under the Strategic Companion's GO (JP aiews-stable-2026-11-23, PR #29) at [v0.9.302](https://github.com/icaceresc/aie-ws/releases/tag/v0.9.302), a fast-forward of `main`; control-only closure follows it. [Plan](plans/jp-aiews-09302.md), release note `distribution/RELEASE-0.9.302.md` (install note for the work workstation, measurements in `evals/aiews-09302/`). 0.9.302 fixed the slow-hook warnings (one hook process per event; Codex on Windows no longer nests PowerShell), cut the fixed session context about 11% and rewrote Smart Routing (cheapest sufficient default, Opus only for named cases, load spread across Claude, Codex and Antigravity). Installs and upgrades go through `tools/retain_previous_plugins.py` so open Codex sessions keep their hooks. Previous releases: [v0.9.301](https://github.com/icaceresc/aie-ws/releases/tag/v0.9.301) (`cc33bee`), [v0.9.300](https://github.com/icaceresc/aie-ws/releases/tag/v0.9.300) (`457314d`), [v0.9.203](https://github.com/icaceresc/aie-ws/releases/tag/v0.9.203) (`eb427a5`), v0.9.202 (`5872286`), v0.9.201 (`945df5c`). The repository is `icaceresc/aie-ws` (renamed from `icaceresc/ai-work-system`; GitHub redirects the old name) and stays private: members need access before cloning. AIE (Analytics, Intelligence and Engineering) is the startup; AIEWS (AIE-WS, the AIE Work System) is its first product: the AI work system that produces reliable, verifiable results. Previous releases: [v0.9.300](https://github.com/icaceresc/aie-ws/releases/tag/v0.9.300) (`457314d`), [v0.9.203](https://github.com/icaceresc/aie-ws/releases/tag/v0.9.203) (`eb427a5`), v0.9.202 (`5872286`), v0.9.201 (`945df5c`); the former 0.9.202 candidate branches are recoverable from the verified bundle `C:/Users/<user>/.aiws/backups/aiews-09202-final-branches-20261121.bundle` (`git clone --mirror <bundle>`; sha256 beside it).

## How we work (permanent, Human decision 2026-11-20)

**Make it exist. Make it work. Make it better.**

- **Rigor, sin burocracia** — rigor, without bureaucracy.
- **Excelencia, sin perfección** — excellence, without perfectionism.
- **Autonomía, sin irresponsabilidad** — autonomy, without irresponsibility.

These mottos describe how AIE works and stay in every future AIEWS version: README, release notes and this context.

## Hierarchy and home

Human (CEO, top authority, decides and is responsible) → Strategic Companion (an Orca bot: matures ideas with the Human, writes Job Packets, puts decisions on items with Needs-you buttons, delegates one Project Orchestrator per mission after GO, reviews reports with evidence, never executes) → Project Orchestrator (an Orca worker: plans in `project/plans/`, spawns Workers, gates via `ask`, reports with `worker_done`) → Workers. Reports flow back up. Orca is AIEWS's official home and primary channel (`deployment/orca/`); the Companion is a profile any Orca bot adopts (`deployment/orca/companion/`), never an official identity. The Core stays portable: independent of Orca, models and providers. The ChatGPT channel was retired in 0.9.300 (history in Git).

## Owners and working method

Two canonical foundations: `skills/aiews-orchestration/` owns orchestration (references `strategic-companion.md`, `orca-loop.md`, `worker-routing.md`); `worker/aiews-worker.md` owns Worker behavior. Nine specialist Skills complement it (ten Skills in all). Smart Routing is heuristic: provider-neutral rules in the Skill, the concrete Orca table in `deployment/orca/smart-routing.md`. Native deployment belongs to `deployment/` (setup engine `deployment/setup/aiews_setup.py`); manifests/builders to `distribution/` and `tools/`. Generated `dist/` is not source authority.

The Human retains strategic decisions and acceptance. Job Packets bound delegated work. Requested settings differ from observed settings; missing evidence is UNKNOWN. AIEWS tracks `project/` in Git by Human decision; ephemeral work belongs in ignored `scratch/`. Native authentication, user settings and Orca Skills must be preserved.

## Adopted limits

The first integral fire test is **FAIL**, preserved in `evals/four-pillars/jp092-fire-evidence/REPORT.md` and the protected raw archive; 0.9.400 closes its credential exposure with a deterministic guard and sensor (`evals/aiews-09400/s1-guards/`), verified live on the personal PC with Claude Code and Antigravity; on Codex the model refuses the probe's commands first, and the deny path was seen with a harmless command (`evals/aiews-09500/dogfooding.md`). Later CORE corrections are adopted without another fire test. Smart Routing remains heuristic; optimality, statistical reliability and quota savings are unmeasured. Trace-detector false positives/negatives remain accepted with semantic review (`evals/four-pillars/jp092-corrective/review-2.md`). Accepted 0.9.300 limits (release note): an intermediate step of the multi-home reverse rollback leaves the other Codex home without cache until the sequence ends; `migrate --merge` divergence detection does not cover a non-migrated store or an import-replace of the legacy store. These limits authorize no new optimization mission.

## Runtime homes and recovery

The setup engine owns `~/.aiews` (state, backups, reports, channels, `memory/`). The 0.9.203 home `~/.aiws` is kept untouched and read-only for AIEWS (it holds the 0.9.203 channels used by rollback, the protected backups — including `C:/Users/<user>/.aiws/backups/renaissance-final-20261115-a7d3`, never to be published — and the frozen 0.9.203 memory store); removing it is the Human's decision. Return to 0.9.203 only with `aiews_setup.py rollback --backup <id>` for every apply, in reverse order, each with its `CODEX_HOME`. Codex runs the renamed hooks only after the Human trusts them with `/hooks` in each Codex home (system `~/.codex` and Orca's managed account home). Historical decisions are in `project/plans/` and Git.

active_plan: project/plans/jp-aiews-09500-research.md

## Optional external DLC — diagram-design (Human authorization: 2026-11-16)

The Human authorizes **read-only use of the methodology** from [cathrynlavery/diagram-design](https://github.com/cathrynlavery/diagram-design) (reviewed commit `f6db0decea96de66b901331a0f79a8d4b147ebae`, Skill v2.6, MIT) as an optional external DLC for comprehensible diagrams, including ExampleCo CHURN Gold lineage, schema and Tableau handoff. It remains external to AIEWS's ten canonical Skills and is never an automatic dependency or authority expansion.

For corporate work, generate self-contained offline diagrams with no remote fonts, scripts or data transmission and no personal records. This approval covers consulting the pinned instructions and writing task-authorized local diagram drafts; it does **not** authorize installing plugins, running third-party scripts, changing agent configurations, auto-updating to a new commit, uploading corporate data, or broadening per-mission permissions. Further execution or installation requires a separate source and permission review under Skill Engineering.

## Self-install (0.9.301)

An agent installs AIEWS from a plain request: root `AGENTS.md` (imported by `CLAUDE.md`) sends install, update, repair or verify requests to `INSTALL.md`; it runs `plan`, asks the member once (which Orca bot, REPOINT consent, live checks), then `aiews_setup.py install --orca-bot BOT|none`, which applies and verifies every detected agent and every Codex home and ends with the steps only a human can do. The `orca-companion` component installs `deployment/orca/companion/SOUL-block.md` into the chosen bot's SOUL.md between versioned markers (written only with an explicit `--orca-bot`; surgical rollback). Accepted limits (Companion, Gate 2): races with another writer during setup (a re-registered marketplace, a replaced bot, a SOUL edit at that instant) are documented, not prevented. Evidence: `evals/aiews-09301/autonomy-test.md`.

## Project Persistence (0.9.201)

Every AIEWS-managed repository has `project/context.md` and `project/plans/`; `deployment/setup/aiews_setup.py init` creates them idempotently. The `aiews-continuity` plugin (`deployment/continuity/`) gives Claude Code, Codex and Antigravity one read-only core: READ at session start, VERIFY at turn end, `check` on demand. Hooks never write, close or approve; the mission's writer keeps that duty. It is installed by the setup engine as `continuity:*` beside the hook-free main plugin `aiews`. Evidence for the original design: `evals/aiws-09201/evidence/final-acceptance.md`. The synthetic and inert 0.9.203 Codex trust entries stay as an accepted leftover; they run nothing.

## Agent Memory (0.9.202, experimental)

One local SQLite + FTS5 store per workstation, `~/.aiews/memory/memory.db` (0.9.300 copied it once, verified, from `~/.aiws/memory/memory.db`), in the `aiews-continuity` plugin (`hooks/aiews_memory.py`): recall at session start, a once-per-session save reminder at turn end, autonomous maintenance (tag, merge, forget with history, snapshots, restore, `rescope` with `--undo`), Human-only `purge`, portable export/import; scopes per project (`git:<remote>`). `hooks/aiews_project.py` completes `project/` only in adopted repositories. The JP-12 verifier lives in `deployment/evidence-loop/` (Evidence Loop). The certified-learning line (JP-08 to JP-12) was abandoned by Human decision.

# AI Work System (AIWS) — current context

AIWS is a general-purpose, open-source system that makes agentic work more reliable and verifiable for anyone: one person, a small team, an existing company or a new one. It is not tied to one organization. Rules live in code where a check can enforce them and in short instructions where judgment is needed. Its name was AIEWS (AIE-WS) from 0.9.300 to 0.9.500; identifiers keep the `aiews` spelling (plugins `aiews` and `aiews-continuity`, Skills `aiews-*`, scripts `aiews_*.py`, variables `AIEWS_*`, data home `~/.aiews`); `~/.aiws` is the read-only home of AIWS 0.9.2.

**Adopted version: AIWS 0.9.501 — AI Work System again, current Smart Routing** ([release note](../distribution/RELEASE-0.9.501.md)). Every release has its note and evidence in `distribution/RELEASE-<version>.md`; 0.9.500 added the visible controls (hook trust by content hash, guard liveness canary, report check, regression set, release-closure check, local event record), 0.9.400 the working sensors (command guard, exposure sensor, token meter, live Evidence Loop), and 0.9.30x the self-install and the Antigravity channel.

**Done:** the repository is `icaceresc/aiws` ([plan](https://github.com/icaceresc/aiws/blob/archive/pre-half-cut/project/plans/archive/jp-aiws-rename.md)); its history was rewritten without private data and published ([plan](https://github.com/icaceresc/aiws/blob/archive/pre-half-cut/project/plans/archive/jp-aiws-public.md)); the owner's private terms and deployment notes live in the ignored `local/` overlay (template `local.example/`, check `tools/check_private_terms.py`); publication decisions (visibility, releases) are the Human's ([plan](https://github.com/icaceresc/aiws/blob/archive/pre-half-cut/project/plans/archive/jp-aiws-public.md)). Completed plans and closed evaluation campaigns left the tree for the Git tag `archive/pre-half-cut` (pinned commit `522d9fc`), each with its index: [plans](https://github.com/icaceresc/aiws/blob/archive/pre-half-cut/project/plans/archive/README.md), [evals](https://github.com/icaceresc/aiws/blob/archive/pre-half-cut/evals/archive/README.md); read any file with `git show archive/pre-half-cut:<path>`.

## How we work (permanent, Human decision 2026-11-20)

**Make it exist. Make it work. Make it better.**

- **Rigor, sin burocracia** — rigor, without bureaucracy.
- **Excelencia, sin perfección** — excellence, without perfectionism.
- **Autonomía, sin irresponsabilidad** — autonomy, without irresponsibility.

These mottos stay in every future AIWS version: README, release notes and this context.

## Hierarchy and home

Human (decides and is responsible) → Strategic Companion (an Orca bot: matures ideas with the Human, writes Job Packets, puts decisions on items with Needs-you buttons, delegates one Project Orchestrator per mission after GO, reviews reports with evidence, never executes) → Project Orchestrator (an Orca worker: plans in `project/plans/`, spawns Workers, gates via `ask`, reports with `worker_done`) → Workers. Reports flow back up. Orca is the official home and primary channel (`integrations/orca/`); the Companion is a profile any Orca bot adopts (`integrations/orca/companion/`). The Core stays portable: independent of Orca, models and providers.

## Owners and working method

One owner per rule; everything else links to it. `worker/aiews-worker.md` owns Worker behavior; `skills/aiews-orchestration/` owns orchestration (`strategic-companion.md`, `orca-loop.md`, `worker-routing.md`) with nine specialist Skills beside it; `integrations/orca/smart-routing.md` owns the concrete Orca routing table; `deployment/` owns native deployment (setup engine `deployment/setup/aiews_setup.py`, continuity plugin, Evidence Loop); `distribution/` and `tools/` own manifests and builders. Generated `dist/` is not source authority.

Before writing a rule as prose, ask whether a check can enforce it; keep prose for judgment. The checks CI runs are in `.github/workflows/aiews-checks.yml`. The idea of turning each recurring correction into a check comes from Lauren Tan's public work (brainmaxxing, MIT; no text or code copied), credited here at the Human's request.

The Human retains strategic decisions and acceptance. Job Packets bound delegated work. Requested settings differ from observed settings; missing evidence is UNKNOWN. AIWS tracks `project/` in Git by Human decision; ephemeral work belongs in ignored `scratch/`. Native authentication, user settings and Orca Skills must be preserved.

## Adopted limits

The first integral fire test is **FAIL**, preserved in `evals/four-pillars/jp092-fire-evidence/REPORT.md`; 0.9.400 closes its credential exposure with a deterministic guard and sensor (`evals/aiews-09400/s1-guards/`, live evidence in `evals/aiews-09500/dogfooding.md`). Smart Routing remains heuristic; optimality and quota savings are unmeasured. Trace-detector false positives and negatives remain accepted with semantic review. Other accepted limits are in the release notes. Accepted 0.9.300 limits (multi-home reverse rollback, `migrate --merge` divergence detection) are in `distribution/RELEASE-0.9.300.md`. These limits authorize no new optimization mission.

## Runtime homes and recovery

The setup engine owns `~/.aiews` (state, backups, reports, channels, `memory/`). `~/.aiws` is kept untouched and read-only (0.9.203 channels for rollback, protected backups, the frozen 0.9.203 memory store); removing it is the Human's decision. Return to 0.9.203 only with `aiews_setup.py rollback --backup <id>`, in reverse order, each with its `CODEX_HOME`. Codex runs the hooks only after the Human trusts them with `/hooks` in each Codex home, and asks again after every update that changes a plugin file. Historical decisions are in `archive/pre-half-cut:project/plans/archive/` and Git.

active_plan: project/plans/jp-aiws-half.md

## Optional external DLC — diagram-design (Human authorization: 2026-11-16)

The Human authorizes **read-only use of the methodology** from [cathrynlavery/diagram-design](https://github.com/cathrynlavery/diagram-design) (reviewed commit `f6db0decea96de66b901331a0f79a8d4b147ebae`, Skill v2.6, MIT) as an optional external DLC for comprehensible diagrams, including ExampleCo CHURN Gold lineage, schema and Tableau handoff. It remains external to AIWS's ten canonical Skills and is never an automatic dependency or authority expansion.

For corporate work, generate self-contained offline diagrams with no remote fonts, scripts or data transmission and no personal records. This approval covers consulting the pinned instructions and writing task-authorized local diagram drafts; it does **not** authorize installing plugins, running third-party scripts, changing agent configurations, auto-updating to a new commit, uploading corporate data, or broadening per-mission permissions. Further execution or installation requires a separate source and permission review under Skill Engineering.

## Self-install, persistence and memory

- **Self-install (0.9.301):** an agent installs AIWS from a plain request: root `AGENTS.md` sends install, update, repair or verify requests to `INSTALL.md`. Evidence: `evals/aiews-09301/autonomy-test.md` is archived in [`evals/archive/aiws-09301/`](https://github.com/icaceresc/aiws/blob/archive/pre-half-cut/evals/archive/aiws-09301/autonomy-test.md).
- **Project persistence (0.9.201):** every AIWS-managed repository has `project/context.md` and `project/plans/`; `aiews_setup.py init` creates them idempotently. The `aiews-continuity` plugin (`deployment/continuity/`) gives Claude Code, Codex and Antigravity one read-only core (READ at session start, VERIFY at turn end, `check` on demand); hooks never write, close or approve. Design evidence: [`evals/archive/aiws-09201/evidence/final-acceptance.md`](https://github.com/icaceresc/aiws/blob/archive/pre-half-cut/evals/archive/aiws-09201/evidence/final-acceptance.md).
- **Agent Memory (0.9.202, experimental):** one local SQLite + FTS5 store per workstation, `~/.aiews/memory/memory.db`, in the continuity plugin (`hooks/aiews_memory.py`); scopes per project (`git:<remote>`); only the Human purges. Details: `deployment/continuity/README.md`.
- **Event record:** `aiews_events.py` is frozen: it does not grow until something reads its output (see `deployment/continuity/README.md`).

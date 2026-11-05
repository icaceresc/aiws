<p align="center"><img src="assets/banner.png" alt="A.I.W.S. — Orchestrator and Workers" width="100%"></p>

# A.I.W.S.

AI Work System turns a Human's intent into bounded, verifiable technical work.
The Human makes material decisions. An **Orchestrator** clarifies the objective,
coordinates work and verifies evidence. A **Worker** performs an assigned technical
task, checks its result and reports without accepting its own work globally.

## Start working

**Directly:** install an Orchestrator distribution, describe your objective and
constraints, and agree on the result and decision gates. The Orchestrator can resolve
small work directly or delegate a bounded Job Packet (a self-contained task brief). A compatible agent with Worker
Core can also carry out a directly assigned technical task. The Orchestrator consults
specialist Skills when their methodology is relevant.

**With several agents:** Orca is the recommended coordination environment. The
Human may use ChatGPT as Strategic Orchestrator, then start a Codex or Claude Code
Executor Orchestrator in Orca. That agent coordinates managed Workers and returns
verified evidence for Human decisions. Orca is the coordination runtime, not an agent;
the portable CORE also works without Orca. See the [Orca workflow](deployment/orca/README.md).

```text
Human → Strategic Orchestrator → Executor Orchestrator in Orca
      → managed Workers → verified evidence → Human
```

These roles are assignments of responsibilities, not mandatory layers: one
Orchestrator can perform both coordination roles when appropriate. The Human retains
architecture, scope, risk and release decisions; a successful Worker report is evidence,
not global acceptance.

## Install and update

Current release: **0.8.0**. Build packages from the release tag (Windows and Linux
checkouts produce byte-identical archives) or use the release assets, review them
before installing, and preserve existing instructions and local changes.

**Let your agent do it.** Give a compatible agent (Codex, Claude Code, Antigravity or
OpenCode) access to this repository and say "Install A.I.W.S.". It follows
[INSTALL.md](INSTALL.md): detect, plan, ask only material questions, install through
official CLIs, verify with fresh sessions and report how to roll back. The guides below
remain the manual path.

| Family | Destination | Installation and update |
|---|---|---|
| Orchestrator distribution | ChatGPT and Codex | [OpenAI package and local Codex setup](distribution/README.md) |
| Orchestrator distribution | Claude Code | [Native Claude package](distribution/README.md#claude-code-personal-installation) |
| Orchestrator distribution | Antigravity | [Project-local Skills](deployment/antigravity/README.md) |
| Orchestrator distribution | OpenCode | [Project-local Skills](distribution/README.md#opencode-project-local-distribution) |
| Worker Core deployment | Codex, Claude Code, Antigravity | [Windows workstation bootstrap](deployment/windows/README.md) |
| Worker Core deployment | OpenCode | [Native OpenCode instructions](deployment/opencode/README.md) |

The Windows bootstrap's `-UpdateCore` is fail-closed: no prior real installation is
automatically recognized until its official fingerprint is verified. An unknown or
customized instruction file remains a conflict for local review. Outside Windows,
use the agent's native instruction mechanism to provide the canonical Worker Core.

## Canonical sources

| Owner | Source |
|---|---|
| General Orchestrator behavior | [Orchestrator Skill](skills/ai-work-system-orchestrator/SKILL.md) and its references |
| Technical Worker behavior | [Worker Core](worker/worker_core.md) |
| Model development | [Model Development Skill](skills/model-development/SKILL.md) |
| Semantic data dictionaries | [Semantic Data Dictionary Skill](skills/semantic-data-dictionary/SKILL.md) |
| Presentations | [Presentation Design Skill](skills/presentation-design/SKILL.md) |
| Descriptive analytics and BI | [Data Analysis Skill](skills/data-analysis/SKILL.md) |

Each Skill owns its methodology; generated packages contain copies, not new owners.
The optional [Environment Adapter](worker/environment_adapter.example.md) owns
Worker-side local routing and restrictions. Skills describe how to work; capabilities describe what a
runtime can do. Native tools and MCP are possible bindings, not CORE dependencies.
AIWS is harness-neutral: the CORE does not depend on any agent product or runtime.
The broader Deployment Adapter pattern binds portable behavior to an environment;
deployments own their runtimes, tools, resources, secrets, permissions and bindings,
so they can change without changing the methodology. Orca, GitHub, GitLab and Jira
are deployment options, not dependencies. Automate verification where reasonable;
escalate to the Human only decisions requiring Human judgment.
The architecture's evolving direction includes additional Skills, logical
capabilities/resources and automated evaluation; it does not claim a formal capability
registry, MCP server or generic eval framework already exists.

Each managed repository owns its own `project/context.md` and plans; there is no
shared project state, and Git tracking is a per-project choice. The [planning convention](skills/ai-work-system-orchestrator/references/planning-and-continuity.md)
explains this. `dist/` is generated output and `scratch/` is disposable. The six old `orchestrator/` paths
remain non-authoritative compatibility redirects because external consumers cannot be
ruled out. Historical Legacy files remain in Git at `b2655aa`; retrieve one with
`git show b2655aa:<path>`.

## Evidence and limits

The release packages have structural and parity checks. OpenCode has observed
native Worker Core inspection (A0) and reversible execution (A1), and a separately managed Orca A0; Antigravity has observed
project-local Skill reads and Core loading in disposable projects. Evidence varies by surface:
the fresh ChatGPT 0.8.0 load is not verified by the package checks, and an Orca Worker report does
not by itself establish effective permissions. The [active mission plan](project/plans/aiws-080-product-foundation.md)
records the exact evidence, independent reviews and remaining gates.

Versions follow `distribution/plugin.json` (0.6.x → 0.7.1 → 0.8.0). The historical
GitHub releases `v1.0.0` and `v1.0.1` predate that numbering and are kept unchanged;
0.8.0 is newer than both.

[MIT License](LICENSE)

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

Current release: **0.8.1** (Autonomous Bootstrap). Windows and Linux checkouts build
byte-identical archives; the release assets carry the same bytes and their SHA-256.
The source manifest targets **0.8.2**, which adds Data Engineering; its release assets
and tag are pending the Human's release decision.

**Let your agent do it** (new machine or update):

1. Clone the release: `git clone --branch v0.8.1 https://github.com/icaceresc/ai-work-system.git`
   (Git, Python 3.9+ and access to this private repository are required).
2. Sign in to your agents (Codex, Claude Code, Antigravity, OpenCode) as you normally do.
3. Open one of them in the cloned folder and say "Install A.I.W.S.".

The agent follows [INSTALL.md](INSTALL.md): it detects what is installed, asks only material
questions, installs through official CLIs into a stable `~/.aiws` channel (so the clone can be
moved or updated later), verifies with fresh sessions and reports how to roll back. ChatGPT
remains a manual ZIP upload. The guides below are the manual path.

| Family | Destination | Installation and update |
|---|---|---|
| Orchestrator distribution | ChatGPT and Codex | [OpenAI package and local Codex setup](distribution/README.md) |
| Orchestrator distribution | Claude Code | [Native Claude package](distribution/README.md#claude-code-personal-installation) |
| Orchestrator distribution | Antigravity | Global plugin via [INSTALL.md](INSTALL.md), or [project-local Skills](deployment/antigravity/README.md) |
| Orchestrator distribution | OpenCode | Global Skills via [INSTALL.md](INSTALL.md), or [project-local Skills](distribution/README.md#opencode-project-local-distribution) |
| Worker Core deployment | Codex, Claude Code, Antigravity, OpenCode | [INSTALL.md](INSTALL.md) (any OS), or the [Windows bootstrap](deployment/windows/README.md) |
| Worker Core deployment | OpenCode (project) | [Native OpenCode instructions](deployment/opencode/README.md) |

Unknown or customized instruction files are never overwritten; they are reported for
local review. The setup engine recognizes earlier AIWS Worker Core versions from
`worker/core_fingerprints.json`; the Windows bootstrap's `-UpdateCore` still recognizes none.

## Canonical sources

| Owner | Source |
|---|---|
| General Orchestrator behavior | [Orchestrator Skill](skills/ai-work-system-orchestrator/SKILL.md) and its references |
| Technical Worker behavior | [Worker Core](worker/worker_core.md) |
| Model development | [Model Development Skill](skills/model-development/SKILL.md) |
| Semantic data dictionaries | [Semantic Data Dictionary Skill](skills/semantic-data-dictionary/SKILL.md) |
| Presentations | [Presentation Design Skill](skills/presentation-design/SKILL.md) |
| Descriptive analytics and BI | [Data Analysis Skill](skills/data-analysis/SKILL.md) |
| Data pipelines, modeling and reliability | [Data Engineering Skill](skills/data-engineering/SKILL.md) |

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

The release packages have structural and parity checks. On the creator's Windows
workstation, fresh headless sessions of Codex, Claude Code, Antigravity and OpenCode 2
loaded the Worker Core and all five Skills after a bootstrap install, and each of the four
agents ran a real task as an Orca-managed Worker. A fresh ChatGPT conversation load is not
verified by these checks, and an Orca Worker report does not by itself establish effective
permissions. The [0.8.1 mission plan](project/plans/aiws-081-autonomous-bootstrap.md) records
the evidence, independent reviews, recovery boundary and remaining gates.

Versions follow `distribution/plugin.json` (0.6.x → 0.7.1 → 0.8.0 → 0.8.1 → 0.8.2). The historical
GitHub releases `v1.0.0` and `v1.0.1` predate that numbering and are kept unchanged;
0.8.x is newer than both.

[MIT License](LICENSE)

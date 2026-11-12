<p align="center"><img src="assets/banner.png" alt="A.I.W.S. — Orchestrator and Workers" width="100%"></p>

# A.I.W.S.

AI Work System turns a Human's intent into bounded, verifiable technical work.
The Human makes material decisions. An **Orchestrator** clarifies the objective,
coordinates work and verifies evidence. A **Worker** performs an assigned technical
task, checks its result and reports without accepting its own work globally.

## Start working

AIWS assigns responsibilities, not mandatory layers. The **Human** authorizes the
mission and material decisions; the **Orchestrator** matures intent, verifies evidence
and applies applicable operational gates; the **Worker** executes a bounded task and
reports without accepting its own work globally.

### Mission flow

```mermaid
flowchart TD
    H([Human])

    subgraph OR["Orchestrator roles (combinable)"]
        direction LR
        SO[Strategic Orchestrator]
        EO[Execution Orchestrator]
    end

    W[Workers]
    R[Direct result]

    H -->|authorizes mission<br/>and A3 gates| SO
    H -.->|may initiate directly| EO
    SO -.->|optional handoff| EO
    EO -->|verified results| SO
    EO -.->|evidence when direct| H
    EO -->|delegates Job Packet| W
    W -->|evidence| EO
    EO -->|executes directly| R
    R -->|verified evidence| H
    SO -->|consolidated evidence| H
```

The two Orchestrator roles are responsibility assignments; one agent can perform both.
The Human may initiate Execution directly when appropriate; the Orchestrator may
execute directly or delegate, and **verified evidence** returns to the Human. Orca is an
optional coordination runtime, not an authority.

### AIWS architecture

![A.I.W.S. architecture: Human authority, orchestration, canonical Skills, optional extensions, Workers, and their transversal execution foundation](assets/aiws-architecture.svg)

<details>
<summary>Editable Mermaid architecture (technical reference)</summary>

```mermaid
flowchart TD
    H([Human])

    subgraph AIWS["AIWS Orchestration"]
        direction TB
        SO[Strategic Orchestrator]
        EO[Execution Orchestrator]
    end

    W[Workers]

    subgraph CS["Canonical Skills<br/>(0.8.3 candidate)"]
        direction TB
        MD[model-development]
        DA[data-analysis]
        DE[data-engineering]
        SD[semantic-data-dictionary]
        PD[presentation-design]
        SE["skill-engineering<br/>(candidate)"]
    end

    subgraph DLC["DLC / Extensions<br/>(optional)"]
        direction TB
        X[...]
    end

    subgraph FOUNDATION["Worker Core + Environment Adapter<br/>(transversal foundation, not a mandatory phase)"]
        direction LR
        WC[Worker Core]
        EA[Environment Adapter]
    end

    H -->|authorizes mission<br/>and A3 gates| AIWS
    AIWS -->|delegates Job Packet| W
    CS -.->|advises| AIWS
    CS -.->|advises| W
    DLC -.->|extends| AIWS
    DLC -.->|extends| CS
    W -.->|may use| DLC
    W -.->|guided by| FOUNDATION
    CS ~~~ FOUNDATION
    DLC ~~~ FOUNDATION
```

</details>

- **Human** — authorizes the mission and retains material, architectural and release decisions.
- **AIWS Orchestration** — responsibilities performed by Strategic and Execution Orchestrators to coordinate missions. The `ai-work-system-orchestrator` Skill provides their shared methodology and holds no authority itself; authority rests with the agent performing the role, within Human gates.
- **Canonical Skills** — domain methodology consulted by Orchestrators and Workers; they advise, they do not hold authority.
- **`skill-engineering`** — proposed canonical Skill in the **0.8.3** candidate; it is not part of the published **0.8.2** release.
- **DLC / Extensions** — optional future additions; they can extend the methodology without changing the core.
- **Workers** — execute bounded tasks and report evidence.
- **Worker Core + Environment Adapter** — portable Worker behavior and optional local routing. They are a transversal foundation, not a mandatory phase of every mission.

### Direct work or Orca

**Directly:** install an Orchestrator distribution, describe your objective and
constraints, and agree on the result and decision gates. The Orchestrator can resolve
small work directly or delegate a bounded Job Packet (a self-contained task brief). A compatible agent with Worker
Core can also carry out a directly assigned technical task. The Orchestrator consults
specialist Skills when their methodology is relevant.

**With several agents:** Orca is the recommended coordination environment. The
Human may use ChatGPT as Strategic Orchestrator, then start a Codex or Claude Code
Execution Orchestrator in Orca. That agent coordinates managed Workers and returns
verified evidence for Human decisions. Orca is the coordination runtime, not an agent;
the portable CORE also works without Orca. See the [Orca workflow](deployment/orca/README.md).

### A brief example

A Human asks the Orchestrator to add a data-quality check to a pipeline. The
Orchestrator defines the outcome, acceptance test and Human gates, then either edits
one file directly or hands a bounded Job Packet to a Worker. The Worker edits the file,
runs the test, and reports the result and any side effects. The Orchestrator verifies
the change and returns evidence; the Human decides on material acceptance. For a
one-line fix, the same agent may do all three steps directly.

A successful Worker report is evidence, not global acceptance.

## Install and update

This checkout tracks an unapproved **0.8.3** candidate that includes the proposed
`skill-engineering` Skill. The latest published release is **0.8.2**. The 0.8.3
candidate has not been approved or published; cross-platform archive parity for
this candidate has not been verified.

**Let your agent do it** (new machine or update):

1. Clone the release: `git clone --branch v0.8.2 https://github.com/icaceresc/ai-work-system.git`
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
| Skill engineering (candidate) | [Skill Engineering Skill](skills/skill-engineering/SKILL.md) |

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
loaded the Worker Core and the five Skills available in **0.8.1** after a bootstrap install,
and each of the four agents ran a real task as an Orca-managed Worker. **0.8.2** added
Data Engineering as a canonical Skill. The **0.8.3** candidate keeps `skill-engineering`
under evaluation; it is not approved and is not part of the stable **0.8.2** release.
A fresh ChatGPT conversation load is not verified by these checks, and an Orca Worker
report does not by itself establish effective permissions. The [0.8.1 mission plan](project/plans/aiws-081-autonomous-bootstrap.md) records
the evidence, independent reviews, recovery boundary and remaining gates.

Approved versions are 0.6.x → 0.7.1 → 0.8.0 → 0.8.1 → 0.8.2; **0.8.3** is not
approved. The historical GitHub releases `v1.0.0` and `v1.0.1` predate that numbering
and are kept unchanged; 0.8.x is newer than both.

[MIT License](LICENSE)

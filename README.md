# A.I.W.S.

**Human Driven. AI Powered.**

A.I.W.S. is a portable methodology for working with AI: people set direction and retain authority, while agents turn intent into bounded, verifiable work.

[Get Started](#quick-start) · [Latest Stable Release](https://github.com/icaceresc/ai-work-system/releases/tag/v0.8.3) · [Documentation](#documentation)

<img src="assets/flags/gb.svg" alt="" width="18" height="9"> EN · [<img src="assets/flags/py.svg" alt="" width="18" height="9"> ES](README.es.md) · [<img src="assets/flags/de.svg" alt="" width="18" height="9"> DE](README.de.md) · [<img src="assets/flags/jp.svg" alt="" width="18" height="9"> JP](README.ja.md)

## How it works

The Human sets purpose and makes material decisions. **AIWS Orchestration** coordinates the mission; **Workers** can execute bounded tasks. Canonical Skills provide shared expertise, optional DLC extends capabilities, and Worker Core with an Environment Adapter guides execution. These components are complementary, not mandatory phases.

![A.I.W.S. architecture: Human authority, orchestration, canonical Skills, optional extensions, Workers, and their transversal execution foundation](assets/aiws-architecture.svg)

<details>
<summary>Editable Mermaid architecture</summary>

```mermaid
flowchart TD
    H([Human])

    subgraph AIWS["AIWS Orchestration"]
        direction TB
        SO[Strategic Orchestrator]
        EO[Execution Orchestrator]
    end

    W[Workers]

    subgraph CS["Canonical Skills"]
        direction TB
        MD[model-development]
        DA[data-analysis]
        DE[data-engineering]
        SD[semantic-data-dictionary]
        PD[presentation-design]
        SE["skill-engineering"]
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
    AIWS -.->|may use| DLC
    DLC -.->|assists| W
    W -.->|guided by| FOUNDATION
    CS ~~~ FOUNDATION
    DLC ~~~ FOUNDATION
```

</details>

## Mission flow

One agent may combine Orchestrator roles and work directly, or delegate to Workers. Evidence returns to the Human for material decisions. Orca is optional.

![Mission flow: Human sets the goal, an Orchestrator works directly or delegates, verifies evidence, and returns the result to the Human](assets/mission-flow.svg)

<details>
<summary>Editable Mermaid mission flow</summary>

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

</details>

## Quick Start

The stable release is **[v0.8.3](https://github.com/icaceresc/ai-work-system/releases/tag/v0.8.3)**.

1. Get the stable release: `git clone --branch v0.8.3 https://github.com/icaceresc/ai-work-system.git`
2. Open the repository with a compatible agent.
3. Follow [INSTALL.md for v0.8.3](https://github.com/icaceresc/ai-work-system/blob/v0.8.3/INSTALL.md) and verify the installation as instructed.

You need Git, Python 3.9 or newer, access to this private repository, and a configured compatible agent. See the [distribution guide](distribution/README.md) for provider-specific options and ChatGPT's manual upload.

## Documentation

- [Architecture and methodology](skills/ai-work-system-orchestrator/SKILL.md) · [Mission planning and continuity](skills/ai-work-system-orchestrator/references/planning-and-continuity.md)
- [Canonical Skills](skills/) · [Worker Core](worker/worker_core.md) · [Environment Adapter example](worker/environment_adapter.example.md)
- [Distributions and installation](distribution/README.md) · [Evidence and limits](project/plans/aiws-084-core-evolution.md)

The [previous detailed product overview](https://github.com/icaceresc/ai-work-system/blob/bec27b5b2f15d2651c0ee138247a030103b93230/README.md) remains available in Git history. See the evidence for runtime and evaluation limits.

**More signal, less noise.**

Make it exist. Make it work. Make it better.

[MIT License](LICENSE)

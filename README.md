<p align="center">
  <img src="assets/banner.png"
       alt="AI Work System — Orchestrator coordinating Workers"
       width="100%">
</p>

# A.I.W.S.

[![License: MIT](https://img.shields.io/badge/License-MIT-informational.svg)](LICENSE)

AI Work System is a portable method for turning Human intent into bounded, verifiable technical work. The Human retains material decisions; the Orchestrator matures intent and verifies globally; the Worker executes bounded work and returns technical evidence.

For a larger mission, a deployment may assign strategic coordination and technical execution to different Orchestrators. The Strategic Orchestrator matures the mission and protects Human gates; the Executor Orchestrator coordinates authorized technical work, can execute a bounded unit, and consolidates evidence. These are responsibilities, not mandatory layers or product names. A material change authored by the executor receives independent technical review; integration still requires authorization. A small task can be handled directly without unnecessary delegation.

```text
Human
  ↓
Orchestrator
  ├─ direct work, when appropriate
  └─ bounded work → Worker(s)
  ↓
evidence → Orchestrator verification → required reviews and gates → DONE
```

## How to use AIWS

Describe the desired outcome and constraints to an Orchestrator using the A.I.W.S. plugin or a compatible deployment. For a non-trivial mission, agree on scope, evidence and decision gates; the Orchestrator resolves the work directly or delegates a bounded Job Packet to a Worker. Review the evidence and make material decisions before adoption or integration. Specialist Skills are consulted when the task needs their methodology.

Workers use [Worker Core](worker/worker_core.md) through their native instructions. Codex, Claude Code, Antigravity and OpenCode are intended Worker targets; their role depends on the task. ChatGPT can perform strategic coordination, while Codex or Claude Code can coordinate technical execution where the deployment supports it. Orca is optional, as are GitHub, GitLab, Jira and other deployment tools.

The 0.8.0 release candidate has two product families:

| Family | Destinations | Source and deployment |
|---|---|---|
| Orchestrator Distributions | ChatGPT, Codex, Claude Code, Antigravity, OpenCode | Five canonical Skills in `skills/`; build and install guidance in [distribution](distribution/README.md) |
| Worker Core Deployments | Codex, Claude Code, Antigravity, OpenCode | One canonical [Worker Core](worker/worker_core.md); [Windows bootstrap](deployment/windows/README.md), [Antigravity](deployment/antigravity/README.md), and [OpenCode](deployment/opencode/README.md) guidance |

Deployment status varies by surface. The candidate's recorded native checks do not establish all five Skills on every platform, and Orca is not required for native Worker use.

## Current owners

| Path | Owner | Purpose |
|---|---|---|
| `skills/ai-work-system-orchestrator/` | Orchestrator | Canonical portable kernel and references for planning, delegation, development, and adoption behavior |
| `worker/worker_core.md` | Worker | Canonical Worker-side execution behavior |
| `skills/model-development/` | Model Development | Canonical portable CRISP-DM specialist methodology |
| `skills/semantic-data-dictionary/` | Semantic Data Dictionary | Canonical portable specialist methodology |
| `skills/presentation-design/` | Presentation Design | Canonical portable specialist methodology for presentations and slide decks |
| `skills/data-analysis/` | Data Analysis | Canonical portable specialist methodology for descriptive analytics, BI, metric contracts, and analytical source models |

The old `orchestrator/` general-source paths are compatibility redirects only. They do not define current AIWS behavior. Historical Legacy files remain in Git at `b2655aa`; retrieve a file with `git show b2655aa:<path>`.

```text
CORE
├── Orchestrator Skill
└── Worker Core

Specialized Skills
├── Model Development / CRISP-DM      canonical
├── Semantic Data Dictionary          canonical
├── Presentation Design               canonical
└── Data Analysis                     canonical

OpenAI Deployment
└── A.I.W.S. Plugin
    ├── Orchestrator
    ├── Model Development
    ├── Semantic Data Dictionary
    ├── Presentation Design
    └── Data Analysis
```

## OpenAI deployment

In Chat, the Human selects **A.I.W.S.** from the `@` plugin picker:

```text
OpenAI Chat
  ↓
A.I.W.S. Plugin
  ↓
Orchestrator Skill
  ├── general orchestration
  ├── when relevant → Model Development Skill
  ├── when relevant → Semantic Data Dictionary Skill
  ├── when relevant → Presentation Design Skill
  └── when relevant → Data Analysis Skill
```

Individual Skills are not the user-facing invocation surface. The Plugin is an OpenAI deployment, not portable CORE; `tools/build_openai_plugin.py` derives it from the shared metadata in `distribution/plugin.json` and owns its OpenAI-specific branding. The native Claude Code distribution is built by `tools/build_claude_plugin.py` from the same identity and canonical Skills. These are the only two supported distribution targets; the generic package is retired. See [distribution and installation](distribution/README.md). Generated `dist/` outputs are not sources of truth. The display name is **A.I.W.S.**; the stable technical identifier is `ai-work-system`, and each client's mention/command UI controls invocation syntax.

## Worker deployment

`worker/worker_core.md` is a portable layer added to a Worker implementation’s native instructions and capabilities. An optional Environment Adapter owns environment-specific routing and restrictions; it does not belong in portable CORE.

```text
native agent instructions and capabilities
+ Worker Core
+ Environment Adapter (optional)
+ project context
= effective Worker behavior
```

The optional [Orca integration pilot](deployment/orca/README.md) documents supervised coordination without adding a dependency to portable AIWS or the ChatGPT Plugin.

The [Windows workstation bootstrap](deployment/windows/README.md) provides opt-in agent installation, safe Worker Core setup, optional local Codex plugin installation, and structural checks. Initial desktop setup and account sign-in remain manual.

## Persistent projects

Each managed repository owns its own project state:

```text
<managed-repo>/
├── project/                    durable, reconstructive project state
│   ├── context.md
│   └── plans/
│       └── <finite-mission>.md
└── scratch/                    optional ephemeral agent workspace (Git-ignored by default)
```

There is no shared AIWS project state. Whether Git tracks `project/` is a per-project decision. `scratch/` holds only disposable work; anything that acquires durable value moves to its maintained owner. The convention and reconstruction rules are owned by `skills/ai-work-system-orchestrator/references/planning-and-continuity.md`.

## Architecture

The [Architectural North Star](ARCHITECTURE.md) distinguishes implemented behavior from evolving primitives:

- Skill: how to work.
- Capability: what can be done.
- Deployment Adapter: environment binding.
- Native tools, MCP, and CLIs: concrete bindings.

## License

[MIT](LICENSE)

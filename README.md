<p align="center">
  <img src="assets/banner.png"
       alt="AI Work System — Orchestrator coordinating Workers"
       width="100%">
</p>

# A.I.W.S.

[![License: MIT](https://img.shields.io/badge/License-MIT-informational.svg)](LICENSE)

AI Work System is a portable method for turning Human intent into bounded, verifiable technical work. The Human retains material decisions; the Orchestrator matures intent and verifies globally; the Worker executes bounded work and returns technical evidence.

```text
Human
  ↓
Orchestrator
  ↓
portable Skill behavior
  ↓
Worker(s)
  ↓
evidence → verification → DONE
```

## Current owners

| Path | Owner | Purpose |
|---|---|---|
| `skills/ai-work-system-orchestrator/` | Orchestrator | Canonical portable kernel and references for planning, delegation, development, and adoption behavior |
| `worker/worker_core.md` | Worker | Canonical Worker-side execution behavior |
| `skills/model-development/` | Model Development | Canonical portable CRISP-DM specialist methodology |
| `skills/semantic-data-dictionary/` | Semantic Data Dictionary | Canonical portable specialist methodology |
| `skills/presentation-design/` | Presentation Design | Canonical portable specialist methodology for presentations and slide decks |
| `skills/data-analysis/` | Data Analysis | Canonical portable specialist methodology for descriptive analytics, BI, metric contracts, and analytical source models |
| `legacy/orchestrator-prime/` | Legacy | Non-authoritative historical Orchestrator Prime / Custom GPT sources, including the former Semantic Data Dictionary protocol |
| `legacy/model-development/` | Legacy | Non-authoritative historical Model Development protocol |
| `legacy/master-mold/` | Legacy | Non-authoritative historical lineage of the Master Mold experiment that preceded AIWS |
| `legacy/visual-history/` | Legacy | Non-authoritative visual history of the AIWS identity, from the Orchestrator Prime logo to the current banner |

The old `orchestrator/` general-source paths are compatibility redirects only. They do not define current AIWS behavior.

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

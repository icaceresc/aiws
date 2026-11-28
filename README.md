<p align="center">
  <a href="README.md"><img src="docs/flags/gb.svg" width="20" height="15" alt=""></a>&nbsp;<a href="README.md"><b>English</b></a> &nbsp;·&nbsp;
  <a href="README.es.md"><img src="docs/flags/py.svg" width="20" height="15" alt=""></a>&nbsp;<a href="README.es.md">Español</a> &nbsp;·&nbsp;
  <a href="README.de.md"><img src="docs/flags/de.svg" width="20" height="15" alt=""></a>&nbsp;<a href="README.de.md">Deutsch</a> &nbsp;·&nbsp;
  <a href="README.ja.md"><img src="docs/flags/jp.svg" width="20" height="15" alt=""></a>&nbsp;<a href="README.ja.md">日本語</a> &nbsp;·&nbsp;
  <a href="README.zh.md"><img src="docs/flags/cn.svg" width="20" height="15" alt=""></a>&nbsp;<a href="README.zh.md">中文</a> &nbsp;·&nbsp;
  <a href="README.ru.md"><img src="docs/flags/ru.svg" width="20" height="15" alt=""></a>&nbsp;<a href="README.ru.md">Русский</a>
</p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/hero-dark.svg">
    <img src="docs/hero-light.svg" alt="AIE-WS 0.9.500, the AIE Work System: Human Driven, AI Powered, Evidence Verified" width="100%">
  </picture>
</p>

<p align="center">
  <img alt="Version 0.9.500" src="https://img.shields.io/badge/version-0.9.500-AC009B?style=flat-square">
  <img alt="Home: Orca" src="https://img.shields.io/badge/home-Orca-CF02C0?style=flat-square">
  <img alt="Agents: Claude Code, Codex, Antigravity" src="https://img.shields.io/badge/agents-Claude%20Code%20%C2%B7%20Codex%20%C2%B7%20Antigravity-6B4A78?style=flat-square">
  <img alt="Ten Skills" src="https://img.shields.io/badge/Skills-10-0338E0?style=flat-square">
  <img alt="Tested on Windows 11" src="https://img.shields.io/badge/tested-Windows%2011-0078D4?style=flat-square">
  <img alt="License MIT" src="https://img.shields.io/badge/license-MIT-lightgrey?style=flat-square">
</p>

# AIE-WS — The AIE Work System

**Human Driven · AI Powered · Evidence Verified**

AIE-WS is AIE's first product (AIE = Analytics, Intelligence and Engineering): a way of working
with AI agents that produces reliable, verifiable results. You set the goal and keep the
decisions; agents do bounded work and prove it with evidence. It installs into the agents you
already use (Claude Code, Codex, Antigravity) as instructions, Skills and a few small
hooks. It is not a new app or service. In commands and file names it is written `aiews`; the
repository is `aie-ws`.

**In one minute:**

- **You decide.** Nothing important happens without your GO, and you accept the result.
- **Agents work in bounded tasks.** Every mission has a written contract: goal, limits, checks.
- **Evidence, not promises.** Every result comes back with tests, diffs and a report you can check.

## Who does what

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/hierarchy-dark.svg">
    <img src="docs/hierarchy-light.svg" alt="Four levels: Human (CEO, decides, is responsible), Strategic Companion (an Orca bot that writes the Job Packet and never executes), one Project Orchestrator per mission, and Workers. Reports with evidence flow back up." width="680">
  </picture>
</p>

| Role | What it does | What it never does |
|---|---|---|
| **Human** | The CEO. Sets the goal, decides, gives the GO and accepts the result. Is responsible. | — |
| **Strategic Companion** | An Orca bot you configure. Matures your idea with you, writes the **Job Packet** (the mission's contract), asks you each decision with buttons, starts one Orchestrator after your GO, reviews its reports against evidence and tells you the result. | Execute the work. |
| **Project Orchestrator** | One per mission. Writes the plan, picks the right Worker for each task, supervises it and verifies the evidence. Asks the Companion at every gate. | Widen the scope. Talk to you directly. |
| **Workers** | Claude Code, Codex or Antigravity. Do one bounded task, check it locally and report with evidence. | Accept their own work. |

**Head of Engineering, with your own name in Orca.** The main bot holds the Head of Engineering role and uses AIEWS's Strategic Companion profile. Orca shows it under the name you choose, for example Punky: it is the bot you name in `install --orca-bot <name>`, not a new setting. Name, personality and settings are yours; AIE-WS ships the role, not an identity. A wider hierarchy (specialist leads) is still a pending Human decision, not part of this version.

## How a mission runs

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/mission-loop-dark.svg">
    <img src="docs/mission-loop-light.svg" alt="A loop of four steps: 1 Job Packet, 2 GO, 3 Orchestration, 4 Report; then the next mission starts again at 1." width="680">
  </picture>
</p>

1. **Job Packet.** You and the Companion turn an idea into a contract: goal, scope, what may and may
   not change, checks, and which decisions stay yours.
2. **GO.** You decide. Nothing runs before it.
3. **Orchestration.** The Orchestrator records the plan in the repository, starts Workers, verifies
   their evidence and brings every material decision back up as a question.
4. **Report.** Evidence flows back up: Workers → Orchestrator → Companion → you. You accept, or
   redirect, and the next mission starts with a new Job Packet.

## The Software Garden

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/software-garden-dark.svg">
    <img src="docs/software-garden-light.svg" alt="Orca is the official home and primary channel; the agents Claude Code, Codex and Antigravity also work without Orca. Below them, the portable AIE-WS Core: Project Persistence, Agent Memory, Evidence Loop, Orchestration, Smart Routing and ten Skills." width="680">
  </picture>
</p>

The Software Garden is everything that grows under every session and every agent. It is the same
Core in every agent and does not depend on Orca, on a model or on a provider.

| Part | What it does for you |
|---|---|
| **Project Persistence** | Each repository keeps its context and active plan in `project/`. A new session, of any agent, starts knowing what was decided and what comes next. |
| **Agent Memory** *(experimental)* | One local store per computer. Agents recall the project's learnings when a session starts, save new ones after real work, and keep the store tidy. Everything is logged and reversible; only you can delete permanently. |
| **Evidence Loop** | A verifier that runs the trusted tests in a separate process and refuses a change that brings a recorded defect back, even if the agent edited the tests. |
| **Orchestration** | Turns an idea into bounded missions: plan, delegate, verify. Used by the Companion and the Orchestrator. |
| **Smart Routing** | A maintained table that suggests the agent, model, effort and session for each kind of task. A heuristic, not a measured optimum. |
| **Worker Core** | The shared rules every agent follows: inspect, implement, check, report, and stop at decisions that are not theirs. |
| **Ten Skills** | Specialist know-how, loaded when a task needs it (below). |

| Skill | Use it for |
|---|---|
| [aiews-orchestration](skills/aiews-orchestration/SKILL.md) | Turning an idea into bounded, verified missions |
| [aiews-development](skills/aiews-development/SKILL.md) | Building, debugging, reviewing and testing software |
| [aiews-infrastructure](skills/aiews-infrastructure/SKILL.md) | Operations, deployment and reliability |
| [aiews-cybersecurity](skills/aiews-cybersecurity/SKILL.md) | Defensive security: threat models, access review, hardening |
| [data-analysis](skills/data-analysis/SKILL.md) | Metrics, dashboards and BI |
| [data-dictionary](skills/data-dictionary/SKILL.md) | What source data means: grain, time, lineage |
| [data-engineering](skills/data-engineering/SKILL.md) | Pipelines, data models and data quality |
| [data-science](skills/data-science/SKILL.md) | Experiments, statistical inference and predictive models |
| [presentation-design](skills/presentation-design/SKILL.md) | Presentations built from evidence |
| [skill-engineering](skills/skill-engineering/SKILL.md) | Creating and maintaining Skills |

## At home in Orca

[Orca](https://github.com/stablyai/orca) is AIE-WS's official home and primary channel. Orca
launches the agent CLIs, and each one loads the AIE-WS plugins and Worker Core that the installer
put in place, so every Orca bot, orchestrator and worker gets AIE-WS with no Orca-specific code.
The Companion uses Orca bot items for your decisions and Orca workers for missions.

The Core stays portable: without Orca the same agents work the same way, and any agent can play the
Companion or Orchestrator role in whatever channel you have.

Guides: [Orca](deployment/orca/README.md) · [Companion profile](deployment/orca/companion/README.md) ·
[Job Packet template](deployment/orca/companion/job-packet-template.md) · [Smart Routing](deployment/orca/smart-routing.md) ·
[Orchestrator loop](skills/aiews-orchestration/references/orca-loop.md)

## Supported agents

What was seen working in real sessions for 0.9.202 (0.9.300 keeps the capabilities and renames the plugins):

| Agent | Worker Core and Skills | Project Persistence | Agent Memory |
|---|---|---|---|
| Claude Code | Yes | Automatic | Automatic |
| Codex (also Orca-managed accounts) | Yes | Automatic after you trust the hooks with `/hooks` (again after every update that changes a file of the plugin) | Automatic after `/hooks` |
| Antigravity | Yes | Automatic | Automatic (saves go through a small queue because of its sandbox) |

## A working day

1. You tell Claude Code: *"Make the test suite pass. Don't commit."*
2. It reads the active plan from `project/` and this project's memories, fixes the code, runs the tests and reports.
3. Before it finishes, it saves what the next session would otherwise rediscover:
   `[aa7f238a] Shop conventions: the DSN comes from SHOP_DB_DSN, money in Decimal cents, UTC timestamps`.
4. Tomorrow a Codex session in Orca gets a refund task. It finds that memory and a pending
   business rule another agent recorded, and asks you instead of inventing the missing details.
5. After someone renames `SHOP_DB_DSN`, the next agent notices that the memory no longer matches
   the code. It replaces the memory, merges a duplicate and says so in its report.
6. If a later change brings a recorded defect back, the Evidence Loop refuses it, even when the tests were edited too.

Steps 1–5 come from real sessions in the 0.9.202 validation ([report](evals/aiews-09202-13/REPORT.md)); step 6 is
checked by the verifier's own suite and a release check.

## New in 0.9.500: controls you can see working

0.9.400 made the controls act; 0.9.500 shows that they run and makes them judge correctly.

- **Real Codex trust.** `verify` checks the content Codex trusted: after an update that changes a file of the plugin it says `/hooks` is needed in each Codex home, instead of a false PASS.
- **Guard liveness.** The command `aiews-guard-canary` proves the guard is running on a channel; seen live on Claude Code, Codex and Antigravity.
- **A fairer report check.** A hex number in a report's prose no longer gives a false FAIL: a content hash passes, an unknown id the prose calls a commit gives REVIEW, and declared commits (`--commits`), push, PR and tests still FAIL when false; remote-only branches are read by exact ref.
- **Regression set.** The failures already met run as tests against 0.9.400 and the candidate.
- **Closure checks.** `aiews_continuity.py check` fails when a tagged release still reads as a candidate; `plan` lists old OpenCode leftovers as an optional cleanup.
- **Local event record.** What the controls did (denials, canaries, verdicts, session starts) goes to `~/.aiews/events/` as closed metadata, with no content, commands or values.
- **Reviewer brief.** Independent reviews start from one template: read-only, exact SHA, report check first.

Details and measurements: [release notes](distribution/RELEASE-0.9.500.md).

## New in 0.9.400: controls that act by themselves

From strong guides to working sensors; the way you work does not change.

- **Security guards.** A command that lists the environment, disables a sandbox, skips Git hooks or kills processes by name is denied before it runs, in Claude Code, Codex and Antigravity. A credential printed by any other route is reported at the end of the turn.
- **Cost per task.** `tools/token_meter.py` measures tokens per session and per Orca task from the agents' own transcripts, with a baseline.
- **Live Evidence Loop.** An error turned into a control now stops the commit that brings it back (pre-commit gate) and warns at the end of the turn, not only in CI.
- **Verified reports.** `aiews_report.py check` compares what a Worker declares (files, commits, push, PR, checks) with Git and GitHub before anyone reads the report.
- **Lighter sessions.** Less text at session start; what only Orca can fix is written as requests ([orca-requests.md](deployment/orca/orca-requests.md)).

Details and measurements: [release notes](distribution/RELEASE-0.9.400.md).

## Install: tell your agent

1. **Get access.** The repository is private: ask for access to `icaceresc/aie-ws`, then clone it:

   ```text
   git clone https://github.com/icaceresc/aie-ws.git
   ```

2. **Open your agent in that folder** (Claude Code, Codex or Antigravity) and say: *"Install AIEWS"*.
3. **It does the rest.** It asks only what it must (for example, which Orca bot becomes your Strategic Companion), installs, verifies and hands you a short list of what only you can do (such as trusting the hooks in Codex). What the agent follows: [INSTALL.md](INSTALL.md).

## Install

You need Git, Python 3.9 or later (3.13 for the Evidence Loop) and at least one supported agent,
already signed in. The repository is private, so you need access to it.

```text
git clone --branch v0.9.500 https://github.com/icaceresc/aie-ws.git
cd aie-ws
python -B deployment/setup/aiews_setup.py plan
python -B tools/retain_previous_plugins.py -- python -B deployment/setup/aiews_setup.py install --orca-bot none
```

`plan` changes nothing and lists what it would install for each agent. `install` backs up, applies and verifies every detected agent,
and Codex in every Codex home (the system one and Orca's), prints a rollback id for each apply and ends with what only you
can do. Start new agent sessions afterwards. In Codex, type `/hooks` and trust the `aiews-continuity` hooks in every
Codex home you use, again after every AIEWS update that changes a file of that plugin (this one does). You can also just ask your agent:
*"Install AIEWS following INSTALL.md"*. Details: [INSTALL.md](INSTALL.md). In the commands, replace `none` with your Orca bot's name to make it your Head of Engineering.

To adopt a repository: `python -B deployment/setup/aiews_setup.py init --repo <path>`.

## Update

From your existing clone (an older one may be named `ai-work-system`; GitHub redirects the old name):

```text
git fetch --tags
git checkout v0.9.500
python -B deployment/setup/aiews_setup.py plan
# the wrapper keeps open Codex sessions working (it only runs the command if none is open); see INSTALL.md
python -B tools/retain_previous_plugins.py -- python -B deployment/setup/aiews_setup.py install --orca-bot none
```

From 0.9.203, `apply` copies your Agent Memory to the new home once and retires the old plugins.
With Codex: trust the renamed hooks with `/hooks`, then run `apply --agents codex --yes` again to
retire the 0.9.203 Codex plugin. With Orca there are two Codex homes (the system one and Orca's);
[INSTALL.md](INSTALL.md#what-install-does-manual-fallback) has the exact order. Then restart old sessions and run
`python -B deployment/continuity/aiews-continuity/hooks/aiews_memory.py migrate --merge`.

## Recover and roll back

- **Pause Agent Memory**: `python -B deployment/continuity/aiews-continuity/hooks/aiews_memory.py disable` (`enable` undoes it).
- **Undo a memory change**: `aiews_memory.py history`, then `restore <id>`, or `import` one of the
  automatic snapshots in `~/.aiews/memory/backups/`.
- **Move to another computer**: `aiews_memory.py export --out <file>`, then `import <file>` there.
- **Undo an installation**: `python -B deployment/setup/aiews_setup.py rollback` (once per apply).
- **Back to 0.9.203**: `python -B deployment/setup/aiews_setup.py rollback --backup <id>` for every apply, in reverse order, all of them (the Orca-home apply's rollback with the same `CODEX_HOME`), then `verify`. Setup refuses an out-of-order rollback and prints `NEXT` with the next backup and its `CODEX_HOME`. Reinstalling from a v0.9.203 checkout does **not** revert 0.9.300: that installer manages only `aiws-local`, so both plugin sets would stay active. The 0.9.203 store in `~/.aiws` is untouched; to carry memories written under 0.9.300 back, run `aiews_memory.py export --out <file>` and then `import --merge <file>` (never a plain `import`, which replaces the store). Removing `~/.aiws` is your decision.

More in [the release notes](distribution/RELEASE-0.9.500.md) and [deployment/continuity](deployment/continuity/README.md).

## How we work

> **Make it exist. Make it work. Make it better.**
>
> **Rigor, sin burocracia** · **Excelencia, sin perfección** · **Autonomía, sin irresponsabilidad**
>
> *Rigor, without bureaucracy · Excellence, without perfectionism · Autonomy, without irresponsibility*

## Limitations

- **The guard is a heuristic, not a sandbox.** It stops the known commands and their common variants, not a determined script; keeping credentials out of the agents' environment is Orca's (request ORCA-1). Each shell command pays about 200 ms on Windows.
- **Live checks are partial.** The guard canary was seen live on Claude Code, Antigravity and Codex (in an isolated home); the 0.9.500 closure checks and event record are proven by tests, not yet in a live session on every agent.
- **Agent Memory is experimental.** Whether an agent saves, how finely it splits learnings and
  whether it uses a memory depend on the model. A wrong forget is logged and reversible, but hides
  the memory until someone restores it. Memories never sync between computers: export and import them.
  Scopes per project are a convention for one user, not a security boundary.
- **Smart Routing is a heuristic.** No measured optimality or savings.
- **Codex needs `/hooks` trust** in each Codex home you use, and again after every AIEWS update that
  changes a file of the `aiews-continuity` plugin (0.9.500 does; 0.9.300 renamed the hooks).
- **Only Windows 11 was exercised.** macOS and Linux agent sessions are not.
- Orca details were verified on Orca 1.4.265 and may change with it. No promise of correct results,
  full autonomy or measured savings: agents can still be wrong; AIE-WS makes their work bounded,
  visible and verifiable.

## Inside the repository

[Orchestration](skills/aiews-orchestration/SKILL.md) · [Worker Core](worker/aiews-worker.md) · [Skills](skills/) · [Orca](deployment/orca/README.md) ·
[Project Persistence and Agent Memory](deployment/continuity/README.md) · [Evidence Loop](deployment/evidence-loop/README.md) ·
[Distributions](distribution/README.md) · [Install runbook](INSTALL.md) · [Release notes](distribution/RELEASE-0.9.500.md)

## Credits and license

- AIE-WS: [MIT License](LICENSE). Through 0.9.203 the repository and plugin were named
  `ai-work-system`; 0.9.300 renames them (see the [release notes](distribution/RELEASE-0.9.300.md)).
- Flag icons: [lipis/flag-icons](https://github.com/lipis/flag-icons), [MIT License](docs/flags/LICENSE).
- Project Persistence adapts ideas from [Planning with Files](https://github.com/OthmanAdi/planning-with-files) (MIT); see [deployment/continuity](deployment/continuity/README.md#provenance).
- Agent Memory was inspired by [Engram](https://github.com/Gentleman-Programming/engram) (MIT), persistent memory for AI coding agents with SQLite + FTS5. Inspiration only: AIEWS neither depends on Engram nor contains its code.

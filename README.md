<p align="center">
  <a href="README.md"><img src="docs/flags/gb.svg" width="20" height="15" alt=""></a>&nbsp;<a href="README.md"><b>English</b></a> &nbsp;·&nbsp;
  <a href="README.es.md"><img src="docs/flags/py.svg" width="20" height="15" alt=""></a>&nbsp;<a href="README.es.md">Español</a> &nbsp;·&nbsp;
  <a href="README.de.md"><img src="docs/flags/de.svg" width="20" height="15" alt=""></a>&nbsp;<a href="README.de.md">Deutsch</a><br>
  <a href="README.ja.md"><img src="docs/flags/jp.svg" width="20" height="15" alt=""></a>&nbsp;<a href="README.ja.md">日本語</a> &nbsp;·&nbsp;
  <a href="README.zh.md"><img src="docs/flags/cn.svg" width="20" height="15" alt=""></a>&nbsp;<a href="README.zh.md">中文</a> &nbsp;·&nbsp;
  <a href="README.ru.md"><img src="docs/flags/ru.svg" width="20" height="15" alt=""></a>&nbsp;<a href="README.ru.md">Русский</a>
</p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: light)" srcset="docs/hero-light.svg">
    <source media="(prefers-color-scheme: dark)" srcset="docs/hero-dark.svg">
    <img src="docs/hero-dark.svg" alt="AIWS 0.9.501, the AI Work System: Human Driven, AI Powered, Evidence Verified. A control panel with seven pilot lights on." width="100%">
  </picture>
</p>

<p align="center">
  <img alt="Version 0.9.501" src="https://img.shields.io/badge/version-0.9.501-AC009B?style=flat-square">
  <img alt="Agents: Claude Code, Codex, Antigravity" src="https://img.shields.io/badge/agents-Claude%20Code%20%C2%B7%20Codex%20%C2%B7%20Antigravity-6B4A78?style=flat-square">
  <img alt="Home: Orca" src="https://img.shields.io/badge/home-Orca-CF02C0?style=flat-square">
  <img alt="Tested on Windows 11" src="https://img.shields.io/badge/tested-Windows%2011-0078D4?style=flat-square">
  <img alt="License MIT" src="https://img.shields.io/badge/license-MIT-lightgrey?style=flat-square">
</p>

# AIWS — AI Work System

## The problem it solves

AI agents write code fast, but they say "done" without proof, drift out of scope and forget everything between sessions.

AI Work System (AIWS) makes you the CEO of an AI engineering team: every mission has a written contract, and every result comes back with evidence.

Its controls work like alarms with a pilot light: they do not only exist, they show you that they are on.

AIWS is not a new app. It installs into the agents you already use: Claude Code, Codex and Antigravity. It adds
instructions, Skills and a few small hooks. In commands it is written `aiews`. It is AIE's first product (AIE =
Analytics, Intelligence and Engineering).

Formerly AIEWS (0.9.300–0.9.500): the data folder `~/.aiews`, the plugin ids `aiews` and `aiews-continuity` and the Skill names keep that spelling, so existing installations update in place.

## Your AI engineering team

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: light)" srcset="docs/hierarchy-light.svg">
    <source media="(prefers-color-scheme: dark)" srcset="docs/hierarchy-dark.svg">
    <img src="docs/hierarchy-dark.svg" alt="Four levels: Human (CEO), Head of Engineering (Strategic Companion profile, your alias in Orca), one Project Orchestrator per mission, and Workers on Claude Code, Codex or Antigravity. The Job Packet and the GO flow down; evidence and reports flow up." width="600">
  </picture>
</p>

- 👤 **Human** — The CEO. Sets the goal, gives the GO, accepts the result.
- 🧭 **Head of Engineering** — Your main bot in Orca, the official home of AIWS. Develops the idea with you, writes the **Job Packet**, starts one Orchestrator after your GO and reviews its reports against evidence.<br>
  ⛔ *Never:* Execute the work.
- 🗺️ **Project Orchestrator** — One per mission. Writes the plan, picks each Worker with **Smart Routing**, verifies the evidence.<br>
  ⛔ *Never:* Widen the scope.
- 🛠️ **Workers** — Do one bounded task, check it locally, report with evidence.<br>
  ⛔ *Never:* Accept their own work.

- **Head of Engineering** is a role, not a program. You choose one Orca bot for it (`install --orca-bot <name>`). The
  bot keeps the name you gave it, for example Punky. AIWS installs the role as its *Strategic Companion* profile.
- **Job Packet**: the mission's contract: goal, scope, what may and may not change, checks, stop conditions and the
  decisions that stay yours ([template](deployment/orca/companion/job-packet-template.md)).
- **Smart Routing**: a maintained table that suggests agent, model and effort for each kind of task, and always puts an
  independent review on another agent family ([table](deployment/orca/smart-routing.md)). A heuristic, not a measured optimum.
- **Three agents**: Claude Code, Codex and Antigravity. OpenCode was removed in 0.9.400; `plan` lists its leftovers as an optional cleanup and changes nothing.

## Alarms with a pilot light: sensors that prove they work

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: light)" srcset="docs/controls-light.svg">
    <source media="(prefers-color-scheme: dark)" srcset="docs/controls-dark.svg">
    <img src="docs/controls-dark.svg" alt="A control panel with seven lit tiles: guard, Evidence Loop, report check, token meter, continuity and memory, event record v1 and regression set, each with the proof that it runs." width="600">
  </picture>
</p>

Each control does not only exist. It shows you that it is on.

- 🛡️ **Guard** — Before a shell command runs, it denies listing the environment, disabling a sandbox, skipping Git hooks or killing processes by name.<br>
  💡 *Pilot light:* `aiews-guard-canary` gets an answer only when the guard is running. Seen live on all three agents.
- 🔁 **Evidence Loop** — Runs the trusted tests in a separate process, plus the controls recorded for defects already fixed. When it runs, a covered defect that comes back is caught, even if the agent edits the tests.<br>
  💡 *Pilot light:* A verdict: PASS, REVIEW or FAIL. In a repository with registered controls, a FAIL warns the agent at turn end (a slow check reports at a later turn); the opt-in pre-commit gate refuses a commit that FAILs (REVIEW passes: you decide at integration).
- 🧾 **Report check** — `aiews_report.py check` compares what a Worker declares (files, commits, push, PR) with Git and GitHub, and runs the test commands the Orchestrator supplies.<br>
  💡 *Pilot light:* A verdict before anyone reads the report: PASS, REVIEW or FAIL.
- 🔢 **Token meter** — `tools/token_meter.py` measures tokens per session and per Orca task from the agents' own transcripts.<br>
  💡 *Pilot light:* One row per Orca task (or per session without a task id) among the sessions it can read. Antigravity is reported apart as UNKNOWN, never as zero.
- 🧠 **Continuity and memory** — The plan stays on disk in `project/`, learnings in Agent Memory. Where the AIWS hooks run (in Codex only after `/hooks`), a new session of any agent starts with the active plan and the project's memories; a plan too large for the start budget is replaced by a warning with its path.<br>
  💡 *Pilot light:* At every turn end the hooks warn the agent when plan and context disagree; `aiews_continuity.py check` also fails when a release with a local tag still reads as a candidate (run `git fetch --tags` first).
- 📼 **Event record v1** — The black box. One line per event: denials, canaries, verdicts and session starts. No content, commands, values or paths.<br>
  💡 *Pilot light:* The lines in `~/.aiews/events/`.
- 🧪 **Regression set** — 15 test cases from failures already met: 11 regressions and 4 controls of behavior that was already right (`evals/aiews-09500/regressions/run.py`).<br>
  💡 *Pilot light:* 15 of 15 pass on 0.9.500; on 0.9.400 only the 4 controls pass.

## A mission, end to end

```mermaid
flowchart TD
    A["💡 Idea"] --> B["📝 Job Packet<br/>you + Head of Engineering"]
    B --> C(["✅ GO<br/>your decision"])
    C --> D["🗺️ Plan in project/<br/>Project Orchestrator"]
    D --> E["🧭 Smart Routing<br/>picks agent, model, effort"]
    E --> F["🛠️ Workers<br/>one bounded task each · guard on"]
    F --> G["🔍 Evidence<br/>tests · Evidence Loop · report check"]
    G --> H["👀 Independent review<br/>another agent family"]
    H --> I(["🏁 You accept<br/>or redirect"])
```

1. **Job Packet.** You and the Head of Engineering turn an idea into a contract.
2. **GO.** You decide. Nothing runs before it.
3. **Plan.** The Orchestrator records the plan in `project/plans/`, so another session, of any agent, can continue from it.
4. **Routing and work.** Smart Routing picks the right Worker for each task; where the AIWS hooks run, the guard checks every shell command.
5. **Evidence.** Tests and the Evidence Loop check the code; the report check compares the Worker's claims with Git and GitHub.
6. **Review.** An agent of another family reviews the exact commit, read-only ([reviewer brief](deployment/orca/companion/reviewer-brief-template.md)).
7. **Your call.** You accept or redirect. What the Job Packet reserves for you comes back to you as a question; other decisions follow the authority the Job Packet gives.

## Install, update, roll back

**Install in one step.** Clone the repository (it is private: ask for access to `icaceresc/aiws`), open Claude Code,
Codex or Antigravity in that folder and say: *"Install AIWS"*. The agent follows [INSTALL.md](INSTALL.md): it asks only
what it must (for example which Orca bot becomes your Head of Engineering), installs, verifies, and hands you the
steps only you can do.

You need Git, Python 3.9 or later (3.13 for the Evidence Loop) and at least one of the three agents, signed in.

<details>
<summary>By hand</summary>

```text
git clone --branch v0.9.501 https://github.com/icaceresc/aiws.git
cd aiws
python -B deployment/setup/aiews_setup.py plan
python -B tools/retain_previous_plugins.py -- python -B deployment/setup/aiews_setup.py install --orca-bot none
```

`plan` changes nothing. `install` backs up, applies and verifies every detected agent (Codex in every Codex home, the
system one and Orca's) and ends with what only you can do. Replace `none` with your Orca bot's name to make it your
Head of Engineering. To adopt a repository: `python -B deployment/setup/aiews_setup.py init --repo <path>`.
</details>

**Codex: `/hooks` after every update.**

1. In Codex, type `/hooks`.
2. Trust the `aiews-continuity` hooks.
3. Repeat in every Codex home you use (the system one and Orca's).
4. Restart open agent sessions.

Do this again after every update that changes a plugin file (0.9.501 does). Until then the guard does not run in Codex,
and `verify` shows `trust:codex` as MANUAL.

**Update** from your clone. Replace `none` with your Orca bot's name so its Head of Engineering profile is updated too; use `none` only without Orca or without a chosen bot:

```text
git fetch --tags
git checkout v0.9.501
python -B tools/retain_previous_plugins.py -- python -B deployment/setup/aiews_setup.py install --orca-bot none
```

**Roll back.** `install` ends by printing the commands that undo it (`To undo this install`), with the Codex home where one
is needed: run those. To return to 0.9.400, run `rollback --backup <id>` for
every apply of the upgrade, in reverse order, each with the `CODEX_HOME` that `install` printed for it, then `verify`
from a checkout of `v0.9.400`.

<details>
<summary>Agent Memory: pause, undo, move</summary>

- Pause: `python -B deployment/continuity/aiews-continuity/hooks/aiews_memory.py disable` (`enable` undoes it). The commands below take the same prefix.
- Bring back a forgotten or merged-away memory: `history`, then `restore <id>` (what a merge changed in the kept memory stays). Importing an automatic snapshot from `~/.aiews/memory/backups/` replaces the whole store.
- Move to another computer: `export --out <file>` (it also writes `<file>.json`), copy both files, then run `import --merge <file>` there. Without `--merge`, `import` replaces the store (after saving a copy).

More in [deployment/continuity](deployment/continuity/README.md).
</details>

## New in 0.9.501: AI Work System again, current Smart Routing

A small patch release on top of 0.9.500; the controls are the same.

- **AI Work System (AIWS).** The product takes back its name; identifiers and the data folder stay, so updating needs no migration.
- **Smart Routing from the real catalogs.** The routing table follows the models each installed agent offers today (Claude Code, Codex, Antigravity), reads the 5-hour and weekly headroom where an agent reports it (`orca account list`, `agy -p /usage`), and marks the rest UNKNOWN.

Details: [release notes 0.9.501](distribution/RELEASE-0.9.501.md).

## New in 0.9.500: controls you can see working

0.9.400 made the controls act. 0.9.500 shows that they are running. It also removes false verdicts.

- **Real Codex trust.** `verify` checks the content Codex actually trusted, so a changed plugin shows MANUAL instead of a false PASS.
- **Guard canary.** `aiews-guard-canary` proves the guard is running on a channel, independent of the model.
- **Fairer report check.** A hex number in a report's prose no longer gives a false FAIL; remote-only branches are read by exact ref.
- **Regression set.** 15 test cases from failures already met (11 regressions, 4 controls), run against 0.9.400 and the candidate.
- **Closure checks.** `aiews_continuity.py check` fails when a release with a local tag still reads as a candidate (run `git fetch --tags` first).
- **Event record v1.** The local black box in `~/.aiews/events/events-v1.jsonl`.
- **Reviewer brief.** Every independent review starts from one template: read-only, exact SHA, report check first.

Details and measurements: [release notes 0.9.500](distribution/RELEASE-0.9.500.md). Earlier versions: [releases](https://github.com/icaceresc/aiws/releases) and [distribution/](distribution/).

## Honest limits

- **The guard is a heuristic, not a sandbox.** It stops the known commands and their common variants, not a determined
  script. Each shell command pays about 200 ms on Windows.
- **Codex needs `/hooks`** in each Codex home, again after every update that changes a plugin file.
- **Live checks are partial.** The canary was seen live on all three agents (Codex in an isolated home); the closure
  checks and the event record are proven by tests, not yet live on every agent.
- **The event record can drop an event** (a taken lock, a disk error, a missing AIWS home). AIWS never reads it, and
  it never blocks a control.
- **Agent Memory is experimental.** Whether an agent saves or uses a memory depends on the model. Memories never sync
  between computers.
- **Smart Routing is a heuristic.** No measured savings.
- **Only Windows 11 was exercised.** macOS and Linux sessions were not.
- No promise of correct results or full autonomy: agents can still be wrong. AIWS makes their work bounded, visible and verifiable.

## Links

- **Start here:** [INSTALL.md](INSTALL.md) · [Release notes 0.9.501](distribution/RELEASE-0.9.501.md)
- **How the team works:** [Worker Core](worker/aiews-worker.md) · [Orchestration](skills/aiews-orchestration/SKILL.md) ·
  [Head of Engineering profile](deployment/orca/companion/README.md) · [Job Packet template](deployment/orca/companion/job-packet-template.md) ·
  [Smart Routing](deployment/orca/smart-routing.md) · [Reviewer brief](deployment/orca/companion/reviewer-brief-template.md)
- **The controls:** [Guard, continuity, memory and event record](deployment/continuity/README.md) · [Evidence Loop](deployment/evidence-loop/README.md) ·
  [Regression set](evals/aiews-09500/regressions/README.md) · [Token meter](tools/token_meter.py)
- **Orca, the official home:** [Orca](https://github.com/stablyai/orca) · [AIWS in Orca](deployment/orca/README.md) · [Requests to Orca](deployment/orca/orca-requests.md)

<details>
<summary>The ten Skills</summary>

- [aiews-orchestration](skills/aiews-orchestration/SKILL.md) — Turning an idea into bounded, verified missions
- [aiews-development](skills/aiews-development/SKILL.md) — Building, debugging, reviewing and testing software
- [aiews-infrastructure](skills/aiews-infrastructure/SKILL.md) — Operations, deployment and reliability
- [aiews-cybersecurity](skills/aiews-cybersecurity/SKILL.md) — Defensive security: threat models, access review, hardening
- [data-analysis](skills/data-analysis/SKILL.md) — Metrics, dashboards and BI
- [data-dictionary](skills/data-dictionary/SKILL.md) — What source data means: grain, time, lineage
- [data-engineering](skills/data-engineering/SKILL.md) — Pipelines, data models and data quality
- [data-science](skills/data-science/SKILL.md) — Experiments, statistical inference and predictive models
- [presentation-design](skills/presentation-design/SKILL.md) — Presentations built from evidence
- [skill-engineering](skills/skill-engineering/SKILL.md) — Creating and maintaining Skills
</details>

> **Make it exist. Make it work. Make it better.**
>
> Rigor, sin burocracia · Excelencia, sin perfección · Autonomía, sin irresponsabilidad
>
> *Rigor, without bureaucracy · Excellence, without perfectionism · Autonomy, without irresponsibility*

**Credits and license.** AIWS: [MIT License](LICENSE). Flag icons: [lipis/flag-icons](https://github.com/lipis/flag-icons) ([MIT](docs/flags/LICENSE)).
Project Persistence adapts ideas from [Planning with Files](https://github.com/OthmanAdi/planning-with-files) (MIT).
Agent Memory was inspired by [Engram](https://github.com/Gentleman-Programming/engram) (MIT); AIWS neither depends on it nor contains its code.

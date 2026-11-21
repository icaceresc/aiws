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
    <img src="docs/hero-light.svg" alt="AIEWS 0.9.202, The Software Garden: Human, Orchestrator and Workers, with Project Persistence, Agent Memory and Evidence Loop across them" width="100%">
  </picture>
</p>

# AIEWS — The AIE Work System

**Human Driven · AI Powered · Evidence Verified**

AIEWS is a provider-independent way of working with AI agents. You set the goal and keep the
decisions; an orchestrating agent turns the goal into bounded work; worker agents (Claude Code,
Codex, Antigravity, OpenCode) carry it out and return evidence. It is installed into the agents
you already use: instructions, Skills and a few small hooks. It is not a new app or service.

## How it works

```text
Human ──goal, limits, decisions──▶ Orchestrator ──bounded Job Packets──▶ Workers
  ▲                                                                       │
  └──────────────── results with evidence: tests, diffs, reports ◀────────┘
```

Three capabilities run under every session and every agent (the **Software Garden**):

| | What it does for you |
|---|---|
| **Project Persistence** | Each repository keeps its context and active plan in `project/`. A new session, of any agent, starts knowing what was decided and what comes next. |
| **Agent Memory** *(experimental)* | One local SQLite store per computer. Agents recall the project's learnings when a session starts, save new ones when they finish real work, and keep the store tidy: merge duplicates, fix or forget obsolete entries. Everything is logged and reversible; only you can delete permanently. |
| **Evidence Loop** | A verifier that runs the trusted tests in a separate process and refuses a change that brings a recorded defect back, even if the agent edited the tests. |

Underneath are the two foundations: **Orchestration** (plan, route to the right agent, model and
effort, verify) and **Worker Core** (inspect, implement, check, report), plus ten specialist
Skills for development, infrastructure, security, data and presentations.

## Supported agents

What was seen working in real sessions for 0.9.202:

| Agent | Worker Core and Skills | Project Persistence | Agent Memory |
|---|---|---|---|
| Claude Code | Yes | Automatic | Automatic |
| Codex (also Orca-managed accounts) | Yes | Automatic after you trust the hooks once with `/hooks` | Automatic after `/hooks` |
| Antigravity | Yes | Automatic | Automatic (saves go through a small queue because of its sandbox) |
| OpenCode | Yes | Automatic (turn-end checks arrive at the next turn) | Command line only |

[Orca](https://github.com/stablyai/orca) is optional: it adds workspaces and managed workers. ChatGPT can use the same
Skills through the AIWS plugin, which you upload in ChatGPT yourself.

## Quick start

You need Git, Python 3.9 or later (3.13 for the Evidence Loop) and at least one agent above,
already signed in. The repository is private, so you need access to it.

```text
git clone --branch v0.9.202 https://github.com/icaceresc/ai-work-system.git
cd ai-work-system
python -B deployment/setup/aiws_setup.py plan
python -B deployment/setup/aiws_setup.py apply --yes
python -B deployment/setup/aiws_setup.py verify
```

`plan` changes nothing and lists what it would install for each agent. `apply` backs up first
and prints a rollback id. Start new agent sessions afterwards. In Codex, type `/hooks` once and
trust the `aiws-continuity` hooks. You can also just ask your agent: *"Install AIEWS following
INSTALL.md"*. Details: [INSTALL.md](INSTALL.md).

To adopt a repository: `python -B deployment/setup/aiws_setup.py init --repo <path>`.

## What a working day looks like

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

## How we work

> **Make it exist. Make it work. Make it better.**
>
> **Rigor**, without bureaucracy · **Excellence**, without perfectionism · **Autonomy**, without irresponsibility

## Limitations

- Agent Memory is **experimental**. Whether an agent saves, how finely it splits learnings and
  whether it uses a memory depend on the model. Agents may forget memories on their own judgment;
  that is logged and reversible, but a wrong forget hides a memory until someone restores it.
- Codex runs the hooks only after you trust them with `/hooks`, in each Codex home you use,
  and again after the hooks file changes.
- Memories are never synchronized between computers: export and import them. Scopes per project
  are a convention for one user, not a security boundary.
- No promise of correct results, full autonomy or measured savings. Agents can still be wrong;
  AIEWS makes their work bounded, visible and verifiable. One real run per validation scenario,
  no statistics. Tested on Windows 11.

## Recover and roll back

- **Pause Agent Memory**: `python -B ~/.aiws/channels/claude/aiws-continuity/hooks/aiews_memory.py disable` (`enable` undoes it).
- **Undo a memory change**: `aiews_memory.py history`, then `restore <id>`, or `import` one of the
  automatic snapshots in `~/.aiws/memory/backups/`.
- **Move to another computer**: `aiews_memory.py export --out <file>`, then `import <file>` there.
- **Undo an installation**: `python -B deployment/setup/aiws_setup.py rollback` (once per apply).
- **Back to 0.9.201**: `git checkout v0.9.201`, then `python -B deployment/setup/aiws_setup.py apply --yes`. Your memories stay in `~/.aiws/memory/`.

More in [the release notes](distribution/RELEASE-0.9.202.md) and [deployment/continuity](deployment/continuity/README.md).

## Inside the repository

[Orchestration](skills/aiws-orchestration/SKILL.md) · [Worker Core](worker/aiws-worker.md) · [Skills](skills/) ·
[Project Persistence and Agent Memory](deployment/continuity/README.md) · [Evidence Loop](deployment/evidence-loop/README.md) ·
[Distributions](distribution/README.md)

## Credits and license

- AIEWS: [MIT License](LICENSE). Its technical identifier remains `ai-work-system`, so existing
  plugins and installations keep working.
- Flag icons: [lipis/flag-icons](https://github.com/lipis/flag-icons), [MIT License](docs/flags/LICENSE).
- Project Persistence adapts ideas from [Planning with Files](https://github.com/OthmanAdi/planning-with-files) (MIT); see [deployment/continuity](deployment/continuity/README.md#provenance).

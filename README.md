# A.I.W.S. 0.9.201 — Project Persistence

**Human Driven. AI Powered.**

People set the direction and retain authority. Agents turn ideas into bounded work with evidence. AIWS gives agents a shared method for scope, authorization, verification and handoffs, reducing the need to reconstruct decisions each session. It does not guarantee correct outcomes.

[English](README.md) · [Español](README.es.md) · [Deutsch](README.de.md) · [日本語](README.ja.md)

## Two canonical foundations, four essential capabilities

1. **AIWS Orchestration** shapes the mission, coordinates work and verifies the result against its objective.
2. **AIWS Worker Core** guides bounded execution: inspect, implement, check and report evidence within authorization.
3. **Intelligent Routing** chooses direct work or Workers, agents, models and effort to fit the task, available options and resource constraints. Requested and observed settings are recorded separately.
4. **Project & Scratch / Persistence** keeps objectives, decisions and progress in `project/` across sessions; disposable experiments belong in ignored `scratch/`. Git preserves reviewable changes. Since 0.9.201, read-only hooks in Claude Code, Codex, Antigravity and OpenCode give a new session the active plan and warn when `project/` is inconsistent; only the mission's writer changes it.

Orchestration and Worker Core are the two foundations. Routing and Persistence make them practical across tasks and sessions. Specialist Skills supply domain methods when needed, without another coordination layer.

```mermaid
flowchart LR
    H[Human] --> O[AIWS Orchestration]
    O --> W[Workers]
    W --> V[Verified results]
    V --> H
    R[Intelligent Routing] -.-> O
    P[Project Persistence] -.-> O
    P -.-> W
    S[Specialist Skills] -.-> W
```


The Human authorizes scope and accepts results. An Orchestrator may execute directly or delegate a **Job Packet**: a bounded task contract defining objective, context, allowed changes, authority, acceptance checks and report.

## Agents and Orca

Codex, Claude Code, Antigravity and OpenCode can coordinate or execute work using their native instruction and Skill mechanisms. Orca is an optional runtime for workspaces, managed Workers and evidence; it is not a fifth agent or a requirement. ChatGPT can help prepare missions through the existing AIWS Plugin; account updates are verified in ChatGPT itself.

## Install and start

Use Git, Python 3.9+ and a configured compatible agent. This repository currently requires private access. Start from [v0.9.201](https://github.com/icaceresc/ai-work-system/releases/tag/v0.9.201):

```text
git clone --branch v0.9.201 https://github.com/icaceresc/ai-work-system.git
cd ai-work-system
python -B deployment/setup/aiws_setup.py plan
```


Ask your agent to install or update AIWS following [INSTALL.md](INSTALL.md), review the detected plan, apply it and verify with fresh sessions. Cloning alone does not install AIWS. For work, describe your objective and boundaries; use a Job Packet when delegation helps. Updates preserve native authentication and configuration; the installer provides backups and rollback.

## Known limits

0.9.2 retains the historical integral fire-test **FAIL**. Subsequent authorized corrections are adopted without rerunning that test. Routing is a context-dependent heuristic, not a proven mathematical optimizer. Reliability gains, quota savings and economic savings have not been measured. The trace detector has false positives and negatives and requires semantic review; silence is not proof of safety.

[Historical FAIL](evals/four-pillars/jp092-fire-evidence/REPORT.md) · [Detector findings](evals/four-pillars/jp092-corrective/review-2.md) · [Release and rollback](distribution/RELEASE-0.9.201.md)

## Sources

[Orchestration](skills/aiws-orchestration/SKILL.md) · [Worker Core](worker/aiws-worker.md) · [Skills](skills/) · [Distributions](distribution/README.md) · [MIT License](LICENSE)

**Make it exist. Make it work. Make it better.**

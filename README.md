# A.I.W.S.

**Human Driven. AI Powered.**

A portable way to work with AI: people set the direction and keep authority; agents help turn ideas into bounded, verifiable work.

**More Signal. Less Noise.**

**Make it exist. Make it work. Make it better.**

Rigor without bureaucracy · Autonomy without irresponsibility · Excellence without perfection

[Get started](#get-started) · [Stable release v0.8.3](https://github.com/icaceresc/ai-work-system/releases/tag/v0.8.3) · [Documentation](#documentation)

[<img src="assets/flags/gb.svg" alt="English" width="100">](README.md) · [<img src="assets/flags/py.svg" alt="Español" width="100">](README.es.md) · [<img src="assets/flags/de.svg" alt="Deutsch" width="100">](README.de.md) · [<img src="assets/flags/jp.svg" alt="日本語" width="100">](README.ja.md)

## How it works

**Human** sets the goal and boundaries, makes important decisions and accepts the result.

**AIWS Orchestration** helps shape and coordinate the work, checks the evidence, and can work directly or delegate. **AIWS Worker** guides an agent carrying out a bounded task and reporting its results; a Human can also work directly with a Worker. **Skills** give agents methods for specific kinds of work. Orca is optional.

![Architecture: the Human directs the work; orchestration, Workers, Skills and optional extensions support it.](assets/aiws-architecture.svg)

1 Human · 2 AIWS Orchestration · 3 Skills · 4 AIWS Worker · 5 optional extensions · 6 Environment Adapter

## Mission flow

One agent may coordinate and work directly or delegate bounded tasks. A Human can also work directly with a Worker.

![Mission flow: the Human sets the goal; orchestration delegates or works directly, verifies evidence and returns results. A Human may also work directly with a Worker.](assets/mission-flow.svg)

1 Human · 2 Orchestration · 3 Worker · 4 direct work · 5 Orchestration verifies

## Areas of expertise

The 0.9 candidate aims for two complementary triads:

| Data | IT |
| --- | --- |
| Data Engineering: reliable data pipelines | [Development](skills/aiws-development/SKILL.md) (`aiws-development`): building and reviewing software |
| Data Analysis: understanding and communicating data | [Infrastructure](skills/aiws-infrastructure/SKILL.md) (`aiws-infrastructure`): systems, operations and reliability |
| Data Science: statistics, experiments and predictive models | [Cybersecurity](skills/aiws-cybersecurity/SKILL.md) (`aiws-cybersecurity`): defensive security and validation |

Other specialties cover data dictionaries, presentation design and skill engineering. Orchestration is also a Skill; Worker instructions are separate. These are the candidate's intended capabilities, still under implementation and verification. In this checkout Data Science is named `data-science`; the stable release has its own names and contents.

## Get started

The published stable version is **[v0.8.3](https://github.com/icaceresc/ai-work-system/releases/tag/v0.8.3)**. You need Git, Python 3.9 or newer, access to this private repository and a configured compatible agent.

1. Get the stable version: `git clone --branch v0.8.3 https://github.com/icaceresc/ai-work-system.git`
2. Open the cloned repository with your agent and ask it to install A.I.W.S. following [the v0.8.3 installation guide](https://github.com/icaceresc/ai-work-system/blob/v0.8.3/INSTALL.md).
3. Review its plan and follow the guide to install and verify. ChatGPT requires a manual upload; actual availability depends on the agent and its capabilities.

Cloning alone does not install AIWS. This page describes the unreleased 0.9 candidate; installing v0.8.3 does not install that candidate.

## Documentation

[Orchestration](skills/aiws-orchestration/SKILL.md) · [Skills](skills/) · [AIWS Worker](worker/aiws-worker.md) · [Environment Adapter example](worker/environment_adapter.example.md) · [Distributions](distribution/README.md) · [Candidate plan and limits](project/plans/aiws-090-human-driven-evolution.md) · [MIT License](LICENSE)

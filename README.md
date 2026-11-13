# A.I.W.S.

**Human Driven. AI Powered.**

A portable way to work with AI: people set the direction and keep authority; agents help turn ideas into bounded, verifiable work.

**More Signal. Less Noise.**

**Make it exist. Make it work. Make it better.**

Rigor without bureaucracy · Autonomy without irresponsibility · Excellence without perfection

[Get started](#get-started) · [Stable release v0.9.0](https://github.com/icaceresc/ai-work-system/releases/tag/v0.9.0) · [Documentation](#documentation)

[<img src="assets/flags/gb.svg" alt="English" width="100">](README.md) · [<img src="assets/flags/py.svg" alt="Español" width="100">](README.es.md) · [<img src="assets/flags/de.svg" alt="Deutsch" width="100">](README.de.md) · [<img src="assets/flags/jp.svg" alt="日本語" width="100">](README.ja.md)

## How it works

**Human** sets the goal and boundaries, makes important decisions and accepts the result.

**AIWS Orchestration** helps shape and coordinate the work, checks the evidence, and can work directly or delegate. **AIWS Worker** guides an agent carrying out a bounded task and reporting its results; a Human can also work directly with a Worker. **Skills** give agents methods for specific kinds of work. Optional **DLC** are external Skills a Human or Orchestration can select for one mission; they stay outside the canonical package and add no authority. Orca is optional.

![Architecture: the Human directs Orchestration or a Worker; canonical Skills and optional DLC provide methods to both, and the optional Environment Adapter provides context to the Worker.](assets/aiws-architecture.svg)


## Mission flow

One agent may coordinate and work directly or delegate bounded tasks. A Human can also work directly with a Worker.

![Mission flow: two routes start from the Human. Direct: a Worker executes the task and returns result and evidence. Coordinated: Orchestration plans, works or may delegate to a Worker, and verifies evidence. Both end at a Human Gate.](assets/mission-flow.svg)


## Areas of expertise

A.I.W.S. 0.9 has two complementary triads:

| Data | IT |
| --- | --- |
| Data Engineering: reliable data pipelines | [Development](skills/aiws-development/SKILL.md) (`aiws-development`): building and reviewing software |
| Data Analysis: understanding and communicating data | [Infrastructure](skills/aiws-infrastructure/SKILL.md) (`aiws-infrastructure`): systems, operations and reliability |
| Data Science: statistics, experiments and predictive models | [Cybersecurity](skills/aiws-cybersecurity/SKILL.md) (`aiws-cybersecurity`): defensive security and validation |

Other specialties cover data dictionaries, presentation design and skill engineering. Orchestration is also a Skill; Worker instructions are separate. Behavioral and outcome comparisons remain untested; engineering checks do not establish behavioral superiority.

## Get started

The adopted release is **[v0.9.0](https://github.com/icaceresc/ai-work-system/releases/tag/v0.9.0)**. You need Git, Python 3.9 or newer, access to this private repository and a configured compatible agent.

1. Get the stable version: `git clone --branch v0.9.0 https://github.com/icaceresc/ai-work-system.git`
2. Open the cloned repository with your agent and ask it to install A.I.W.S. following [the v0.9.0 installation guide](https://github.com/icaceresc/ai-work-system/blob/v0.9.0/INSTALL.md).
3. Review its plan and follow the guide to install and verify. ChatGPT requires a manual upload; actual availability depends on the agent and its capabilities.

Cloning alone does not install AIWS. Review the migration guidance before updating an existing installation.

## Documentation

[Orchestration](skills/aiws-orchestration/SKILL.md) · [Skills](skills/) · [AIWS Worker](worker/aiws-worker.md) · [Environment Adapter example](worker/environment_adapter.example.md) · [Distributions](distribution/README.md) · [Mission history and limits](project/plans/aiws-090-human-driven-evolution.md) · [MIT License](LICENSE)

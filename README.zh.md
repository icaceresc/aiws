<p align="center">
  <a href="README.md"><img src="docs/flags/gb.svg" width="20" height="15" alt=""></a>&nbsp;<a href="README.md">English</a> &nbsp;·&nbsp;
  <a href="README.es.md"><img src="docs/flags/py.svg" width="20" height="15" alt=""></a>&nbsp;<a href="README.es.md">Español</a> &nbsp;·&nbsp;
  <a href="README.de.md"><img src="docs/flags/de.svg" width="20" height="15" alt=""></a>&nbsp;<a href="README.de.md">Deutsch</a> &nbsp;·&nbsp;
  <a href="README.ja.md"><img src="docs/flags/jp.svg" width="20" height="15" alt=""></a>&nbsp;<a href="README.ja.md">日本語</a> &nbsp;·&nbsp;
  <a href="README.zh.md"><img src="docs/flags/cn.svg" width="20" height="15" alt=""></a>&nbsp;<a href="README.zh.md"><b>中文</b></a> &nbsp;·&nbsp;
  <a href="README.ru.md"><img src="docs/flags/ru.svg" width="20" height="15" alt=""></a>&nbsp;<a href="README.ru.md">Русский</a>
</p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/hero-dark.svg">
    <img src="docs/hero-light.svg" alt="AIE-WS 0.9.500，AIE Work System：Human Driven、AI Powered、Evidence Verified" width="100%">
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

AIE-WS 是 AIE（AIE = Analytics, Intelligence and Engineering）的第一款产品：一种与 AI 智能体协作的工作方式，
能产出可靠、可验证的结果。目标由你设定，决定权在你手中；智能体完成范围明确的工作，并用证据证明。
它以指令、Skills 和几个小型钩子的形式，安装到你已在使用的智能体中（Claude Code、Codex、Antigravity）。
它不是新的应用或服务。在命令和文件名中写作 `aiews`；仓库名为 `aie-ws`。

**一分钟了解：**

- **由你决定。** 没有你的 GO，任何重要的事都不会发生，结果也由你验收。
- **智能体在范围明确的任务中工作。** 每个任务都有一份书面契约：目标、限制、检查。
- **要证据，不要承诺。** 每个结果都附带测试、差异和你可以核查的报告。

## 谁做什么

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/hierarchy-dark.svg">
    <img src="docs/hierarchy-light.svg" alt="四个层级：Human（CEO，负责决策并承担责任）、Strategic Companion（编写 Job Packet 且从不执行的 Orca 机器人）、每个任务一个 Project Orchestrator，以及 Workers。附带证据的报告向上回流。" width="680">
  </picture>
</p>

| 角色 | 做什么 | 绝不做什么 |
|---|---|---|
| **Human** | CEO。设定目标、做决定、给出 GO 并验收结果。承担责任。 | — |
| **Strategic Companion** | 由你配置的 Orca 机器人。与你一起把想法打磨成熟，编写 **Job Packet**（任务的契约），每个决定都用按钮向你确认，在你 GO 之后启动一个 Orchestrator，对照证据审阅其报告并告诉你结果。 | 执行工作。 |
| **Project Orchestrator** | 每个任务一个。编写计划，为每项任务挑选合适的 Worker，监督并验证证据。在每个关卡都询问 Companion。 | 扩大范围。直接与你对话。 |
| **Workers** | Claude Code、Codex 或 Antigravity。完成一项范围明确的任务，在本地检查，并附证据汇报。 | 自己验收自己的工作。 |

**Head of Engineering，在 Orca 中用你自己的名字。** 主 bot 担任 Head of Engineering 角色，使用 AIEWS 的 Strategic Companion 配置。Orca 中显示的是你选择的名字，例如 Punky：就是你在 `install --orca-bot <name>` 中指定的 bot，而不是新的设置项。名字、个性和设置由你决定；AIE-WS 提供的是角色，而不是身份。更广的层级（专业负责人）仍是 Human 尚未作出的决定，不属于这个版本。

## 一个任务如何运行

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/mission-loop-dark.svg">
    <img src="docs/mission-loop-light.svg" alt="四步循环：1 Job Packet、2 GO、3 Orchestration、4 Report；然后下一个任务再从 1 开始。" width="680">
  </picture>
</p>

1. **Job Packet。** 你和 Companion 把想法变成契约：目标、范围、可以和不可以改动的内容、检查，
   以及哪些决定仍由你来做。
2. **GO。** 由你决定。在此之前什么都不会运行。
3. **Orchestration。** Orchestrator 把计划记录在仓库中，启动 Workers，验证它们的证据，
   并把每一个重要决定作为问题重新交还给上层。
4. **Report。** 证据向上流动：Workers → Orchestrator → Companion → 你。你可以验收，或者
   调整方向，下一个任务从新的 Job Packet 开始。

## Software Garden

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/software-garden-dark.svg">
    <img src="docs/software-garden-light.svg" alt="Orca 是官方的家和主要渠道；智能体 Claude Code、Codex 和 Antigravity 没有 Orca 也能工作。在它们之下是可移植的 AIE-WS Core：Project Persistence、Agent Memory、Evidence Loop、Orchestration、Smart Routing 和十个 Skills。" width="680">
  </picture>
</p>

Software Garden 是在每一次会话、每一个智能体之下生长的一切。每个智能体用的都是同一个 Core，
它不依赖 Orca、模型或提供商。

| 组成部分 | 它为你做什么 |
|---|---|
| **Project Persistence** | 每个仓库把上下文和进行中的计划保存在 `project/` 中。任何智能体的新会话一开始就知道已经决定了什么、接下来做什么。 |
| **Agent Memory** *(实验性)* | 每台电脑一个本地存储。智能体在会话开始时回忆项目的经验，在真实工作之后保存新的经验，并保持存储整洁。一切都有记录且可撤销；只有你能永久删除。 |
| **Evidence Loop** | 一个验证器，在独立进程中运行受信任的测试，并拒绝任何让已记录缺陷重新出现的改动，即使智能体改过测试也一样。 |
| **Orchestration** | 把想法变成范围明确的任务：计划、委派、验证。由 Companion 和 Orchestrator 使用。 |
| **Smart Routing** | 一张持续维护的表，为每类任务建议智能体、模型、effort 和会话。这是一种启发式，而不是经过测量的最优解。 |
| **Worker Core** | 所有智能体共同遵守的规则：检查、实现、核对、汇报，并在不属于它们的决定面前停下。 |
| **Ten Skills** | 专业经验，在任务需要时加载（见下文）。 |

| Skill | 用途 |
|---|---|
| [aiews-orchestration](skills/aiews-orchestration/SKILL.md) | 把想法变成范围明确、经过验证的任务 |
| [aiews-development](skills/aiews-development/SKILL.md) | 构建、调试、审查和测试软件 |
| [aiews-infrastructure](skills/aiews-infrastructure/SKILL.md) | 运维、部署与可靠性 |
| [aiews-cybersecurity](skills/aiews-cybersecurity/SKILL.md) | 防御性安全：威胁建模、访问审查、加固 |
| [data-analysis](skills/data-analysis/SKILL.md) | 指标、仪表盘与 BI |
| [data-dictionary](skills/data-dictionary/SKILL.md) | 源数据的含义：粒度、时间、血缘 |
| [data-engineering](skills/data-engineering/SKILL.md) | 管道、数据模型与数据质量 |
| [data-science](skills/data-science/SKILL.md) | 实验、统计推断与预测模型 |
| [presentation-design](skills/presentation-design/SKILL.md) | 基于证据的演示文稿 |
| [skill-engineering](skills/skill-engineering/SKILL.md) | 创建和维护 Skills |

## 以 Orca 为家

[Orca](https://github.com/stablyai/orca) 是 AIE-WS 官方的家和主要渠道。Orca 启动各个智能体 CLI，
每个智能体都会加载安装器放置好的 AIE-WS 插件和 Worker Core，因此每个 Orca 机器人、编排器和
worker 无需任何 Orca 专用代码就能获得 AIE-WS。Companion 用 Orca 机器人条目来处理你的决定，
用 Orca worker 来执行任务。

Core 保持可移植：没有 Orca，同样的智能体仍以同样的方式工作，任何智能体都可以在你所用的渠道中
担任 Companion 或 Orchestrator 的角色。

指南：[Orca](deployment/orca/README.md) · [Companion 配置](deployment/orca/companion/README.md) ·
[Job Packet 模板](deployment/orca/companion/job-packet-template.md) · [Smart Routing](deployment/orca/smart-routing.md) ·
[Orchestrator 循环](skills/aiews-orchestration/references/orca-loop.md)

## 支持的智能体

以下是 0.9.202 在真实会话中确认可用的情况（0.9.300 保留这些能力，并重命名了插件）：

| 智能体 | Worker Core 与 Skills | Project Persistence | Agent Memory |
|---|---|---|---|
| Claude Code | 是 | 自动 | 自动 |
| Codex（也包括 Orca 管理的账号） | 是 | 用 `/hooks` 信任钩子后自动（每次改变插件文件的更新后需再次信任） | `/hooks` 之后自动 |
| Antigravity | 是 | 自动 | 自动（由于沙箱，保存通过一个小队列进行） |

## 一个工作日

1. 你对 Claude Code 说：*"Make the test suite pass. Don't commit."*
2. 它从 `project/` 读取进行中的计划和本项目的记忆，修复代码，运行测试并汇报。
3. 结束之前，它会保存下一次会话否则要重新摸索的内容：
   `[aa7f238a] Shop conventions: the DSN comes from SHOP_DB_DSN, money in Decimal cents, UTC timestamps`。
4. 第二天，Orca 中的一个 Codex 会话接到退款任务。它找到这条记忆，以及另一个智能体记录的一条待定
   业务规则，并向你询问，而不是自己编造缺失的细节。
5. 有人重命名了 `SHOP_DB_DSN` 之后，下一个智能体发现这条记忆已经和代码不一致。
   它替换这条记忆，合并一条重复项，并在报告中说明。
6. 如果之后的改动让已记录的缺陷重新出现，Evidence Loop 会拒绝它，即使测试也被一起改过。

步骤 1–5 来自 0.9.202 验证中的真实会话（[报告](evals/aiews-09202-13/REPORT.md)）；步骤 6 由验证器自带的
测试套件和一次发布检查来确认。

## 0.9.500 新内容：看得见在运行的控制

0.9.400 让控制自己起作用；0.9.500 证明它们在运行，并让它们判断正确。

- **真正的 Codex 信任。** `verify` 检查 Codex 信任过的内容：在改变插件文件的更新之后，它会提示每个 Codex home 都需要 `/hooks`，而不是给出错误的 PASS。
- **守卫的存活信号。** 命令 `aiews-guard-canary` 证明守卫在某个通道上运行；已在 Claude Code、Codex 和 Antigravity 中实时看到。
- **更公正的报告检查。** 报告正文里的十六进制数字不再导致错误的 FAIL：内容哈希通过，正文称为提交的未知 ID 给出 REVIEW，声明的提交（`--commits`）、push、PR 和测试若不属实仍然 FAIL；只在远端的分支按精确 ref 读取。
- **回归测试集。** 已经遇到过的失败作为测试，针对 0.9.400 和候选版本运行。
- **收尾检查。** 已打标签的发布仍写着候选版本时，`aiews_continuity.py check` 会失败；`plan` 把旧的 OpenCode 残留列为可选清理。
- **本地事件记录。** 控制做过的事（拒绝、金丝雀、判定、会话开始）以封闭的元数据写入 `~/.aiews/events/`，不含内容、命令或值。
- **评审说明模板。** 独立评审从同一个模板开始：只读、精确的 SHA、先做报告检查。

详情与测量：[发布说明](distribution/RELEASE-0.9.500.md)。

## 0.9.400 新内容：自己起作用的控制

从强有力的指南，到真正起作用的传感器；你的工作方式不变。

- **安全防护。** 列出环境变量、关闭沙箱、跳过 Git 钩子或按名称结束进程的命令，会在运行前被拒绝，适用于 Claude Code、Codex 和 Antigravity。通过其他途径打印出的凭据会在回合结束时报告。
- **每个任务的成本。** `tools/token_meter.py` 从智能体自己的记录中按会话和按 Orca 任务统计 token，并给出基线。
- **实时 Evidence Loop。** 已变成控制的错误，现在会阻止把它带回来的提交（pre-commit 关卡），并在回合结束时提醒，而不只在 CI 中。
- **经过核验的报告。** `aiews_report.py check` 在任何人阅读报告之前，用 Git 和 GitHub 核对 Worker 声明的内容（文件、提交、push、PR、检查）。
- **更轻的会话。** 会话开始时的文本更少；只有 Orca 能修的问题已写成请求（[orca-requests.md](deployment/orca/orca-requests.md)）。

详情与测量：[发布说明](distribution/RELEASE-0.9.400.md)。

## 安装：告诉你的智能体

1. **获取访问权限。** 仓库是私有的：请申请 `icaceresc/aie-ws` 的访问权限，然后克隆它：

   ```text
   git clone https://github.com/icaceresc/aie-ws.git
   ```

2. **在该文件夹中打开你的智能体**（Claude Code、Codex 或 Antigravity），然后说：*“安装 AIEWS”*。
3. **其余的它来完成。** 它只会询问必须确认的事（例如，哪个 Orca bot 成为你的 Strategic Companion），然后安装、验证，并给你一份只有你能做的事项的简短清单（例如在 Codex 中信任钩子）。智能体遵循的说明：[INSTALL.md](INSTALL.md)。

## 安装

你需要 Git、Python 3.9 或更高版本（Evidence Loop 需要 3.13），以及至少一个已登录的受支持智能体。
仓库是私有的，所以你需要有访问权限。

```text
git clone --branch v0.9.500 https://github.com/icaceresc/aie-ws.git
cd aie-ws
python -B deployment/setup/aiews_setup.py plan
python -B tools/retain_previous_plugins.py -- python -B deployment/setup/aiews_setup.py install --orca-bot none
```

`plan` 不会改动任何东西，只列出它将为每个智能体安装什么。`install` 会为检测到的每个智能体备份、应用并验证（Codex 在每个 Codex home 中都会这样做：系统的和 Orca 的），
每次应用都打印一个回滚 ID，最后列出只有你能做的事。
之后请启动新的智能体会话。在 Codex 中，输入 `/hooks` 并信任 `aiews-continuity` 钩子，
你使用的每个 Codex home 都要这样做；每次 AIEWS 更新改变该插件的文件之后还要再做一次（这次更新就是）。你也可以直接让智能体来做：
*"Install AIEWS following INSTALL.md"*。详情：[INSTALL.md](INSTALL.md)。把命令中的 `none` 换成你的 Orca bot 名字，它就会成为你的 Head of Engineering。

接入一个仓库：`python -B deployment/setup/aiews_setup.py init --repo <path>`。

## 更新

在你现有的克隆中操作（较旧的克隆可能叫 `ai-work-system`；GitHub 会重定向旧名称）：

```text
git fetch --tags
git checkout v0.9.500
python -B deployment/setup/aiews_setup.py plan
# the wrapper keeps open Codex sessions working (it only runs the command if none is open); see INSTALL.md
python -B tools/retain_previous_plugins.py -- python -B deployment/setup/aiews_setup.py install --orca-bot none
```

从 0.9.203 起，`apply` 会把你的 Agent Memory 一次性复制到新的 home，并停用旧插件。
对于 Codex：用 `/hooks` 信任改名后的钩子，然后再次运行 `apply --agents codex --yes`，
以停用 0.9.203 的 Codex 插件。使用 Orca 时有两个 Codex home（系统的和 Orca 的）；
确切顺序见 [INSTALL.md](INSTALL.md#what-install-does-manual-fallback)。然后重启旧会话，并运行
`python -B deployment/continuity/aiews-continuity/hooks/aiews_memory.py migrate --merge`。

## 恢复与回滚

- **暂停 Agent Memory**：`python -B deployment/continuity/aiews-continuity/hooks/aiews_memory.py disable`（`enable` 可撤销）。
- **撤销一次记忆改动**：先运行 `aiews_memory.py history`，再 `restore <id>`，或者 `import`
  `~/.aiews/memory/backups/` 中的某个自动快照。
- **迁移到另一台电脑**：`aiews_memory.py export --out <file>`，然后在那边 `import <file>`。
- **撤销一次安装**：`python -B deployment/setup/aiews_setup.py rollback`（每次 apply 一次）。
- **回到 0.9.203**：对每一次 apply，按相反顺序、逐一执行 `python -B deployment/setup/aiews_setup.py rollback --backup <id>`，全部执行（Orca home 那次 apply 的回滚要使用相同的 `CODEX_HOME`），然后 `verify`。Setup 会拒绝乱序的回滚，并打印 `NEXT`，给出下一个备份及其 `CODEX_HOME`。从 v0.9.203 的检出重新安装**不会**还原 0.9.300：该安装器只管理 `aiws-local`，因此两套插件会同时保持启用。`~/.aiws` 中的 0.9.203 存储没有被动过；要把 0.9.300 下写入的记忆带回去，先运行 `aiews_memory.py export --out <file>`，再运行 `import --merge <file>`（绝不要用单纯的 `import`，它会替换整个存储）。是否删除 `~/.aiws` 由你决定。

更多内容见[发布说明](distribution/RELEASE-0.9.500.md)和 [deployment/continuity](deployment/continuity/README.md)。

## 我们的工作方式

> **Make it exist. Make it work. Make it better.**
>
> **Rigor, sin burocracia** · **Excelencia, sin perfección** · **Autonomía, sin irresponsabilidad**
>
> *严谨，而不官僚 · 卓越，而不苛求完美 · 自主，而不推卸责任*

## 局限

- **防护是启发式的，不是沙箱。** 它拦住已知命令及其常见变体，拦不住刻意编写的脚本；把凭据移出智能体的环境是 Orca 的事（请求 ORCA-1）。在 Windows 上每个 shell 命令约多花 200 毫秒。
- **实时验证并不完整。** 守卫的金丝雀已在 Claude Code、Antigravity 和 Codex（隔离的 home）中实时看到；0.9.500 的收尾检查和事件记录由测试证明，尚未在每个智能体的实时会话中验证。
- **Agent Memory 是实验性的。** 智能体是否保存、把经验拆得多细，以及是否使用某条记忆，都取决于模型。
  错误的 forget 会被记录且可撤销，但在有人 restore 之前，那条记忆会被隐藏。
  记忆不会在电脑之间同步：请用 export 和 import。按项目划分的范围是针对单个用户的约定，
  不是安全边界。
- **Smart Routing 是一种启发式。** 没有经过测量的最优性或节省。
- **Codex 需要在你使用的每个 Codex home 中用 `/hooks` 授予信任**，每次 AIEWS 更新改变 `aiews-continuity` 插件的文件之后
  需要再次信任（0.9.500 就是这样的更新；0.9.300 重命名了钩子）。
- **只在 Windows 11 上实际运行过。** macOS 和 Linux 的智能体会话没有。
- Orca 的细节是在 Orca 1.4.265 上验证的，可能随它变化。不承诺结果正确、完全自主或经过测量的节省：
  智能体仍然可能出错；AIE-WS 让它们的工作范围明确、可见、可验证。

## 仓库内部

[Orchestration](skills/aiews-orchestration/SKILL.md) · [Worker Core](worker/aiews-worker.md) · [Skills](skills/) · [Orca](deployment/orca/README.md) ·
[Project Persistence 与 Agent Memory](deployment/continuity/README.md) · [Evidence Loop](deployment/evidence-loop/README.md) ·
[分发包](distribution/README.md) · [安装手册](INSTALL.md) · [发布说明](distribution/RELEASE-0.9.500.md)

## 致谢与许可

- AIE-WS：[MIT License](LICENSE)。到 0.9.203 为止，仓库和插件名为
  `ai-work-system`；0.9.300 对它们重命名（见[发布说明](distribution/RELEASE-0.9.300.md)）。
- 国旗图标：[lipis/flag-icons](https://github.com/lipis/flag-icons)，[MIT License](docs/flags/LICENSE)。
- Project Persistence 借鉴了 [Planning with Files](https://github.com/OthmanAdi/planning-with-files)（MIT）的思路；见 [deployment/continuity](deployment/continuity/README.md#provenance)。
- Agent Memory 的灵感来自 [Engram](https://github.com/Gentleman-Programming/engram)（MIT，基于 SQLite + FTS5 的 AI 编程智能体持久记忆）。仅为灵感来源：AIEWS 不依赖 Engram，也不包含其代码。

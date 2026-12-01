<p align="center">
  <a href="README.md"><img src="docs/flags/gb.svg" width="20" height="15" alt=""></a>&nbsp;<a href="README.md">English</a> &nbsp;·&nbsp;
  <a href="README.es.md"><img src="docs/flags/py.svg" width="20" height="15" alt=""></a>&nbsp;<a href="README.es.md">Español</a> &nbsp;·&nbsp;
  <a href="README.de.md"><img src="docs/flags/de.svg" width="20" height="15" alt=""></a>&nbsp;<a href="README.de.md">Deutsch</a><br>
  <a href="README.ja.md"><img src="docs/flags/jp.svg" width="20" height="15" alt=""></a>&nbsp;<a href="README.ja.md">日本語</a> &nbsp;·&nbsp;
  <a href="README.zh.md"><img src="docs/flags/cn.svg" width="20" height="15" alt=""></a>&nbsp;<a href="README.zh.md"><b>中文</b></a> &nbsp;·&nbsp;
  <a href="README.ru.md"><img src="docs/flags/ru.svg" width="20" height="15" alt=""></a>&nbsp;<a href="README.ru.md">Русский</a>
</p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: light)" srcset="docs/hero-light.svg">
    <source media="(prefers-color-scheme: dark)" srcset="docs/hero-dark.svg">
    <img src="docs/hero-dark.svg" alt="AIWS 0.9.501，AI Work System：Human Driven, AI Powered, Evidence Verified。一个七盏指示灯都亮着的控制面板。" width="100%">
  </picture>
</p>

<p align="center">
  <img alt="版本 0.9.501" src="https://img.shields.io/badge/version-0.9.501-AC009B?style=flat-square">
  <img alt="智能体：Claude Code、Codex、Antigravity" src="https://img.shields.io/badge/agents-Claude%20Code%20%C2%B7%20Codex%20%C2%B7%20Antigravity-6B4A78?style=flat-square">
  <img alt="主场：Orca" src="https://img.shields.io/badge/home-Orca-CF02C0?style=flat-square">
  <img alt="已在 Windows 11 上测试" src="https://img.shields.io/badge/tested-Windows%2011-0078D4?style=flat-square">
  <img alt="MIT 许可" src="https://img.shields.io/badge/license-MIT-lightgrey?style=flat-square">
</p>

# AIWS — AI Work System

## 它解决的问题

AI 智能体写代码很快，但它们没有证据就说“完成了”，会偏离范围，而且在会话之间什么都记不住。

AI Work System (AIWS) 让你成为一支 AI 工程团队的 CEO：每个任务都有书面契约，每个结果都带着证据回来。

它的控制像带指示灯的警报器：它们不只是存在，还会让你看到它们是开着的。

AIWS 不是一个新应用。它安装在你已经在用的智能体里：Claude Code、Codex 和 Antigravity。它加入指令、Skills 和几个小钩子。在命令中写作 `aiews`。它是 AIE 的第一个产品（AIE = Analytics, Intelligence and Engineering）。

原名 AIEWS（0.9.300–0.9.500）：数据文件夹 `~/.aiews`、插件 ID `aiews` 和 `aiews-continuity` 以及 Skill 名称保持该拼写不变，因此现有安装可原地更新。

## 你的 AI 工程团队

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: light)" srcset="docs/hierarchy-light.svg">
    <source media="(prefers-color-scheme: dark)" srcset="docs/hierarchy-dark.svg">
    <img src="docs/hierarchy-dark.svg" alt="四个层级：Human（CEO）、Head of Engineering（Strategic Companion 配置，你在 Orca 中的别名）、每个任务一个 Project Orchestrator，以及运行在 Claude Code、Codex 或 Antigravity 上的 Workers。Job Packet 和 GO 向下传递；证据和报告向上传递。" width="600">
  </picture>
</p>

- 👤 **Human** — CEO。设定目标，给出 GO，验收结果。
- 🧭 **Head of Engineering** — 你在 Orca（AIWS 的官方主场）里的主机器人。和你一起完善想法，编写 **Job Packet**，在你给出 GO 后启动一个 Orchestrator，并对照证据审查它的报告。<br>
  ⛔ *从不做：* 执行工作。
- 🗺️ **Project Orchestrator** — 每个任务一个。编写计划，用 **Smart Routing** 选择每个 Worker，核实证据。<br>
  ⛔ *从不做：* 扩大范围。
- 🛠️ **Workers** — 完成一个有边界的任务，在本地检查，并附上证据报告。<br>
  ⛔ *从不做：* 验收自己的工作。

- **Head of Engineering** 是一个角色，不是一个程序。你为它选择一个 Orca 机器人（`install --orca-bot <name>`）。机器人保留你给它起的名字，例如 Punky。AIWS 把这个角色安装为它的 *Strategic Companion* 配置。
- **Job Packet**：任务的契约：目标、范围、可以改和不可以改的内容、检查、停止条件，以及仍由你做的决定（[模板](deployment/orca/companion/job-packet-template.md)）。
- **Smart Routing**：一张持续维护的表，为每类任务建议智能体、模型和投入程度，并且总是把独立审查交给另一个智能体家族（[表](deployment/orca/smart-routing.md)）。这是经验法则，不是测量出的最优解。
- **三个智能体**：Claude Code、Codex 和 Antigravity。OpenCode 已在 0.9.400 中移除；`plan` 把它的残留列为可选清理，且不做任何更改。

## 带指示灯的警报器：证明自己在工作的传感器

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: light)" srcset="docs/controls-light.svg">
    <source media="(prefers-color-scheme: dark)" srcset="docs/controls-dark.svg">
    <img src="docs/controls-dark.svg" alt="一个有七块亮着的面板的控制台：守卫、Evidence Loop、报告检查、令牌计量器、连续性与记忆、事件记录 v1 和回归集，每块都附有它在运行的证明。" width="600">
  </picture>
</p>

每个控制不只是存在。它会让你看到它是开着的。

- 🛡️ **守卫** — 在 shell 命令运行之前，拒绝列出环境变量、关闭沙箱、跳过 Git 钩子或按名称结束进程。<br>
  💡 *指示灯：* 只有守卫在运行时，`aiews-guard-canary` 才会得到回应。已在全部三个智能体上实时看到。
- 🔁 **Evidence Loop** — 在单独的进程中运行受信任的测试，以及为已修复缺陷登记的控制。只要它运行，即使智能体改了测试，回来的已覆盖缺陷也会被发现。<br>
  💡 *指示灯：* 判定：PASS、REVIEW 或 FAIL。在登记了控制的仓库中，FAIL 会在回合结束时警告智能体（较慢的检查会在之后的回合报告）；可选的 pre-commit 关卡会拒绝 FAIL 的提交（REVIEW 放行：由你在集成时决定）。
- 🧾 **报告检查** — `aiews_report.py check` 把 Worker 声明的内容（文件、提交、推送、PR）与 Git 和 GitHub 对比，并运行 Orchestrator 提供的测试命令。<br>
  💡 *指示灯：* 在任何人阅读报告之前给出判定：PASS、REVIEW 或 FAIL。
- 🔢 **令牌计量器** — `tools/token_meter.py` 根据智能体自己的会话记录，按会话和按 Orca 任务统计令牌。<br>
  💡 *指示灯：* 在它能读取的会话中，每个 Orca 任务一行（没有任务 id 的会话按会话一行）。Antigravity 单独报告为 UNKNOWN，绝不显示为零。
- 🧠 **连续性与记忆** — 计划保存在磁盘上的 `project/` 中，经验保存在 Agent Memory 中。在 AIWS 钩子运行的地方（在 Codex 中只有执行 `/hooks` 之后），任何智能体的新会话一开始就拿到当前计划和项目的记忆；超出启动预算的计划会被替换为一条带路径的警告。<br>
  💡 *指示灯：* 每个回合结束时，如果计划和上下文不一致，钩子会警告智能体；此外，带本地标签的发布仍写着候选版本时，`aiews_continuity.py check` 会失败（先运行 `git fetch --tags`）。
- 📼 **事件记录 v1** — 黑匣子。每个事件一行：拒绝、金丝雀、判定和会话开始。不含内容、命令、值或路径。<br>
  💡 *指示灯：* `~/.aiews/events/` 中的那些行。
- 🧪 **回归集** — 来自已遇到失败的 15 个测试用例：11 个回归和 4 个针对原本就正确的行为的对照（`evals/aiews-09500/regressions/run.py`）。<br>
  💡 *指示灯：* 在 0.9.500 上 15 个全部通过；在 0.9.400 上只有 4 个对照通过。

## 一个任务，从头到尾

```mermaid
flowchart TD
    A["💡 想法"] --> B["📝 Job Packet<br/>你 + Head of Engineering"]
    B --> C(["✅ GO<br/>你的决定"])
    C --> D["🗺️ project/ 中的计划<br/>Project Orchestrator"]
    D --> E["🧭 Smart Routing<br/>选择智能体、模型、投入"]
    E --> F["🛠️ Workers<br/>每人一个有边界的任务 · 守卫开启"]
    F --> G["🔍 证据<br/>测试 · Evidence Loop · 报告检查"]
    G --> H["👀 独立审查<br/>另一个智能体家族"]
    H --> I(["🏁 你验收<br/>或调整方向"])
```

1. **Job Packet。** 你和 Head of Engineering 把一个想法变成契约。
2. **GO。** 由你决定。在此之前什么都不会运行。
3. **计划。** Orchestrator 把计划记录在 `project/plans/` 中，这样任何智能体的另一个会话都能从那里接着做。
4. **分派与工作。** Smart Routing 为每个任务选择合适的 Worker；在 AIWS 钩子运行的地方，守卫检查每一条 shell 命令。
5. **证据。** 测试和 Evidence Loop 检查代码；报告检查把 Worker 的说法与 Git 和 GitHub 对比。
6. **审查。** 另一个家族的智能体以只读方式审查确切的提交（[审查者简报](deployment/orca/companion/reviewer-brief-template.md)）。
7. **你来决定。** 你验收或调整方向。Job Packet 保留给你的事项会以问题的形式回到你这里；其他决定按 Job Packet 授予的权限进行。

## 安装、更新、回滚

**一步安装。** 克隆仓库（它是私有的：请申请 `icaceresc/aiws` 的访问权限），在该文件夹中打开 Claude Code、Codex 或Antigravity，然后说：*“Install AIWS”*。智能体会按照 [INSTALL.md](INSTALL.md) 操作：只问必须问的（例如哪个 Orca机器人成为你的 Head of Engineering），安装、验证，并把只有你能做的步骤交给你。

你需要 Git、Python 3.9 或更高版本（Evidence Loop 需要 3.13），以及至少一个已登录的这三个智能体之一。

<details>
<summary>手动</summary>

```text
git clone --branch v0.9.501 https://github.com/icaceresc/aiws.git
cd aiws
python -B deployment/setup/aiews_setup.py plan
python -B tools/retain_previous_plugins.py -- python -B deployment/setup/aiews_setup.py install --orca-bot none
```

`plan` 不做任何更改。`install` 为每个检测到的智能体备份、应用并验证（Codex 会在每个 Codex 主目录中进行，包括系统的和 Orca 的），最后列出只有你能做的事。把 `none` 换成你的 Orca 机器人的名字，让它成为你的 Head of Engineering。接入一个仓库：`python -B deployment/setup/aiews_setup.py init --repo <path>`。
</details>

**Codex：每次更新后执行 `/hooks`。**

1. 在 Codex 中输入 `/hooks`。
2. 信任 `aiews-continuity` 的钩子。
3. 在你使用的每个 Codex 主目录中重复（系统的和 Orca 的）。
4. 重启已打开的智能体会话。

每次更新改动了插件文件后都要再做一次（0.9.501 就改动了）。在此之前，守卫不会在 Codex 中运行，`verify` 会把 `trust:codex` 显示为 MANUAL。

**更新**（在你的克隆中）。把 `none` 换成你的 Orca 机器人的名字，这样它的 Head of Engineering 配置也会更新；只有在没有 Orca 或没有选定机器人时才用 `none`：

```text
git fetch --tags
git checkout v0.9.501
python -B tools/retain_previous_plugins.py -- python -B deployment/setup/aiews_setup.py install --orca-bot none
```

**回滚。** `install` 最后会打印撤销它的命令（`To undo this install`），需要时附带 Codex 主目录：运行这些命令。要回到 0.9.400，对升级中的每次 apply 按相反顺序运行 `rollback --backup <id>`，每次都使用 `install` 为它打印的 `CODEX_HOME`，然后在 `v0.9.400` 的检出中运行 `verify`。

<details>
<summary>Agent Memory：暂停、撤销、迁移</summary>

- 暂停：`python -B deployment/continuity/aiews-continuity/hooks/aiews_memory.py disable`（`enable` 撤销它）。下面的命令使用相同的前缀。
- 找回被遗忘或被 merge 吸收的记忆：`history`，然后 `restore <id>`（merge 对保留记忆所做的更改仍然保留）。导入 `~/.aiews/memory/backups/` 中的自动快照会替换整个存储。
- 迁移到另一台电脑：`export --out <file>`（它也会写出 `<file>.json`），复制这两个文件，然后在那台电脑上运行 `import --merge <file>`。不带 `--merge` 时，`import` 会（先保存一份副本后）替换存储。

更多内容见 [deployment/continuity](deployment/continuity/README.md)。
</details>

## 0.9.501 新内容：重回 AI Work System，最新的 Smart Routing

基于 0.9.500 的小型补丁发布；各项控制保持不变。

- **AI Work System (AIWS)。** 产品恢复原名；标识符和数据文件夹保持不变，因此更新无需迁移。
- **基于真实目录的 Smart Routing。** 路由表遵循已安装的各智能体当前提供的模型（Claude Code、Codex、Antigravity），在智能体有报告时读取 5 小时和每周余量（`orca account list`、`agy -p /usage`），其余标为 UNKNOWN。

详情：[0.9.501 发布说明](distribution/RELEASE-0.9.501.md)。

## 0.9.500 新内容：看得见在运行的控制

0.9.400 让控制开始起作用。0.9.500 让你看到它们在运行。它还消除了错误的判定。

- **真实的 Codex 信任。** `verify` 检查 Codex 实际信任的内容，因此插件被改动后显示 MANUAL，而不是错误的 PASS。
- **守卫金丝雀。** `aiews-guard-canary` 证明守卫在某个通道上运行，与模型无关。
- **更公平的报告检查。** 报告正文中的十六进制数字不再导致错误的 FAIL；只存在于远程的分支按确切的 ref 读取。
- **回归集。** 来自已遇到失败的 15 个测试用例（11 个回归、4 个对照），在 0.9.400 和候选版本上运行。
- **收尾检查。** 带本地标签的发布仍写着候选版本时，`aiews_continuity.py check` 会失败（先运行 `git fetch --tags`）。
- **事件记录 v1。** 位于 `~/.aiews/events/events-v1.jsonl` 的本地黑匣子。
- **审查者简报。** 每次独立审查都从同一个模板开始：只读、确切的 SHA、先做报告检查。

详情和测量：[0.9.500 发布说明](distribution/RELEASE-0.9.500.md)。早期版本：[发布](https://github.com/icaceresc/aiws/releases) 和 [distribution/](distribution/)。

## 坦诚的局限

- **守卫是经验法则，不是沙箱。** 它拦下已知命令及其常见变体，拦不住蓄意的脚本。在 Windows 上，每条 shell 命令大约多花 200 ms。
- **Codex 需要 `/hooks`**，在每个 Codex 主目录中，并且每次更新改动插件文件后都要再做一次。
- **实时检查并不完整。** 金丝雀已在全部三个智能体上实时看到（Codex 是在隔离的主目录中）；收尾检查和事件记录由测试证明，还没有在每个智能体上实时验证。
- **事件记录可能丢失事件**（锁被占用、磁盘错误、缺少 AIWS 主目录）。AIWS 从不读取它，它也从不阻止任何控制。
- **Agent Memory 是实验性的。** 智能体是否保存或使用记忆取决于模型。记忆从不在电脑之间同步。
- **Smart Routing 是经验法则。** 没有测量过的节省。
- **只在 Windows 11 上实践过。** macOS 和 Linux 会话没有。
- 不承诺结果正确或完全自主：智能体仍可能出错。AIWS 让它们的工作有边界、可见、可核实。

## 链接

- **从这里开始：** [INSTALL.md](INSTALL.md) · [0.9.501 发布说明](distribution/RELEASE-0.9.501.md)
- **团队如何工作：** [Worker Core](worker/aiews-worker.md) · [编排](skills/aiews-orchestration/SKILL.md) · [Head of Engineering 配置](deployment/orca/companion/README.md) · [Job Packet 模板](deployment/orca/companion/job-packet-template.md) · [Smart Routing](deployment/orca/smart-routing.md) · [审查者简报](deployment/orca/companion/reviewer-brief-template.md)
- **控制：** [守卫、连续性、记忆和事件记录](deployment/continuity/README.md) · [Evidence Loop](deployment/evidence-loop/README.md) · [回归集](evals/aiews-09500/regressions/README.md) · [令牌计量器](tools/token_meter.py)
- **官方主场 Orca：** [Orca](https://github.com/stablyai/orca) · [Orca 中的 AIWS](deployment/orca/README.md) · [给 Orca 的请求](deployment/orca/orca-requests.md)

<details>
<summary>十个 Skills</summary>

- [aiews-orchestration](skills/aiews-orchestration/SKILL.md) — 把想法变成有边界、经过核实的任务
- [aiews-development](skills/aiews-development/SKILL.md) — 构建、调试、审查和测试软件
- [aiews-infrastructure](skills/aiews-infrastructure/SKILL.md) — 运维、部署和可靠性
- [aiews-cybersecurity](skills/aiews-cybersecurity/SKILL.md) — 防御性安全：威胁建模、访问审查、加固
- [data-analysis](skills/data-analysis/SKILL.md) — 指标、仪表板和 BI
- [data-dictionary](skills/data-dictionary/SKILL.md) — 源数据的含义：粒度、时间、血缘
- [data-engineering](skills/data-engineering/SKILL.md) — 数据管道、数据模型和数据质量
- [data-science](skills/data-science/SKILL.md) — 实验、统计推断和预测模型
- [presentation-design](skills/presentation-design/SKILL.md) — 基于证据构建的演示文稿
- [skill-engineering](skills/skill-engineering/SKILL.md) — 创建和维护 Skills
</details>

> **Make it exist. Make it work. Make it better.**
>
> Rigor, sin burocracia · Excelencia, sin perfección · Autonomía, sin irresponsabilidad
>
> *严谨而不官僚 · 卓越而不求完美 · 自主而不失责任*

**致谢与许可。** AIWS：[MIT 许可](LICENSE)。旗帜图标：[lipis/flag-icons](https://github.com/lipis/flag-icons)（[MIT](docs/flags/LICENSE)）。Project Persistence 借鉴了 [Planning with Files](https://github.com/OthmanAdi/planning-with-files)（MIT）的思路。Agent Memory 受到 [Engram](https://github.com/Gentleman-Programming/engram)（MIT）的启发；AIWS 不依赖它，也不包含它的代码。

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
    <img src="docs/hero-light.svg" alt="AIEWS 0.9.203 The Software Garden：Human、Orchestrator 与 Workers，以及贯穿其中的 Project Persistence、Agent Memory 和 Evidence Loop" width="100%">
  </picture>
</p>

# AIEWS — The AIE Work System

**Human Driven · AI Powered · Evidence Verified**

AIEWS 是一种与 AI 智能体协作的工作方式，不依赖任何特定供应商。由你设定目标并保留决策权；编排智能体把目标拆成
边界清晰的工作；执行智能体（Claude Code、Codex、Antigravity、OpenCode）完成工作并交回证据。它安装在你已经在用的
智能体中：指令、Skills 和少量小型钩子。它不是新的应用或服务。

## 工作原理

```text
Human ──目标、边界、决策──▶ Orchestrator ──边界清晰的 Job Packet──▶ Workers
  ▲                                                                 │
  └────────────── 带证据的结果：测试、差异、报告 ◀──────────────────┘
```

三项能力贯穿每个会话、每个智能体（即 **Software Garden**）：

| | 它为你做什么 |
|---|---|
| **Project Persistence** | 每个仓库在 `project/` 中保存上下文和当前计划。任何智能体的新会话一开始就知道已经决定了什么、下一步做什么。 |
| **Agent Memory** *（实验性）* | 每台电脑一个本地 SQLite 存储。智能体在会话开始时回忆项目经验，在完成实际工作后保存新经验，并自行整理：合并重复项，修正或遗忘过时内容。一切都有记录且可撤销；只有你能永久删除。 |
| **Evidence Loop** | 一个在独立进程中运行可信测试的验证器。即使智能体改动了测试，它也会拒绝让已记录缺陷复现的变更。 |

其下是两大基础：**Orchestration**（规划，选择合适的智能体、模型和投入，验证）和 **Worker Core**（检查、实现、
核对、报告），另有面向开发、基础设施、安全、数据和演示文稿的十个专业 Skills。

## 支持的智能体

在 0.9.202 的真实会话中观察到的情况：

| 智能体 | Worker Core 与 Skills | Project Persistence | Agent Memory |
|---|---|---|---|
| Claude Code | 是 | 自动 | 自动 |
| Codex（含 Orca 托管账户） | 是 | 用 `/hooks` 信任钩子一次后自动 | `/hooks` 之后自动 |
| Antigravity | 是 | 自动 | 自动（因沙箱限制，保存经由一个小队列） |
| OpenCode | 是 | 自动（回合结束的检查在下一回合送达） | 仅命令行 |

[Orca](https://github.com/stablyai/orca) 为可选项：它提供工作区和托管工作者。ChatGPT 可以通过 AIWS 插件使用同样的 Skills，
插件需由你自己在 ChatGPT 中上传。

## 快速开始

你需要 Git、Python 3.9 或更高版本（Evidence Loop 需要 3.13），以及至少一个已登录的上述智能体。该仓库为私有，
需要访问权限。

```text
git clone --branch v0.9.203 https://github.com/icaceresc/ai-work-system.git
cd ai-work-system
python -B deployment/setup/aiws_setup.py plan
python -B deployment/setup/aiws_setup.py apply --yes
python -B deployment/setup/aiws_setup.py verify
```

`plan` 不做任何更改，只列出将为每个智能体安装的内容。`apply` 会先备份并打印回滚 ID。之后请开启智能体的新会话。
在 Codex 中输入一次 `/hooks` 并信任 `aiws-continuity` 的钩子。你也可以直接请智能体：“按照 INSTALL.md 安装
AIEWS”。详情：[INSTALL.md](INSTALL.md)。

接入一个仓库：`python -B deployment/setup/aiws_setup.py init --repo <路径>`。

## 一个工作日的样子

1. 你对 Claude Code 说：“让测试通过。不要提交。”
2. 它读取 `project/` 中的当前计划和本项目的记忆，修复代码，运行测试并汇报。
3. 结束前，它保存下一个会话本来需要重新发现的内容：
   `[aa7f238a] 商店约定：DSN 来自 SHOP_DB_DSN，金额用 Decimal 分，时间戳用 UTC`。
4. 第二天，Orca 中的一个 Codex 会话接到退款任务。它找到这条记忆和另一个智能体记录的待定业务规则，
   并向你提问，而不是编造缺失的细节。
5. 有人把 `SHOP_DB_DSN` 改名后，下一个智能体发现记忆与代码不再一致。它替换该记忆、合并一个重复项，并在报告中说明。
6. 如果之后的变更让已记录的缺陷复现，即使测试也被改动，Evidence Loop 也会拒绝它。

步骤 1–5 来自 0.9.202 验证中的真实会话（[报告](evals/aiews-09202-13/REPORT.md)）；步骤 6 由验证器自身的测试套件和
发布检查确认。

## 我们的工作方式

> **Make it exist. Make it work. Make it better.**
>
> **严谨**，而不官僚 · **卓越**，而不苛求完美 · **自主**，而不失责任

## 局限

- Agent Memory 为**实验性**功能。智能体是否保存、经验拆分得多细、是否使用某条记忆，都取决于模型。智能体可以凭自己的
  判断遗忘记忆；这会被记录且可撤销，但错误的遗忘会让该记忆隐藏，直到有人恢复它。
- 只有在你于所用的每个 Codex 主目录中通过 `/hooks` 信任钩子之后，且钩子文件每次变更后重新信任，Codex 才会运行这些钩子。
- 记忆从不在电脑之间同步：请导出和导入。按项目划分的范围是单个用户的约定，而不是安全边界。
- 不承诺结果正确、完全自主或经过测量的节省。智能体仍会出错；AIEWS 让它们的工作边界清晰、可见、可验证。
  每个验证场景只进行一次真实运行，无统计数据。在 Windows 11 上测试。

## 恢复与回滚

- **暂停 Agent Memory**：`python -B ~/.aiws/channels/claude/aiws-continuity/hooks/aiews_memory.py disable`（`enable` 可恢复）。
- **撤销一次记忆变更**：`aiews_memory.py history`，然后 `restore <id>`，或 `import` `~/.aiws/memory/backups/` 中的自动快照。
- **迁移到另一台电脑**：`aiews_memory.py export --out <文件>`，在新电脑上 `import <文件>`。
- **撤销一次安装**：`python -B deployment/setup/aiws_setup.py rollback`（每次 apply 对应一次）。
- **回到 0.9.202**：`git checkout v0.9.202`，然后 `python -B deployment/setup/aiws_setup.py apply --yes`。你的记忆保留在 `~/.aiws/memory/`。

更多内容见[发布说明](distribution/RELEASE-0.9.203.md)和 [deployment/continuity](deployment/continuity/README.md)。

## 仓库内容

[Orchestration](skills/aiws-orchestration/SKILL.md) · [Worker Core](worker/aiws-worker.md) · [Skills](skills/) ·
[Project Persistence 与 Agent Memory](deployment/continuity/README.md) · [Evidence Loop](deployment/evidence-loop/README.md) ·
[发行版](distribution/README.md)

## 致谢与许可

- AIEWS：[MIT 许可](LICENSE)。其技术标识仍为 `ai-work-system`，现有插件和安装继续可用。
- 旗帜图标：[lipis/flag-icons](https://github.com/lipis/flag-icons)，[MIT 许可](docs/flags/LICENSE)。
- Project Persistence 借鉴了 [Planning with Files](https://github.com/OthmanAdi/planning-with-files)（MIT）的思路；见 [deployment/continuity](deployment/continuity/README.md#provenance)。

# Antigravity channel (global plugins, Worker Core) and project-local Skills

## Global channel (0.9.303, installed by the setup engine)

The setup `install` (run through `tools/retain_previous_plugins.py`; see [INSTALL.md](../../INSTALL.md#antigravity-agy)) installs, when
`agy` is present: the Worker Core as `~/.gemini/config/AGENTS.md`, the plugin `aiews` (ten Skills) and the plugin
`aiews-continuity` (root `hooks.json`: `SessionStart`, `Stop`; Agent Memory shared with Claude Code and Codex) with
`agy plugin install`. Verified on `agy` 1.5.14 and 1.5.15 (Windows): fresh isolated `--root` install, idempotent
rerun and rollback PASS; `verify --live` PASS (the session quoted the Core's A2 gate and listed the ten Skills); a
real session received the Agent Memory block from the hook with no approval step; with `agy` absent the install
skips Antigravity (`UNAVAILABLE`) and still passes for the other agents. Orca starts `--agent antigravity` workers
(verified 2026-11-23 with `gemini-3.8-flash-low`). An earlier `runtimeNotInstalled` could not be reproduced: `agy`
was on the user PATH; a `.old` copy beside `agy.exe` shows a self-update replaced the binary at some point (timing
not known), a possible but unproven cause, so the cause is UNKNOWN; check `agy --version` in a new terminal and retry
(restarting Orca is a suggestion, not verified) before looking further. Orca owns its
agent detection and was not changed.

## Project-local distribution

Antigravity discovers project-local Skills under `.agents/skills/<name>/SKILL.md` by
walking from the current working directory up to the repository root (`.git`), with
higher precedence than `skills.json`/`plugins.json`, global `~/.gemini/config/`, and
built-in customizations. Build and verify the deterministic project-local archive from
this checkout:

```powershell
python -B tools/build_antigravity_distribution.py
python -B tools/test_antigravity_distribution.py
```

The archive `dist/antigravity/aiews.zip` contains only the ten canonical
Skill directories (`aiews-orchestration`, `data-science`,
`data-dictionary`, `presentation-design`, `data-analysis`, `data-engineering`,
`skill-engineering`, `aiews-development`, `aiews-infrastructure`, `aiews-cybersecurity`) and their
`SKILL.md` and any `references/*.md` files under `.agents/skills/`.
It includes no plugin manifest, executable code, hooks, MCP servers, Worker Core or
credentials. The builder refuses to overwrite an existing archive or follow redirected
paths; review and remove any prior `dist/antigravity/aiews.zip` before
rebuilding. Verified locally with Python `3.9.13` (repository CI uses Python `3.13.11`).

## Project-local Skill installation, update and removal

Inspect the archive and the target project's `.agents/skills/` (plus any `.agent/`,
`_agents/`, `_agent/`, `skills.json`, or global `~/.gemini/config/`) before extracting.
If any of the ten Skill IDs already exists, resolve ownership and precedence first;
never overwrite unknown content. Extract the archive at the target project root and
start a fresh Antigravity session. Antigravity applies progressive disclosure: only
frontmatter `name` and `description` load initially, while `SKILL.md` and
`references/*.md` are read on demand.

To update, compare each existing project `.agents/skills/<id>/` directory against the
previously verified package, preserve local changes, and replace only the owned AIEWS
Skill directories. For a 0.8.3 upgrade, verify and remove the old `ai-work-system-orchestrator`, `model-development`, and `semantic-data-dictionary` directories after preserving local changes. To uninstall, remove only those ten directories after checking for
local edits; leave other `.agents/` files and global configuration untouched.

An earlier 0.9 candidate used `development`, `infrastructure` and `cybersecurity`.
Before switching to the corresponding `aiews-*` IDs, inspect ownership and preserve local changes;
unknown or modified directories need manual review.

## Canonical Worker Core

[`worker/aiews-worker.md`](../../worker/aiews-worker.md) is the single canonical owner of
Worker behavior; do not duplicate its methodology. Antigravity loads hierarchical rules
from `AGENTS.md`, `GEMINI.md`, and `.agents/rules/*.md` up to the repository root, plus
global `~/.gemini/config/AGENTS.md` (managed on Windows by
[`deployment/windows/bootstrap.ps1`](../windows/bootstrap.ps1) without overwriting
existing files; each rule file is capped at 24,000 bytes with a 20,000-token aggregate
rules budget). A project may reference or supply the canonical `worker/aiews-worker.md`
alongside a separately owned [Environment Adapter](../../worker/environment_adapter.example.md)
without replacing existing `AGENTS.md` files. Native Antigravity permission controls
(`--mode`, `--sandbox`, file/network policies) are separate from AIEWS `A0`–`A3`
autonomy gates.

## Observed CLI, model, permissions and disposable A0/A1 verification

Tested with `agy` version `1.4.12` in an
isolated Git-initialized disposable project (`scratch/antigravity-probe/project`) with
`dist/antigravity/aiews.zip` extracted and a local `AGENTS.md` overriding
external adapter reads:

- **A0 native discovery and load** (`--model gemini-3.8-flash-low --effort low --mode plan --sandbox --output-format stream-json`, conversation `8ecf3455-e564-4765-bee5-df70fb15fef5`): the agent reported five project-local Skills; observed tool events read the Orchestrator `SKILL.md`, its `references/planning-and-continuity.md`, and `fixture.txt` (`A0-A1-antigravity-fixture`). The other four Skills were not observed being loaded.
- **A1 bounded execution** (`--model gemini-3.8-flash-low --effort low --mode accept-edits --sandbox --output-format stream-json`, conversation `461e2fff-d22c-4f67-a573-4a7af0f0f602`): tool events read `fixture.txt`, created and read back `a1-result.txt` (`A1 verified: A0-A1-antigravity-fixture`, then removed). The agent quoted a Worker Core passage, but the events do not identify its source or prove canonical Core loading.
- **Observed limitations**: Both runs reported `"permission_mode": "always-proceed"` in the `init` stream event (inherited from the workstation's global CLI configuration) despite `--mode plan --sandbox` and `--mode accept-edits --sandbox`; `--mode plan` expanded the system `plan` command (`"expanded_commands": [{"name": "plan", "type": "system"}]`) rather than enforcing a read-only tool lock. Passing `--mode` or `--sandbox` on the CLI does not override a permissive global `permission_mode`, and this disposable verification does not establish enforcement across other models, IDE/App surfaces, or Orca-dispatched launches.
- **Worker Core loading canary**: A separate A0 session (`238f79fb-3e79-402c-bf4e-ab632f897ecf`) used a disposable `.agents/AGENTS.md` containing an exact copy of the canonical Core plus a unique temporary marker. With per-session `strict` mode and tool actions denied, the agent returned the marker and the Core's four autonomy gates without tool reads. The temporary copy was removed. This supports native loading in that test, not loading of a particular user's global installation.
- **Additional Skill and A1 checks**: With per-session `request-review`, `plan` and shell, network and writes denied, session `dacd6b57-3ad1-4cee-81e2-eb8aaafecc8f` read the four other project-local `SKILL.md` files. A separate `request-review` / `accept-edits` session `a35c9331-81f5-4402-9d64-cfefd8f05fe5` wrote and read one disposable fixture with shell and network actions denied; the verified fixture was removed. These checks do not establish the same permissions on other installations.
- **Worker A1 with Core**: Session `6734e6f3-60c0-4cda-ac04-69c42cc00d0d` used `request-review` / `accept-edits`, with shell and network actions denied. A disposable project instruction file contained the canonical Core plus a unique marker; the agent returned that marker and the A1 gate, and tool events show it wrote and read only the requested fixture. Both temporary files were removed afterward.

Sources: [Antigravity Skills](https://antigravity.google/docs/skills),
[Rules & Workflows](https://antigravity.google/docs/rules-workflows),
[CLI Reference](https://antigravity.google/docs/cli/reference),
[Permissions](https://antigravity.google/docs/permissions),
[Sandbox](https://antigravity.google/docs/sandbox).

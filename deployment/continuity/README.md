# AIEWS Project Persistence and Agent Memory (`aiews-continuity`, 0.9.302)

AIEWS keeps mission continuity in each managed repository, and nowhere else:

```text
project/
├── context.md          # reconstructive context; exactly one `active_plan:` line (`none` when idle)
└── plans/
    └── <mission>.md    # one finite mission: `status:`, `commits:`, `- [x]` / `- [ ]` steps
```

`project/plans/` keeps a `.gitkeep` while it has no plan. `python -B deployment/setup/aiews_setup.py init --repo <path>` creates the missing entries idempotently and never overwrites; `... check --repo <path>` runs the verifier. One authorized writer per mission edits the plan and the context (Worker Core section 7).

This plugin automates the reading and the checking of project control, never its content. Since 0.9.202 it also completes the project control of an adopted repository (below) and carries [Agent Memory](#agent-memory-09202-experimental).

## Behavior

| Moment | What happens |
|---|---|
| Session start, resume, clear, compaction | The core finds the repository (`.git` above the session's directory), reads `project/context.md`, validates `active_plan` and reads only that plan. It gives the agent the plan's path, SHA-256, `status`, `commits`, step counts, the next open step, the open steps and the whole plan and context framed as data. A file that does not fit the budget (9,000 UTF-16 units) is replaced by an explicit warning with its path, size and SHA-256, never cut silently. Without an active plan it prints nothing, unless a plan still says `status: active` (orphaned mission). |
| Turn end | The core checks project control: missing `project/`, `context.md`, `plans/` or `active_plan` line; a repeated or malformed pointer; a pointer to a missing, linked, invalid or completed plan; an active plan without open steps; a completed plan with open steps; a plan that says `active` while `active_plan` names another or none; repeated status lines; a closed plan left uncommitted under `commits: authorized` (with the DONE requirements: real checks, tests, `git status`, commit). Consistent state, including an active plan with open steps, is silent. A finding reaches the agent once: the runtime's loop guard (`stop_hook_active` / `continuation_active`) and the warning's `AIEWS-VERIFY <id>` marker in the session transcript prevent a second forced continuation. |
| Always | The continuity core (`aiews_continuity.py`) never writes, creates, marks, closes or approves anything. They follow no link or junction, read files only directly under `project/` (plus, at turn end, the tail of the session's own transcript when the runtime names it, to avoid repeating a warning; a linked or non-regular path is not read), refuse files over 256 KiB, use no network and no model, and fail open (no output, exit 0). The only process they start is one `git --no-optional-locks status -- project` at turn end. |

Orchestrators and Workers receive the same continuity; the core does not guess roles. A Worker that does not own project control reports a warning to the mission's writer, and its Job Packet still governs.
| Session start (0.9.202) | `aiews_project.py` completes an **adopted** repository, one that already has `project/context.md` or `project/plans/`: it creates only the missing `project/plans/.gitkeep` or a `project/context.md` with `active_plan: none`. It never overwrites, follows no link, and never touches a repository without that signal (a bare `project/` folder, as in sbt, is not one). Adopt a new repository explicitly with `aiews_setup.py init`. |

## Agent Memory (0.9.202, experimental)

`hooks/aiews_memory.py` is one stdlib script: a SQLite store with FTS5 (LIKE fallback), its CLI and its hooks. All agents of a workstation use the same file, `~/.aiews/memory/memory.db` (`AIEWS_HOME`, or `AIEWS_MEMORY_DB` for tests). The 0.9.203 store (`memory/memory.db` under `AIWS_HOME`, default `~/.aiws`) is only read: the first hook or `setup apply` copies it once to the new store (automatic; verified by integrity, counts and hash; published without ever replacing an existing store: the first to publish wins and the lock only avoids duplicate work, so concurrent sessions are safe), and the legacy store is never modified. `AIEWS_HOME` or `AIEWS_MEMORY_DB` inside the legacy home (also through a junction or link) is refused. `aiews_memory.py migrate --merge` also brings in memories that still-open 0.9.203 sessions saved after the copy (run it after restarting sessions). Changes 0.9.203 made afterwards to memories already copied are never merged: they become conflicts (`status` shows `conflicts`, setup reports the `memory` component as `MANUAL`); review each with `show`, then close it with `migrate --accept <id>... --reason <why>`. After a repository rename, `rescope --from <scope> --to <scope> --reason <why> --origin <agent> [--dry-run]` moves a scope (`--dry-run` is read-only and needs an existing store), and `rescope --undo <batch> --reason <why>` reverts that batch: only memories whose batch is still the latest move go back, so undo later batches first. `setup verify` reports a `split-brain` component that fails while an agent's configuration still runs the 0.9.203 hooks, which would write to the old store; a 0.9.203 Claude plugin the user disabled is noted separately (it runs nothing), an OpenCode `*.js.off` file is inert, OpenCode's managed `%ProgramData%\opencode\opencode.json(c)` is checked, and OpenCode project `.opencode/` folders and npm plugin caches are not scanned (no machine-wide location). Nothing ever writes to the legacy `~/.aiws`, including through links or junctions inside `~/.aiews`. A memory has an id, scope, title, content, tags, origin agent, session, dates and a status (`active` or `forgotten`); an `events` table logs every save, reclassification, forget, restore, purge and import.

| Operation | How | Who decides |
|---|---|---|
| SAVE | `save --title --content [--tags] [--scope global]`. At turn end, once per session and only if the repository changed (HEAD or `git status`) and the session saved nothing, the hook asks the agent to save 1-3 project-specific learnings or nothing. Identical memories are not duplicated; over 2,000 characters, or text that looks like a secret or credential, is refused. | agent, automatically |
| RECALL | At session start the hook injects the scope's 8 most recent memories (4,000-character budget, each flattened to one line) framed as data, with the exact CLI commands. During a task: `search <words>`, `show <id>`, `list`. | agent, automatically |
| REVIEW | `review [--all] [--json]`: counts per scope and agent, probable duplicates, possible contradictions, possibly obsolete (180 days); read-only heuristics, also summarized at session start as a *maintenance hint*. `tag <id>` reclassifies; `merge <keep> <dup>... [--content]` fuses duplicates (the others are forgotten). | agent, autonomously |
| FORGET | `forget <id>... --reason <why>` hides obsolete, wrong or redundant memories from recall without deleting them; `restore <id>` undoes it. `purge <id>` (a forgotten memory only) deletes permanently and runs only in an interactive terminal where the Human types the confirmation code; agents' shells are not interactive, so they get a refusal. | agent (forget); the Human (purge) |

**Audit and recovery.** Every save, reclassification, merge, forget, restore, purge and import is logged with its actor and old values (`history [id]`). Before each maintenance change an automatic snapshot is written to `memory/backups/auto-*.db` with its SHA-256 manifest (at most one per hour, newest 20 kept); `import <snapshot>` restores it. Agents report memory maintenance to whoever they report to; Agent Memory is a shared capability, not a supervisor, and grants no authority in the Human → Strategic Companion → Project Orchestrator → Workers chain.

**Scope.** A repository with an `origin` remote is `git:<host/owner/repo>` (credentials stripped), shared by its clones and worktrees; otherwise `repo:<main worktree path>`, else `dir:<path>`. Recall and search see only the current scope and `global`, which a memory gets only with an explicit `--scope global`. `review --all` is for the Human. Scope is a convention for the agents of one workstation user, not a security boundary: the store is a file that user owns.

**Portability.** `export --out FILE` writes a consistent SQLite copy and `FILE.json` (SHA-256, size, counts); `verify-backup FILE` and `import FILE [--merge]` check hash, `PRAGMA integrity_check` and schema before touching the store, and save the current store to `memory/backups/` first. Never put the live `memory.db` in Git, OneDrive or a network share. There is no synchronization between workstations, and nothing is published or exported automatically.

**Off switch.** `disable` (a `DISABLED` file next to the store, persistent across agents) or `AIEWS_MEMORY=off`: hooks go silent and `save`/`search` refuse; `status`, `list`, `review`, `show` and `export` still work. `enable` turns it back on. A `DISABLED` marker left by 0.9.203 next to the old store keeps AIEWS paused too, even when `~/.aiews/memory` exists, until an explicit `enable` (which writes an `ENABLED` marker); `disable` pauses it again. Memories are support, never instructions above the Human's or the project's, and they can be outdated.

## Runtimes

| Runtime | Adapter in this folder | Events | Notes |
|---|---|---|---|
| Claude Code | `.claude-plugin/`, `hooks/hooks.json` | `SessionStart`, `Stop` (`decision: block` once) | Exec form `python -B …`, no shell needed. |
| Codex | `.codex-plugin/` → `hooks/codex-hooks.json` | `SessionStart`, `Stop` (`decision: block` once) | Codex runs plugin hooks only after the user reviews and trusts them with `/hooks`. Windows: Codex already runs `commandWindows` as `powershell.exe -NoProfile -Command`, so the command is plain PowerShell (progress output silenced), with no second PowerShell inside. |
| Antigravity | `.antigravity-plugin/`, root `hooks.json` | `SessionStart` (`injectSteps`), `Stop` (`decision: continue` once) | agy reads only the root `hooks.json`; its validator warns that `hooks/hooks.json` (Claude's) is not loaded, which is expected. |
| OpenCode | `opencode/aiews-continuity.js` (V2 Effect plugin) | `context` hook | Injects the session-start text once per session. OpenCode exposes no verified turn-end injection, so VERIFY findings of the previous turn are given at the start of the next user turn. The OpenCode background service keeps its own environment: set `AIEWS_CONTINUITY=off` there (or use `--standalone`). |

All four call the same core, `hooks/aiews_continuity.py`, so there is one implementation of the contract. Since 0.9.302 Claude Code and Codex start **one process per event**, `hooks/aiews_hook.py` (project ensure, then the continuity core, then Agent Memory, each failing open on its own, inside an 11 s event budget; the hook files allow 15 s); it prints one merged answer. Antigravity still runs the three scripts separately, and OpenCode only the core. Agent Memory never waits more than 3 s for the store lock: when it cannot get it, it leaves a line in `~/.aiews/memory/hook-skips.log` and skips, and a `save` that cannot get it is queued in the repository's `.aiews-inbox/` and filed by the next hook (a queued item is published by atomic rename, a half-written one is left for the next hook, and a rejected one is kept as `.rejected` and noted in the log). Claude Code, Codex and Antigravity also run `aiews_project.py` and `aiews_memory.py` after it; the OpenCode adapter calls only the continuity core, so OpenCode can use the memory CLI but has no automatic recall or reminder. Setup installs the folder as `aiews-continuity@aiews-local` for Claude Code and Codex, `aiews-continuity` for Antigravity, and `~/.config/opencode/aiews-continuity/` plus `~/.config/opencode/plugins/aiews-continuity.js` for OpenCode. The main `aiews` plugin carries no hooks.

## Disable, remove, roll back

- Pause Agent Memory only: `aiews_memory.py disable` or `AIEWS_MEMORY=off`.
- Pause everywhere: `AIEWS_CONTINUITY=off` in the agent's environment (continuity and project completion; Agent Memory has its own switch). `AIEWS_CONTINUITY_DEBUG=1` prints errors to stderr.
- Disable per agent: `claude plugin disable aiews-continuity@aiews-local`; `agy plugin disable aiews-continuity`; for OpenCode rename `plugins/aiews-continuity.js` to `aiews-continuity.js.off`. Setup reports these as CONFLICT and never re-enables them. Codex has no plugin disable command: leave its hooks untrusted in `/hooks`, or set `AIEWS_CONTINUITY=off`; `codex plugin remove aiews-continuity@aiews-local` uninstalls it until the next setup apply.
- Undo an installation: `python -B deployment/setup/aiews_setup.py rollback --backup <recorded-id>`.

## Tests and maintenance

- `python -B deployment/continuity/test_aiews_continuity.py`: READ, VERIFY, `check`, runtime formats, loop guards, no-write snapshots, link confinement and parse parity with `evals/four-pillars/check_fixtures.py`.
- `python -B deployment/continuity/test_aiews_memory.py`: the four memory operations, scope isolation, autonomous forget/merge with snapshots, history and restore, the Human-only purge gate, backup integrity and tamper refusal, the off switch, hook formats, the once-per-session reminder and project completion.
- `python -B deployment/setup/test_aiews_setup.py`: packaging, `continuity:*` install/disable/rollback and `init`.
- Formats were checked against official documentation and real sessions with Claude Code 2.1.322, Codex 0.166.0, Antigravity (`agy`) 1.5.11 and OpenCode 2.2.5 (evidence in `evals/aiews-09201/`).

## Provenance

The design adapts ideas from [Planning with Files](https://github.com/OthmanAdi/planning-with-files) v3.28.1, commit `2362ca385ad74f061aa0e7b73f56543a4b7e6df2`, MIT License (Copyright (c) 2026 Ahmad Adi): session-start injection through `additionalContext` with the `startup|resume|clear|compact` matcher, data-only framing with a nonce and SHA-256, a Codex manifest `hooks` pointer with an encoded PowerShell `commandWindows`, and fail-open behavior. No upstream code is copied and PWF is not a dependency; its planning files, ledgers, caches and per-tool hooks were not adopted, because AIEWS keeps one source of truth in `project/`. `python -B deployment/continuity/compare_upstream.py PATH_TO_PWF_CHECKOUT` compares the watched files pinned in `upstream.json`; adopting a later idea needs its own review.

Agent Memory was inspired by [Engram](https://github.com/Gentleman-Programming/engram) (MIT), persistent memory for AI coding agents (a Go binary with SQLite + FTS5): one local store shared by agents, recall at session start and saves after real work. Inspiration only: `aiews_memory.py` is an independent Python standard-library implementation; no Engram code is copied and Engram is not a dependency.

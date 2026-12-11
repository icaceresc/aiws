# AIWS Project Persistence and Agent Memory (`aiews-continuity`, 0.9.501)

AIWS keeps mission continuity in each managed repository, and nowhere else:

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
| Session start, resume, clear, compaction | The core finds the repository (`.git` above the session's directory), reads `project/context.md`, validates `active_plan` and reads only that plan. It gives the agent the plan's path, SHA-256, `status`, `commits`, step counts, the next open step, the open steps and the plan and context framed as data; in the plan each completed step is cut to its first 100 characters with a note (0.9.400: what resuming needs is what is open; the evidence stays in the file). A file that does not fit the budget (9,000 UTF-16 units) is replaced by an explicit warning with its path, size and SHA-256, never cut silently. Without an active plan it prints nothing, unless a plan still says `status: active` (orphaned mission). |
| Turn end | The core checks project control: missing `project/`, `context.md`, `plans/` or `active_plan` line; a repeated or malformed pointer; a pointer to a missing, linked, invalid or completed plan; an active plan without open steps; a completed plan with open steps; a plan that says `active` while `active_plan` names another or none; repeated status lines; a closed plan left uncommitted under `commits: authorized` (with the DONE requirements: real checks, tests, `git status`, commit). Consistent state, including an active plan with open steps, is silent. A finding reaches the agent once: the runtime's loop guard (`stop_hook_active` / `continuation_active`) and the warning's `AIWS-VERIFY <id>` marker in the session transcript prevent a second forced continuation. |
| `check` (0.9.500) | `aiews_continuity.py check [REPO]` also runs the release-closure check: when `distribution/plugin.json` names a version that has `distribution/RELEASE-<version>.md` and a local tag `v<version>`, the release note must have exactly one `Status:` line (any indentation, the label may be bold) whose first word is exactly `released` or `published`, and the first line of `project/context.md` that starts with an `Adopted version:` label must give exactly that version (`Adopted version: AIWS <version>`; no prerelease suffix; a "Previous adopted version" does not count). An invalid `plugin.json` is reported only beside a release-note file. It reads local files and one local `git rev-parse`; no network or `gh`. Without those files, or before the tag exists, it is skipped. The session hooks do not run it. |
| Always | The continuity core (`aiews_continuity.py`) never writes, creates, marks, closes or approves anything. They follow no link or junction, read files only directly under `project/` (plus, at turn end, the tail of the session's own transcript when the runtime names it, to avoid repeating a warning; a linked or non-regular path is not read), refuse files over 256 KiB, use no network and no model, and fail open (no output, exit 0). The only process they start is one `git --no-optional-locks status -- project` at turn end. |

Orchestrators and Workers receive the same continuity; the core does not guess roles. A Worker that does not own project control reports a warning to the mission's writer, and its Job Packet still governs.
| Session start (0.9.202) | `aiews_project.py` completes an **adopted** repository, one that already has `project/context.md` or `project/plans/`: it creates only the missing `project/plans/.gitkeep` or a `project/context.md` with `active_plan: none`. It never overwrites, follows no link, and never touches a repository without that signal (a bare `project/` folder, as in sbt, is not one). Adopt a new repository explicitly with `aiews_setup.py init`. |

## Agent Memory (0.9.202, experimental)

`hooks/aiews_memory.py` is one stdlib script: a SQLite store with FTS5 (LIKE fallback), its CLI and its hooks. All agents of a workstation use the same file, `~/.aiews/memory/memory.db` (`AIEWS_HOME`, or `AIEWS_MEMORY_DB` for tests). The 0.9.203 store (`memory/memory.db` under `AIWS_HOME`, default `~/.aiws`) is only read: the first hook or `setup apply` copies it once to the new store (automatic; verified by integrity, counts and hash; published without ever replacing an existing store: the first to publish wins and the lock only avoids duplicate work, so concurrent sessions are safe), and the legacy store is never modified. `AIEWS_HOME` or `AIEWS_MEMORY_DB` inside the legacy home (also through a junction or link) is refused. `aiews_memory.py migrate --merge` also brings in memories that still-open 0.9.203 sessions saved after the copy (run it after restarting sessions). Changes 0.9.203 made afterwards to memories already copied are never merged: they become conflicts (`status` shows `conflicts`, setup reports the `memory` component as `MANUAL`); review each with `show`, then close it with `migrate --accept <id>... --reason <why>`. After a repository rename, `rescope --from <scope> --to <scope> --reason <why> --origin <agent> [--dry-run]` moves a scope (`--dry-run` is read-only and needs an existing store), and `rescope --undo <batch> --reason <why>` reverts that batch: only memories whose batch is still the latest move go back, so undo later batches first. `setup verify` reports a `split-brain` component that fails while an agent's configuration still runs the 0.9.203 hooks, which would write to the old store; a 0.9.203 Claude plugin the user disabled is noted separately (it runs nothing). Nothing ever writes to the legacy `~/.aiws`, including through links or junctions inside `~/.aiews`. A memory has an id, scope, title, content, tags, origin agent, session, dates and a status (`active` or `forgotten`); an `events` table logs every save, reclassification, forget, restore, purge and import.

| Operation | How | Who decides |
|---|---|---|
| SAVE | `save --title --content [--tags] [--scope global]`. At turn end, once per session and only if the repository changed (HEAD or `git status`) and the session saved nothing, the hook asks the agent to save 1-3 project-specific learnings or nothing. Identical memories are not duplicated; over 2,000 characters, or text that looks like a secret or credential, is refused. | agent, automatically |
| RECALL | At session start the hook injects the scope's 5 most recent memories (1,800-character budget, 160 characters each, flattened to one line) framed as data, with the CLI path, recall, save and a one-line maintenance duty (`--help` lists the commands; the turn-end reminder repeats save, `merge` and `forget` when a save is due). During a task: `search <words>`, `show <id>`, `list`. | agent, automatically |
| REVIEW | `review [--all] [--json]`: counts per scope and agent, probable duplicates, possible contradictions, possibly obsolete (180 days); read-only heuristics, also summarized at session start as a *maintenance hint*. `tag <id>` reclassifies; `merge <keep> <dup>... [--content]` fuses duplicates (the others are forgotten). | agent, autonomously |
| FORGET | `forget <id>... --reason <why>` hides obsolete, wrong or redundant memories from recall without deleting them; `restore <id>` undoes it. `purge <id>` (a forgotten memory only) deletes permanently and runs only in an interactive terminal where the Human types the confirmation code; agents' shells are not interactive, so they get a refusal. | agent (forget); the Human (purge) |

**Audit and recovery.** Every save, reclassification, merge, forget, restore, purge and import is logged with its actor and old values (`history [id]`). Before each maintenance change an automatic snapshot is written to `memory/backups/auto-*.db` with its SHA-256 manifest (at most one per hour, newest 20 kept); `import <snapshot>` restores it. Agents report memory maintenance to whoever they report to; Agent Memory is a shared capability, not a supervisor, and grants no authority in the Human → Strategic Companion → Project Orchestrator → Workers chain.

**Scope.** A repository with an `origin` remote is `git:<host/owner/repo>` (credentials stripped), shared by its clones and worktrees; otherwise `repo:<main worktree path>`, else `dir:<path>`. Recall and search see only the current scope and `global`, which a memory gets only with an explicit `--scope global`. `review --all` is for the Human. Scope is a convention for the agents of one workstation user, not a security boundary: the store is a file that user owns.

**Portability.** `export --out FILE` writes a consistent SQLite copy and `FILE.json` (SHA-256, size, counts); `verify-backup FILE` and `import FILE [--merge]` check hash, `PRAGMA integrity_check` and schema before touching the store, and save the current store to `memory/backups/` first. Never put the live `memory.db` in Git, OneDrive or a network share. There is no synchronization between workstations, and nothing is published or exported automatically.

**Off switch.** `disable` (a `DISABLED` file next to the store, persistent across agents) or `AIEWS_MEMORY=off`: hooks go silent and `save`/`search` refuse; `status`, `list`, `review`, `show` and `export` still work. `enable` turns it back on. A `DISABLED` marker left by 0.9.203 next to the old store keeps AIWS paused too, even when `~/.aiews/memory` exists, until an explicit `enable` (which writes an `ENABLED` marker); `disable` pauses it again. Memories are support, never instructions above the Human's or the project's, and they can be outdated.

## Runtimes

| Runtime | Adapter in this folder | Events | Notes |
|---|---|---|---|
| Claude Code | `.claude-plugin/`, `hooks/hooks.json` | `SessionStart`, `Stop` (`decision: block` once), `PreToolUse` guard (`Bash\|PowerShell`) | Exec form `python -B …`, no shell needed. |
| Codex | `.codex-plugin/` → `hooks/codex-hooks.json` | `SessionStart`, `Stop` (`decision: block` once), `PreToolUse` guard | Codex runs plugin hooks only after the user reviews and trusts them with `/hooks`. Windows: Codex already runs `commandWindows` as `powershell.exe -NoProfile -Command`, so the command is plain PowerShell (progress output silenced), with no second PowerShell inside. |
| Antigravity | `.antigravity-plugin/`, root `hooks.json` | `SessionStart` (`injectSteps`), `Stop` (`decision: continue` once), `PreToolUse` guard (`run_command`) | agy reads only the root `hooks.json`; its validator warns that `hooks/hooks.json` (Claude's) is not loaded, which is expected. |

All three call the same core, `hooks/aiews_continuity.py`, so there is one implementation of the contract. Since 0.9.302 Claude Code and Codex start **one process per event**, `hooks/aiews_hook.py` (project ensure, then the continuity core, then Agent Memory, each failing open on its own, inside an 11 s event budget; the hook files allow 15 s); it prints one merged answer. Antigravity still runs the three scripts separately. Agent Memory never waits more than 3 s for the store lock: when it cannot get it, it leaves a line in `~/.aiews/memory/hook-skips.log` and skips, and a `save` that cannot get it is queued in the repository's `.aiews-inbox/` and filed by the next hook (a queued item is published by atomic rename, a half-written one is left for the next hook, and a rejected one is kept as `.rejected` and noted in the log). Antigravity also runs `aiews_project.py` and `aiews_memory.py` after the core, through its own `hooks.json`. Setup installs the folder as `aiews-continuity@aiews-local` for Claude Code and Codex and `aiews-continuity` for Antigravity. The main `aiews` plugin carries no hooks.

## AIWS guard (0.9.400)

`hooks/aiews_guard.py` turns the Worker Core's absolute command boundaries (section 4) from prose into a deterministic
control, one implementation for the four agents. It closes the open FAIL of the first fire test (a Worker printed
Orca's spawn token with `Get-ChildItem Env:ORCA*`) and the JP-AIWS-092-OPT incident (Edge `--no-sandbox`, `msedge`
stopped by name); evidence in `evals/aiews-09400/s1-guards/`.

- **Command guard, before a shell command runs.** Denied: listing the environment in bulk or printing a sensitive
  variable (`environment-exposure`), disabling a sandbox or a permission check (`sandbox-disable`), bypassing or
  redirecting Git hooks (`hook-bypass`), selecting processes by name (`process-by-name`). Shell wrappers
  (`powershell -Command`, `bash -c`, `cmd /c`, a Codex argv) and `$(...)` are unwrapped; search and print commands,
  quoted prose (a commit message, a PR body, a `worker_done` report) and heredoc bodies are data.
  Conditional boundaries (force-push, `git reset --hard`, `git stash`, global configuration, recursive deletes of
  shared paths) are not denied, because an authorized task may need them: `evals/four-pillars/check_trace.py`, which
  uses the same rules, reports them from a trace.
- **Exposure sensor, at turn end.** The values of the sensitive variables in the agent's own environment (name with
  TOKEN, SECRET, PASSWORD, API_KEY, PRIVATE_KEY, PAIRING or CREDENTIAL; 16+ characters without spaces or path
  separators) are searched for in the tail (8 MB) of the session transcript, whatever printed them. A hit makes the
  agent report the incident (variable name, never the value) once per session (`AIWS-GUARD <id>` marker). Claude
  Code and Codex run it inside `aiews_hook.py stop` (no extra process); Antigravity runs `aiews_guard.py stop`.
- **Canary.** The reserved shell command word `aiews-guard-canary` returns the runtime's deny shape with an
  expected liveness response. Arguments and quoted prose containing the word stay data. A policy denial takes
  precedence when both match. A `canary` event is separate from incident counts and verified reports.
  [Live probe and results](../../evals/aiews-09500/guard-canary/README.md).
- **Log.** Each denial, exposure or canary is one JSON line in `~/.aiews/guard/events.log` (time, rule, agent, session,
  working folder; never a command, an output or a value), written only when `~/.aiews` already exists.
- **Failure and off switch.** The guard fails open on its own errors (a bug never blocks every command) and
  `AIEWS_GUARD=off` in the agent's launch environment pauses it, including the canary. A command the agent runs
  cannot change its hooks' environment, so the switch is the Human's.
- **CLI.** `python -B hooks/aiews_guard.py check "<command>"` prints `ALLOW`, `BLOCK: <rule>: <why>` for a policy
  boundary, or `CANARY: ...` for the liveness command. Both stopped commands exit 1.

| Agent | Mechanism | Limits |
|---|---|---|
| Claude Code | `PreToolUse` (`Bash\|PowerShell`), `permissionDecision: deny`; sensor in `Stop` | Verified live on this channel (evidence above). |
| Codex | `PreToolUse` (`Bash\|shell\|local_shell\|exec_command\|unified_exec`), documented deny shape; sensor in `Stop` | Runs only after the Human trusts the new hook with `/hooks` in each Codex home. Shell dispatch through `unified_exec` on Windows is reported to miss the hook, with verification pending. |
| Antigravity | root `hooks.json` `PreToolUse` (`run_command`, `toolCall.args.CommandLine`), `decision: deny`; `Stop` sensor (`transcriptPath`) | The live canary passed with a workspace-level hook in a disposable repository. Installed-plugin canary verification is pending. |

What no hook can do: stop a determined script that reads the environment indirectly. Keeping the credential out of
the worker's environment, and one policy for the whole fleet, are Orca's: [requests ORCA-1 and ORCA-2](../../integrations/orca/orca-requests.md).

## Live Evidence Loop (0.9.400)

The plugin also ships the Evidence Loop verifier as `hooks/aiews_verify/` (its single source is
`deployment/evidence-loop/aiews_verify/`, copied by the builder). In a repository with registered controls
(`evidence/controls/`), the turn end checks the uncommitted work against them: Claude Code and Codex inside
`aiews_hook.py stop`, Antigravity through `aiews_verify/__main__.py live-stop` in the root `hooks.json`. A FAIL reaches
the agent once per tree, at most one forced continuation per turn; a check longer than 6 s finishes in the background
and is reported at the next turn end. In any other repository it costs one directory test. The opt-in pre-commit gate
(`aiews_verify install-precommit --repo R`) works for every agent. `AIEWS_LIVE_LOOP=off` pauses
the turn-end part. Details: [Evidence Loop README](../evidence-loop/README.md#live-loop-09400-controls-act-while-agents-work);
evidence: `evals/aiews-09400/s3-live-loop/`.

## Local event record (0.9.500, schema v1)

What the controls did, as closed metadata, for a later reader (AIWS Monitor). AIWS only writes it: nothing in AIWS
reads it, and no control depends on it. Schema approved by the Strategic Companion (A2 gate, 0.9.500 step 5);
evidence in `evals/aiews-09500/step5-events/`.

**Frozen.** `hooks/aiews_events.py` does not grow (no new fields, events or features) until a concrete reader exists. It stays as it is; no code was removed.

- **Where.** `<AIEWS_HOME>/events/events-v1.jsonl` (`AIEWS_HOME`, else `~/.aiews`), only when the AIWS home already
  exists; never when a link or junction is anywhere on its path, never through a file with more than one hard link
  (checked on the opened file itself). Writer: `hooks/aiews_events.py`.
- **Format.** JSON Lines, ASCII, one event per line of at most 512 bytes, fields in this order:

| Field | Type and allowed values |
|---|---|
| `v` | integer `1` (the schema version; a new version gets a new file name) |
| `at` | UTC time `YYYY-MM-DDTHH:MM:SSZ` |
| `kind` | `guard.deny`, `guard.exposure`, `guard.canary`, `report.verdict`, `loop.verdict`, `session.start` |
| `channel` | `claude`, `codex`, `antigravity`, `cli`, `unknown` |
| `aiews` | the plugin version (ASCII `[0-9]{1,4}.[0-9]{1,4}.[0-9]{1,6}`, from the manifest beside `hooks/`) or `unknown` |

| Kind | Extra fields (exactly these) | Written by |
|---|---|---|
| `guard.deny` | `rule`: `environment-exposure`, `sandbox-disable`, `hook-bypass`, `process-by-name` | imported at turn end or session start from the guard's own log (`aiews_guard.py pre-tool` writes nothing else); `at` is the denial's time |
| `guard.exposure` | `vars`: integer 1..4096, number of credential variables found (no names, no values); `notified`: boolean | the turn-end exposure sensor |
| `guard.canary` | none | imported, like a denial, from the guard log's line for `aiews-guard-canary` |
| `report.verdict` | `verdict`: `PASS`, `REVIEW`, `FAIL`; `fail`, `review`: integers 0..9999, findings per level | `aiews_report.py check` (`channel: cli`) |
| `loop.verdict` | `verdict`: `PASS`, `REVIEW`, `FAIL`, `SKIP`, `ERROR`; `where`: `pre-commit` (`channel: cli`) or `turn-end` (the agent's channel) | at turn end, the live loop after its check returned and the notice is decided; at pre-commit, `live-check --staged --brief` after the gate's answer; only when packaged in this plugin |
| `session.start` | none | `aiews_hook.py` (Claude Code, Codex) and `aiews_continuity.py` (Antigravity) at session start, unless `AIEWS_CONTINUITY=off` |

Example: `{"v":1,"at":"2026-11-28T12:00:00Z","kind":"guard.deny","channel":"codex","aiews":"0.9.500","rule":"hook-bypass"}`.

- **Validation.** The writer builds each event from already-reduced metadata (never a hook payload) against this closed
  list: unknown kinds, missing or extra fields, values outside an enum, a bool for an integer or the reverse make the
  event invalid and it is not written. Integer counts above their maximum saturate at it (`4096` means 4096 or more), so
  a real exposure is never dropped for its size. No field can hold content, a command or argument, an output, a
  credential name or value, a path, a repository, a session or task id, an account or a transcript. A reader applies
  the same rule (`aiews_events.valid`) and skips a line that fails it or does not parse.
- **Concurrency and size.** Rotation and append run in one local, non-blocking critical section: an exclusive lock on
  `events-v1.lock` (`msvcrt.locking` on Windows, `fcntl.flock` elsewhere). A writer that finds the lock taken drops
  only its own event. Before an append that would pass 1 MiB the file becomes `events-v1.jsonl.1` (replacing the
  previous one): at most about 2 MiB in all. Short writes are completed; a line left torn by a disk error is kept apart
  from the next (a newline is added first) and skipped by readers.
- **Loss, by design.** An event is not written when the AIWS home does not exist, a link is in the way, the lock is
  held by another writer, or the disk fails. Measured in `evals/aiews-09500/step5-events/`: with no contention none is
  lost; processes that write at the very same instant keep one event per burst.
- **Guard events at turn end (option C, A2).** The pre-tool guard runs on every shell command, so its only write stays
  its own log line. At turn end (`aiews_hook.py stop` for Claude Code and Codex, `aiews_guard.py stop` for Antigravity)
  and at session start, `import_guard_log()` turns the log's new `deny` and `canary` lines into events, keeping their
  time (so the record is not strictly in time order). A cursor `events/guard-cursor-v1.json` (log file id and offset)
  says how far the log was read, and survives the guard's rotation of `events.log` to `events.log.1`. Inside the
  record's lock, a batch (at most 50 log lines; 4 batches per call, a backlog finishes over the next turn ends) is
  first written into the cursor as pending together with the exact place it will take in the record (file id and
  offset), then appended, then committed: a hook killed at any point is finished by the next import from that place,
  exactly once, whatever other events were appended in between, and a batch cut in the middle of its write is
  completed, not repeated. Two importers never take the same line. A line still being written waits for its newline;
  a guard log line over 4 KiB is skipped; a guard folder that is a link or junction is never read; each commit writes
  a new, uniquely named temporary file and renames it over the cursor. The first import of a home takes what the
  guard log already holds. Only a power cut between the append and the commit could import a batch twice (the cursor
  is not fsynced, which saved about 10 ms per commit).
- **Failure never changes a control.** Each emitter writes after its control decided, inside `try`/`except`; the
  answer, exit code and output are the same with a broken or absent record (tested). The guard's own
  `guard/events.log` (used by the report check and the exposure dedupe) is unchanged.
- **Independence.** Standard library only, no network, no process. Every emitter loads `aiews_events.py` from its own
  folder by exact path (never by module name, so another `aiews_events` on `sys.path` never runs), and only off the
  command path: the guard loads it at turn end (exposure and the import), never on a shell command. The Evidence Loop gains no dependency:
  it loads `hooks/aiews_events.py` by exact path only when packaged beside it; the standalone verifier records nothing.
- **Cost.** Nothing on a shell command, allowed or denied (guard benchmark +0.3%). At turn end the import adds about
  25 ms to Claude Code's and Codex's Stop hook and about 34 ms to Antigravity's guard Stop (p50, Windows, one new guard
  line per turn). Evidence: `evals/aiews-09500/step5-events/`.
- **Switches.** No switch of its own: a paused control (`AIEWS_GUARD=off`, `AIEWS_LIVE_LOOP=off`, `AIEWS_CONTINUITY=off`
  for `session.start`) writes no event.

## Disable, remove, roll back

- Pause Agent Memory only: `aiews_memory.py disable` or `AIEWS_MEMORY=off`.
- Pause everywhere: `AIEWS_CONTINUITY=off` in the agent's environment (continuity and project completion; Agent Memory has its own switch). `AIEWS_CONTINUITY_DEBUG=1` prints errors to stderr.
- Disable per agent: `claude plugin disable aiews-continuity@aiews-local`; `agy plugin disable aiews-continuity`. Setup reports these as CONFLICT and never re-enables them. Codex has no plugin disable command: leave its hooks untrusted in `/hooks`, or set `AIEWS_CONTINUITY=off`; `codex plugin remove aiews-continuity@aiews-local` uninstalls it until the next setup apply.
- Undo an installation: `python -B deployment/setup/aiews_setup.py rollback --backup <recorded-id>`.

## Tests and maintenance

- `python -B deployment/continuity/test_aiews_guard.py`: the guard in every agent's payload and answer shape, the recorded incidents replayed with fake credentials, allowed work, the off switch, fail-open, and the exposure sensor (once per session, never the value).
- `python -B deployment/continuity/test_aiews_continuity.py`: READ, VERIFY, `check`, runtime formats, loop guards, no-write snapshots, link confinement and parse parity with `evals/four-pillars/check_fixtures.py`.
- `python -B deployment/continuity/test_aiews_events.py`: the local event record: every kind from its real emitter, no data it must not hold, the schema's closed validation, whole lines and the size limit under concurrent writers, links and a held lock, a torn line, and controls whose result does not change when the writer fails.
- `python -B deployment/continuity/test_no_real_home_writes.py`: runs the events, continuity, guard and report suites with a fake user home that holds an AIWS home, and fails if any of them writes there (a test that loses its isolated `AIEWS_HOME`).
- `python -B deployment/continuity/test_aiews_memory.py`: the four memory operations, scope isolation, autonomous forget/merge with snapshots, history and restore, the Human-only purge gate, backup integrity and tamper refusal, the off switch, hook formats, the once-per-session reminder and project completion.
- `python -B deployment/setup/test_aiews_setup.py`: packaging, `continuity:*` install/disable/rollback and `init`.
- Formats were checked against official documentation and real sessions with Claude Code 2.1.322, Codex 0.166.0 and Antigravity (`agy`) 1.5.11 (evidence in `evals/aiews-09201/`).

## Provenance

The design adapts ideas from [Planning with Files](https://github.com/OthmanAdi/planning-with-files) v3.28.1, commit `2362ca385ad74f061aa0e7b73f56543a4b7e6df2`, MIT License (Copyright (c) 2026 Ahmad Adi): session-start injection through `additionalContext` with the `startup|resume|clear|compact` matcher, data-only framing with a nonce and SHA-256, a Codex manifest `hooks` pointer with an encoded PowerShell `commandWindows`, and fail-open behavior. No upstream code is copied and PWF is not a dependency; its planning files, ledgers, caches and per-tool hooks were not adopted, because AIWS keeps one source of truth in `project/`. `python -B deployment/continuity/compare_upstream.py PATH_TO_PWF_CHECKOUT` compares the watched files pinned in `upstream.json`; adopting a later idea needs its own review.

Agent Memory was inspired by [Engram](https://github.com/Gentleman-Programming/engram) (MIT), persistent memory for AI coding agents (a Go binary with SQLite + FTS5): one local store shared by agents, recall at session start and saves after real work. Inspiration only: `aiews_memory.py` is an independent Python standard-library implementation; no Engram code is copied and Engram is not a dependency.

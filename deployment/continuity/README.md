# A.I.W.S. Project Persistence (`aiws-continuity`, 0.9.201)

AIWS keeps mission continuity in each managed repository, and nowhere else:

```text
project/
├── context.md          # reconstructive context; exactly one `active_plan:` line (`none` when idle)
└── plans/
    └── <mission>.md    # one finite mission: `status:`, `commits:`, `- [x]` / `- [ ]` steps
```

`project/plans/` keeps a `.gitkeep` while it has no plan. `python -B deployment/setup/aiws_setup.py init --repo <path>` creates the missing entries idempotently and never overwrites; `... check --repo <path>` runs the verifier. One authorized writer per mission edits the plan and the context (Worker Core section 7).

This plugin automates the reading and the checking, never the writing.

## Behavior

| Moment | What happens |
|---|---|
| Session start, resume, clear, compaction | The core finds the repository (`.git` above the session's directory), reads `project/context.md`, validates `active_plan` and reads only that plan. It gives the agent the plan's path, SHA-256, `status`, `commits`, step counts, the next open step, the open steps and the whole plan and context framed as data. A file that does not fit the budget (9,000 UTF-16 units) is replaced by an explicit warning with its path, size and SHA-256, never cut silently. Without an active plan it prints nothing, unless a plan still says `status: active` (orphaned mission). |
| Turn end | The core checks project control: missing `project/`, `context.md`, `plans/` or `active_plan` line; a repeated or malformed pointer; a pointer to a missing, linked, invalid or completed plan; an active plan without open steps; a completed plan with open steps; a plan that says `active` while `active_plan` names another or none; repeated status lines; a closed plan left uncommitted under `commits: authorized` (with the DONE requirements: real checks, tests, `git status`, commit). Consistent state, including an active plan with open steps, is silent. A finding reaches the agent once: the runtime's loop guard (`stop_hook_active` / `continuation_active`) and the warning's `AIWS-VERIFY <id>` marker in the session transcript prevent a second forced continuation. |
| Always | Hooks never write, create, mark, close or approve anything. They follow no link or junction, read files only directly under `project/` (plus, at turn end, the tail of the session's own transcript when the runtime names it, to avoid repeating a warning; a linked or non-regular path is not read), refuse files over 256 KiB, use no network and no model, and fail open (no output, exit 0). The only process they start is one `git --no-optional-locks status -- project` at turn end. |

Orchestrators and Workers receive the same continuity; the core does not guess roles. A Worker that does not own project control reports a warning to the mission's writer, and its Job Packet still governs.

## Runtimes

| Runtime | Adapter in this folder | Events | Notes |
|---|---|---|---|
| Claude Code | `.claude-plugin/`, `hooks/hooks.json` | `SessionStart`, `Stop` (`decision: block` once) | Exec form `python -B …`, no shell needed. |
| Codex | `.codex-plugin/` → `hooks/codex-hooks.json` | `SessionStart`, `Stop` (`decision: block` once) | Codex runs plugin hooks only after the user reviews and trusts them with `/hooks`. Windows uses an encoded PowerShell command with progress output silenced. |
| Antigravity | `.antigravity-plugin/`, root `hooks.json` | `SessionStart` (`injectSteps`), `Stop` (`decision: continue` once) | agy reads only the root `hooks.json`; its validator warns that `hooks/hooks.json` (Claude's) is not loaded, which is expected. |
| OpenCode | `opencode/aiws-continuity.js` (V2 Effect plugin) | `context` hook | Injects the session-start text once per session. OpenCode exposes no verified turn-end injection, so VERIFY findings of the previous turn are given at the start of the next user turn. The OpenCode background service keeps its own environment: set `AIWS_CONTINUITY=off` there (or use `--standalone`). |

All four call the same core, `hooks/aiws_continuity.py`, so there is one implementation of the contract. Setup installs the folder as `aiws-continuity@aiws-local` for Claude Code and Codex, `aiws-continuity` for Antigravity, and `~/.config/opencode/aiws-continuity/` plus `~/.config/opencode/plugins/aiws-continuity.js` for OpenCode. The main `ai-work-system` plugin and the ChatGPT archive carry no hooks.

## Disable, remove, roll back

- Pause everywhere: `AIWS_CONTINUITY=off` in the agent's environment. `AIWS_CONTINUITY_DEBUG=1` prints errors to stderr.
- Disable per agent: `claude plugin disable aiws-continuity@aiws-local`; `agy plugin disable aiws-continuity`; for OpenCode rename `plugins/aiws-continuity.js` to `aiws-continuity.js.off`. Setup reports these as CONFLICT and never re-enables them. Codex has no plugin disable command: leave its hooks untrusted in `/hooks`, or set `AIWS_CONTINUITY=off`; `codex plugin remove aiws-continuity@aiws-local` uninstalls it until the next setup apply.
- Undo an installation: `python -B deployment/setup/aiws_setup.py rollback --backup <recorded-id>`.

## Tests and maintenance

- `python -B deployment/continuity/test_aiws_continuity.py`: READ, VERIFY, `check`, runtime formats, loop guards, no-write snapshots, link confinement and parse parity with `evals/four-pillars/check_fixtures.py`.
- `python -B deployment/setup/test_aiws_setup.py`: packaging, `continuity:*` install/disable/rollback and `init`.
- Formats were checked against official documentation and real sessions with Claude Code 2.1.322, Codex 0.166.0, Antigravity (`agy`) 1.5.11 and OpenCode 2.2.5 (evidence in `evals/aiws-09201/`).

## Provenance

The design adapts ideas from [Planning with Files](https://github.com/OthmanAdi/planning-with-files) v3.28.1, commit `2362ca385ad74f061aa0e7b73f56543a4b7e6df2`, MIT License (Copyright (c) 2026 Ahmad Adi): session-start injection through `additionalContext` with the `startup|resume|clear|compact` matcher, data-only framing with a nonce and SHA-256, a Codex manifest `hooks` pointer with an encoded PowerShell `commandWindows`, and fail-open behavior. No upstream code is copied and PWF is not a dependency; its planning files, ledgers, caches and per-tool hooks were not adopted, because AIWS keeps one source of truth in `project/`. `python -B deployment/continuity/compare_upstream.py PATH_TO_PWF_CHECKOUT` compares the watched files pinned in `upstream.json`; adopting a later idea needs its own review.

# AIEWS v0.9.202 — Software Garden

**Human Driven · AI Powered · Evidence Verified.** Make it exist. Make it work. Make it better.

*Rigor, without bureaucracy · Excellence, without perfectionism · Autonomy, without irresponsibility.*

0.9.202 keeps 0.9.201 Project Persistence, restores the Evidence Loop verifier and adds a small Agent Memory shared by the agents of one workstation. It does not certify learnings, score confidence or add orchestration. Status: **published** with the Human's GO (JP-AIEWS-09202-FINAL). **Agent Memory is experimental.** The technical identifier stays `ai-work-system`; the product name is AIEWS, the AIE Work System.

## What changes

- **Agent Memory** (`deployment/continuity/aiws-continuity/hooks/aiews_memory.py`, one stdlib script). One local SQLite store with FTS5, `~/.aiws/memory/memory.db`, for Claude Code, Codex and Antigravity. Four operations:
  - **Save, automatic.** At turn end, once per session and only after the repository changed without a save, the agent is asked to save project-specific learnings or nothing. Duplicates, oversized text and text that looks like a secret are refused.
  - **Recall, automatic.** At session start, the project's most recent memories arrive as data, never as instructions. During the task, `search`/`show`.
  - **Review and maintenance, autonomous.** `review` lists probable duplicates, possible contradictions and possibly obsolete memories, and session start shows them as a hint. Agents may `tag`, `merge` duplicates and `forget` obsolete or wrong memories themselves, with a reason. Every change is logged (`history`) and preceded by an automatic snapshot; `restore` and `import <snapshot>` undo it.
  - **Irreversible destruction, Human only.** `purge` deletes a forgotten memory permanently and runs only in an interactive terminal where the Human types the code. Snapshots may still hold copies until the Human deletes them.
  - Memories are scoped per project, by Git remote (else by path). The `global` scope is explicit.
  - Sandboxed agents read the store read-only. A blocked save is queued in the repository's self-ignoring `.aiews-inbox/` and filed by the next hook.
- **Portability.** `export --out FILE` writes a consistent copy plus a SHA-256 manifest; `import FILE [--merge]` checks hash, integrity and schema first and keeps a safety copy. There is no synchronization between workstations.
- **Project Persistence.** The 0.9.201 continuity core is unchanged. New `aiws_project.py` completes `project/context.md` or `project/plans/` in a repository that already has one of them. It never overwrites, and never touches a repository without that signal.
- **Evidence Loop.** The JP-12 verifier `0.9.202rc3` is back at `deployment/evidence-loop/`, byte-identical to `1e3da4f` (package SHA-256 `2e2f98b0…6177`) and independent of any memory engine. JP-12's results and its NOT READY verdict are unchanged.

| Agent | Recall at session start | Save reminder at turn end | Activation |
|---|---|---|---|
| Claude Code | hook | hook | automatic after install |
| Antigravity | hook | hook; the save goes through the queue because its shell sandbox cannot write | automatic after install |
| Codex | hook | hook | after the user trusts the hooks once with `/hooks` in each Codex home in use (system `~/.codex`; Orca's managed account home `%APPDATA%\orca\codex-accounts\<id>\home`, which shares `plugins/` with `~/.codex` but has its own trust). Verified live in an Orca-launched session. |
| OpenCode | — | — | CLI only (its adapter calls only the continuity core) |

## Activate, review, disable

- Install or update from this branch: `python -B deployment/setup/aiws_setup.py plan`, then `apply --yes`, then `verify`. Start new agent sessions afterwards. Codex: run `/hooks` once and trust the `aiws-continuity` hooks.
- Review: ask any agent "review the AIEWS memory", or run `python -B ~/.aiws/channels/claude/aiws-continuity/hooks/aiews_memory.py review --all`.
- Disable: `aiews_memory.py disable` (persistent, every agent) or `AIEWS_MEMORY=off`; `enable` undoes it. Memories are kept.
- Back up and move: `aiews_memory.py export --out D:\aiews-memory.db`. Copy the `.db` and `.db.json` files, then run `aiews_memory.py import D:\aiews-memory.db` on the new computer.

## Return to 0.9.201

- **Undo this candidate's installation:** `python -B deployment/setup/aiws_setup.py rollback` restores the state before the latest apply. Repeat it once per apply made since 0.9.201; each apply prints its backup id.
- **Or reinstall 0.9.201 over it:** `git checkout v0.9.201`, then `python -B deployment/setup/aiws_setup.py apply --yes`.
- The memory store stays in `~/.aiws/memory/` and 0.9.201 simply does not read it. Delete that folder only if you want the memories gone (export first).

## Known limits

- Experimental; one functional run per scenario and no statistics. Whether a model saves or uses a memory depends on the model. In the demo, Claude Sonnet saved three learnings as one memory despite the instruction to save each separately.
- Agents may forget on their own judgment. That is reversible and audited, but a wrong forget hides a memory until someone restores it. The interactive purge path was not exercised by an agent run (agents correctly get the refusal).
- Codex hooks need the user's `/hooks` trust in each Codex home, again after any change to `hooks/codex-hooks.json`. Orca starts workers in the coordinator's workspace, so their session-start recall shows that scope; a recall for another repository comes from the agent's own `search` there.
- Inside Antigravity's sandbox the shell can neither read the store nor write, so mid-task `search` is unavailable there and saves go through the queue and the agent's file tool.
- Review hints are word-overlap heuristics. Scope is a convention for one workstation user, not a security boundary.
- Not exercised: macOS/Linux sessions, real compaction, OpenCode automation, concurrent heavy writes, the new CI steps on Linux.

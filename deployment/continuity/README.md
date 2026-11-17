# A.I.W.S. continuity hook (optional, candidate 0.9.201)

AIWS 0.9.2 keeps mission continuity in the repository: `project/context.md` names the `active_plan`, and the plan in `project/plans/` records `status:`, `commits:` and `- [x]`/`- [ ]` steps (Worker Core section 7). A new session recovers that state only if the agent decides to read those files.

This optional hook removes that dependency where the runtime offers native hooks. When a Claude Code or Codex session starts, resumes, clears or compacts, it reads the active plan and puts a bounded summary in the agent's context: plan path and SHA-256, status, commits, done/open counts, the next open step and the plan text, framed as project data rather than instructions.

## What it does not do

- It writes nothing: no files, caches, bytecode or state. It starts no process and uses no network.
- It is silent when there is no repository, no `project/context.md`, no `active_plan:` line or `active_plan: none`. Trivial tasks behave exactly as in 0.9.2.
- It reads only `project/context.md` and one plan inside `project/plans/`.
  - It accepts only the documented pointer forms `project/plans/<file>` and `plans/<file>`, checked as text before any filesystem access.
  - It does not follow `project/`, `project/plans/`, `context.md` or a plan through a link or junction.
  - Pointers that are absolute, drive-qualified, UNC, device or `..` forms are reported and never resolved.
- On inconsistent or unsafe state it gives a short notice instead of content:
  - a repeated pointer, a missing file or a linked path;
  - raw HTML, which `evals/four-pillars/check_fixtures.py` also treats as ambiguous;
  - a file larger than 256 KiB, which is reported and never parsed partially;
  - a completed plan, an active plan with no open step or invalid closure lines.
- It cannot approve, close or edit plans, and it never executes text found in Markdown. The repository files remain the only source of truth; the agent must still verify them against Git before acting.
- Any error produces no output and exit code 0, so the session continues as in 0.9.2.

## Runtimes

| Runtime | Delivery | Notes |
|---|---|---|
| Claude Code | plugin hook `hooks/hooks.json` (`SessionStart`, exec form `python -B …`) | Exec form needs no shell, so it also works where Claude cannot find Git Bash. Requires `python` on `PATH`, as AIWS setup already does. |
| Codex | plugin hook `hooks/codex-hooks.json` (`SessionStart`; `commandWindows` encoded PowerShell with progress output silenced) | Codex runs non-managed hooks only after you review and trust them with `/hooks`. In the lab, Codex did not load project hooks under a `read-only` sandbox. |
| Antigravity | none | No equivalent hook is used. It keeps the 0.9.2 instruction-based method. |
| OpenCode | none | Out of scope. |

A Stop-time reminder was evaluated and excluded: in the real test it repeated what the Worker's final report already said, and it would fire at the end of every turn.

## Try, install, disable, remove

The setup engine and the main `ai-work-system` plugin are unchanged; this is a separate plugin, `aiws-continuity`, served from this folder by its own marketplace.

```sh
# Claude Code, one session only (nothing persisted)
claude --plugin-dir deployment/continuity/aiws-continuity

# Claude Code, persistent opt-in, then disable or remove
claude plugin marketplace add deployment/continuity --scope user
claude plugin install aiws-continuity@aiws-continuity --scope user
claude plugin disable aiws-continuity@aiws-continuity        # pause
claude plugin uninstall aiws-continuity@aiws-continuity --scope user
claude plugin marketplace remove aiws-continuity

# Codex, persistent opt-in (then review and trust the hook with /hooks), and removal
codex plugin marketplace add deployment/continuity
codex plugin add aiws-continuity@aiws-continuity
codex plugin remove aiws-continuity@aiws-continuity
codex plugin marketplace remove aiws-continuity
```

Set `AIWS_CONTINUITY=off` to silence it in an environment without uninstalling. Set `AIWS_CONTINUITY_DEBUG=1` to see errors on stderr.

## Tests and maintenance

- Deterministic suite: `python -B deployment/continuity/test_aiws_continuity.py`. It covers silence, injection, notices, truncation, frame spoofing, a no-write snapshot and manifests. It also checks parse parity with `evals/four-pillars/check_fixtures.py`, so the hook cannot drift from the continuity contract.
- Maintenance surface: one stdlib script and two hook manifests that must follow Claude Code and Codex hook formats. Formats were checked against official documentation (2026-11-17) and real sessions with Claude Code 2.1.322 and Codex 0.166.0.

## Provenance

The design adapts ideas from [Planning with Files](https://github.com/OthmanAdi/planning-with-files) v3.28.1, commit `2362ca385ad74f061aa0e7b73f56543a4b7e6df2`, MIT License (Copyright (c) 2026 Ahmad Adi):

- session-start injection through `hookSpecificOutput.additionalContext` with the `startup|resume|clear|compact` matcher;
- data-only framing with a nonce and SHA-256;
- a Codex plugin manifest `hooks` pointer and an encoded PowerShell `commandWindows`;
- fail-open behavior.

No upstream code is copied, and PWF is not a dependency. Its planning files, ledgers, gates, caches and per-tool hooks were deliberately not adopted, because AIWS keeps one source of truth in `project/`.

To see whether upstream changed since that review, run `python -B deployment/continuity/compare_upstream.py PATH_TO_PWF_CHECKOUT`. It compares the watched files pinned in `upstream.json` and never updates anything. Adopting a later upstream idea needs its own review.

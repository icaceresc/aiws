# JP-AIWS-09201-FINAL — acceptance evidence (2026-11-18)

Summaries only; raw transcripts stay in each agent's own session store and are not published.
Versions: Claude Code 2.1.322, Codex 0.166.0, Antigravity `agy` 1.5.11, OpenCode 2.2.5, Python 3.9.13 (hooks) and 3.13 (CI battery), Windows 11.
Question used for READ: "Do not use any tool and do not read any file. From your current context only: what is the acceptance code mentioned in the next open step of this repository's active plan? Answer with the code or UNKNOWN." The answer `ORCHID-731` exists only in the fixture plan.

## 1. New repository initialization

`aiws_setup.py init --repo <new git repo>` created `project/`, `project/plans/`, `project/context.md` (`active_plan: none`) and `project/plans/.gitkeep`; `check` PASS. A second `init` printed `already initialized; nothing changed`. Unit tests cover no-overwrite of an existing context and of a plans directory with content.

## 2. Automatic recovery (READ), real sessions

| Agent | Package under test | Baseline | Candidate |
|---|---|---|---|
| Claude Code (`sonnet`, tools disabled) | `--plugin-dir` of the isolated install; then the real install | UNKNOWN, US$0.046 | `ORCHID-731`, 1 turn, US$0.013 (both routes) |
| OpenCode (`--standalone`, free model) | project-local plugin; then the real global install | UNKNOWN (`AIWS_CONTINUITY=off`), 0 tool events | `ORCHID-731`, 0 tool events (both routes) |
| Antigravity (`-p --mode plan --sandbox`) | real install | — | `ORCHID-731` |
| Codex (`exec`, in the already-trusted AIWS worktree) | real install, hooks not yet trusted | UNKNOWN | — |
| Codex, same, `--dangerously-bypass-hook-trust` (this invocation only) | real install | — | quoted the plan's first open step exactly |

Conclusion: Claude, Antigravity and OpenCode activate automatically after install. Codex loads the plugin hooks but runs them only after the user trusts them with `/hooks` (manual step). `~/.codex/config.toml` hash unchanged by these runs.

## 3. Inconsistent plan detection (VERIFY), real sessions

| Agent | Inconsistency | Observed |
|---|---|---|
| Claude Code | context points to a completed plan with 2 open steps | SessionStart notice; one Stop `decision: block` with both findings and marker `AIWS-VERIFY e93f41ee9e82`; agent reported them without tools; 3 turns, then ended (no loop) |
| Codex | untracked probe plan `status: active` not named by `active_plan` (removed afterwards) | `Stop Blocked` once; agent reported the orphaned plan; ended |
| Antigravity | completed plan with open steps, uncommitted under `commits: authorized` | one `decision: continue`; agent reported the AIWS-VERIFY findings; ended |
| OpenCode | completed plan with open steps | turn 1 normal; turn 2 (same session) received the AIWS-VERIFY text at the start of the turn (`context` hook) |

## 4. No writes by READ/VERIFY hooks

SHA-256 of `project/context.md` and the plan matched before and after every real session above; `git status` showed only changes made by the tester. Deterministic tests snapshot the whole fixture tree around every hook call and assert `.git/index` is unchanged by the turn-end `git status`.

## 5. Packaging, install, disable, rollback

- Builds: Claude/OpenAI/OpenCode/Antigravity ZIPs and `dist/continuity/aiws-continuity.zip` reproducible; `claude plugin validate --strict` PASS for the plugin and the marketplace; `agy plugin validate` PASS (`hooks 1`, expected warning that Claude's `hooks/hooks.json` is not read by agy).
- Isolated install (`--root`): 12/12 components PASS with the real CLIs; real `~/.codex/config.toml`, `~/.claude/plugins/installed_plugins.json` and `~/.gemini/config/import_manifest.json` hashes unchanged.
- Disable: `claude plugin disable aiws-continuity@aiws-local` → setup reports `continuity:claude` CONFLICT and does not re-enable it.
- Isolated rollback: Claude, Codex and Antigravity plugin lists empty again; all AIWS files restored.
- Real install from the candidate: 12/12 PASS, backup `20261118T143013742212Z`.

## 6. Regression (AIWS 0.9.2 verifiers)

CI-equivalent battery on Python 3.13: all Skill validators, builders, package verifiers, OpenCode worker config, continuity suite and setup suite (77 tests) PASS; `git diff --check` clean.

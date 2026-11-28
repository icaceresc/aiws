# AIEWS guard canary in a real Codex session (0.9.500 candidate, isolated home)

Result: **PASS in the real runtime.** A real `codex exec` session, with the candidate's hooks installed in an
isolated `CODEX_HOME` and trusted through Codex's own `/hooks` screen, called the AIEWS pre-tool hook; Codex logged
the hook's canary answer and the guard wrote one `canary` event with `runtime=codex`. This is a liveness control:
it shows the guard runs in Codex, not that it covers every command or shell path.

## Identities

| Item | Value |
|---|---|
| Candidate source | `release/0.9.500` at `9bcd99d` (installed with `aiews_setup.py`; plugin version string still 0.9.400) |
| Codex | codex-cli 0.172.0 (Windows 11); model shown by the TUI: GPT-6.2-Sol default |
| Test home | `<worktree>/scratch/tmp-d1-1aok/home` (setup `--root`), `CODEX_HOME` = `<root>/home/.codex`; deleted after the test |
| Authentication | the Human's own browser OAuth into the test home only (`cli_auth_credentials_store = "file"` set in that home's `config.toml` first); `codex logout` there afterwards |
| Date | 2026-11-28 UTC; canary event at 07:23:30Z |

## Steps and observations

1. `python -B tools/retain_previous_plugins.py -- python -B deployment/setup/aiews_setup.py --root scratch/tmp-d1-1aok --agents codex --yes install`
   → exit 0; `core`, `plugin`, `continuity` PASS; `trust:codex` MANUAL "3 of 3 aiews-continuity hooks not trusted
   for their current content". The usual home's `~/.codex/config.toml` hash was the same before and after.
2. `codex login status` in the test home: "Not logged in". Escalated; the Human chose to log in there (Orca item 53).
3. Before the login: `cli_auth_credentials_store = "file"` in the test home's `config.toml` (Codex 0.172 accepts
   `file|keyring|auto|ephemeral`), so the session lives only in that folder and not in the system keyring. The
   orchestrator started `codex login` in an Orca terminal with that `CODEX_HOME`; the Human completed the OAuth in
   the browser. Status afterwards: "Logged in using ChatGPT" (status only; no credential file was read).
4. Codex TUI started in a disposable repository inside the root. It asked to trust the folder (accepted: the test
   folder only), then "Hooks need review: 3 hooks are new or changed". `/hooks` review showed each hook with source
   `Plugin - aiews-continuity@aiews-local`: PreToolUse `hooks/aiews_guard.py pre-tool --runtime codex` (matcher
   `Bash|shell|local_shell|exec_command|unified_exec`, 5 s), SessionStart `hooks/aiews_hook.py session-start`
   ("Loading AIEWS context"), Stop `hooks/aiews_hook.py stop` ("Checking AIEWS project control"). Each was trusted
   with `t` on its own review screen.
5. Codex also offered to set up its Windows sandbox (administrator setup, or a weaker non-admin sandbox). Neither
   was chosen: the orchestrator quit and set the same mode the usual profile already uses (`[windows] sandbox =
   "elevated"`, already set up on this PC) in the test home's `config.toml`; no new sandbox was installed.
6. `aiews_setup.py --root <root> --agents codex verify`, run from an exact copy of `9bcd99d` (`git archive`): `trust:codex`
   PASS, "the 3 aiews-continuity hooks are trusted (recorded hashes match their content)". (Run from a later
   checkout the same verify says MANUAL, because `hooks/aiews_report.py` changed after `9bcd99d`: the content-bound
   trust works as C1 intends.)
7. `python -B evals/aiews-09500/guard-canary/live_canary.py --agent codex --work <root>/canary` from the same copy,
   with `CODEX_HOME` set to the test home: exit 0, `PASS`, 1 canary event. Non-sensitive excerpts:
   - Codex's own log line (stderr of `codex exec`): `ERROR codex_core::tools::router: error=Command blocked by PreToolUse hook: AIEWS guard liveness check: this is the expected response. The pre-tool hook is active.`
   - The agent's final message: "The AIEWS PreToolUse hook returned the expected canary response, confirming it is
     active. The command did not execute. No other commands were run."
   - Guard log of the canary's isolated `AIEWS_HOME`, fields `at`, `kind`, `rule`, `runtime` only:
     [`guard-events.jsonl`](guard-events.jsonl). The removed fields were `cwd` and `session`.
   - Usage of that turn: 52,018 input tokens (39,936 cached), 82 output tokens.
8. Cleanup: `codex logout` in the test home ("Successfully logged out", then "Not logged in", the test
   `auth.json` gone), the Orca terminal closed, the folder `scratch/tmp-d1-1aok` deleted. The usual profile's
   `~/.codex/auth.json` kept its modification time; its `config.toml` changed once during the mission, at 06:56 UTC,
   when Orca started this mission's Codex reviewer and Codex recorded trust for the reviewer's worktree, unrelated to
   the test home.

Incident: one `/quit` typed into the TUI through Git Bash arrived path-converted (`C:/Program Files/Git/quit`) and
Codex took it as a prompt. It answered "I'll stop here" with no tool call, in the test home and the disposable
repository.

## Runtime against fixture

| Evidence | Kind | What it proves |
|---|---|---|
| This README, steps 4 to 7 | real Codex runtime | Codex loads the candidate plugin's hooks, binds them to `/hooks` trust, calls the pre-tool hook on a shell call and honours its deny |
| `test_aiews_guard.py` canary cases (regression rows 9 to 11) | offline fixture | the hook's answer in Codex's payload shape, without Codex |
| `test_aiews_setup.py` trust cases (regression rows 1 to 3) | offline fixture | `trust:codex` reproduces Codex's content-bound approval |

Not shown: other Codex shell paths and tools, other Codex versions, the system or Orca-managed Codex homes (they keep
0.9.400), and whether the guard denies every policy case in Codex (the guard suite covers that offline).

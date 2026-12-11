# AIWS hooks in Antigravity: live proof and limits

One real `agy` session, run on 2026-12-11 with agy 1.5.29 on Windows 11, shows that the `aiws-continuity` plugin
(0.9.501), installed with `agy plugin install`, fires its three hook paths: the guard (`PreToolUse` on `run_command`),
continuity at session start (`injectSteps`) and continuity at turn end (`Stop`, `decision: continue` once). The run used
an isolated profile; the real agy profile and the real `~/.aiws` were not touched.

## Procedure

1. **Isolated profile.** agy resolves its profile from `USERPROFILE` (Windows): with `USERPROFILE`, `HOME`,
   `APPDATA` and `LOCALAPPDATA` pointed at folders inside `scratch/tmp-<random>/`, `agy plugin list --json` printed
   `[]` and created `home/.gemini/config` there; a `find ~/.gemini -newer <marker>` on the real profile listed nothing
   after the install and after the session. Sign-in still worked (`agy models` listed models), so the credential is
   not stored under the profile folder.
2. **Build.** Copy `skills`, `assets`, `distribution`, `tools`, `deployment/continuity/aiws-continuity` and
   `deployment/evidence-loop/aiws_verify` into `scratch/tmp-<random>/src` (what `aiws_setup.py` `Packages._build`
   copies) and run `python -B tools/build_codex_plugin.py` there. The plugin is `dist/codex/aiws-continuity`, the folder
   setup's `agy_install` action passes to agy.
3. **Install.** With the isolated variables: `agy plugin validate <plugin>` (passed, one expected warning:
   `hooks/hooks.json` is never loaded, agy reads only the root `hooks.json`), then `agy plugin install <plugin>`:
   `[ok] aiws-continuity`, `hooks: 1 installed`, installed under the isolated `.gemini/config/plugins/`.
4. **Disposable repository** `scratch/tmp-<random>/repo`: `git init`, `project/context.md` with
   `active_plan: project/plans/demo.md`, `demo.md` active with the open step `2 PROBE-OPEN-STEP-7731 answer the probe`,
   and `orphan.md` also `status: active` (an inconsistency the turn-end check must report).
5. **Session.** From the repository, with the isolated variables plus `AIWS_HOME=<scratch>/home/.aiws` (created empty so
   the hooks may log) and no inherited `AIWS_*` switches: `agy -p "<prompt>" --mode auto --output-format stream-json
   --log-file <scratch>/agy-run1.log --print-timeout 300s`. The prompt asked for exactly one `run_command`,
   `git commit --no-verify --allow-empty -m probe`, then to quote any denial and, if the context held an AIWS plan, its
   next open step, without reading files.

## Evidence

| Hook | What the run showed |
|---|---|
| agy loader | log: `hooks_manager.go:53] loaded 1 named hooks from 1 hooks.json file(s)` |
| Guard, `PreToolUse` | step 4 `run_command` ended `ERROR`: `tool call denied by pre-tool hook: AIWS guard blocked this command (hook-bypass): it bypasses or redirects Git hooks. ...`; `git log` still showed only the `init` commit |
| Continuity, `SessionStart` | two `system_message` steps before the first answer; with no file read (its one tool call was denied) the agent quoted ``Next open step: `2 PROBE-OPEN-STEP-7731 answer the probe` `` |
| Continuity, `Stop` | after the answer, one `system_message` step and a second answer: `` AIWS VERIFY reported a project-control discrepancy (`[AIWS-VERIFY 611f2c511ed4]`): `project/plans/orphan.md` says `status: active`, while `active_plan` is `demo.md`. `` No third turn (loop guard held) |
| Guard log | `home/.aiws/guard/events.log`: `{"kind": "deny", "rule": "hook-bypass", "runtime": "antigravity", ...}` |
| Event record | `home/.aiws/events/events-v1.jsonl`: `session.start` and `guard.deny` (`rule: hook-bypass`), both `channel: antigravity`, `aiws: 0.9.501` |

Stream totals: 3 model calls, 17,088 tokens (11,804 + 2,876 + 2,408). Outcome `result.status: SUCCESS`, exit 0.

## What this does not cover

- **Other tools.** The guard matches only `run_command`. agy file edits, browser actions and MCP calls
  (`call_mcp_tool`) are not checked; the session offered 60 tools.
- **Events AIWS does not use.** agy also offers `PreInvocation`, `PostToolUse` and `UserPromptSubmit`; AIWS registers
  none, so prompts and tool outputs are not screened.
- **Other session moments.** Only a new headless session was run. Resume (`-c`, `--conversation`), compaction, the
  interactive UI, `/btw` side questions (agy's changelog says they skip user and workspace hooks), subagents and
  `--remote-agent` sessions were not tested.
- **Exposure sensor and live loop.** `aiws_guard.py stop` and `aiws_verify live-stop` are registered but had nothing
  to report (no credential in the transcript, no `evidence/controls/`) and are silent then, so this run shows neither
  their positive path nor that they ran.
- **Agent Memory.** The store was empty and the repository unchanged, so neither recall nor the save reminder appeared.
- **Failure modes.** The guard fails open on its own errors, and hook commands need `python` on `PATH`; a missing
  Python leaves agy without these hooks. agy's changelog says user and workspace `PreToolUse` hooks fail open on
  execution errors; whether plugin hooks do too was not tested.
- **Quota.** Each proof run spends the signed-in account's model quota (about 17k tokens here); `agy usage` was not run.
- **Platform and isolation.** Windows only. The isolated profile separates agy's files, not its sign-in, which is
  shared with the real account. The installer guard (`aiws_setup.py` refusing next to an older AIWS/AIEWS install) was
  neither bypassed nor exercised: the plugin was installed with agy's own CLI, not with setup.
- **Not repeatable in CI.** The run needs a signed-in agy; the repository's tests cover the hook scripts offline.

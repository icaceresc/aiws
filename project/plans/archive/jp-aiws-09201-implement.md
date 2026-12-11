# JP-AIWS-09201-IMPLEMENT — Project Persistence Automation (candidate 0.9.201)

status: completed
commits: authorized

Human decision: Option C from JP-AIWS-09201 (keep `project/`, add light automation inspired by Planning with Files). Candidate only: no merge to main, push, tag, release, plugin update or global installation. Local commits on `candidate/aiws-09201` are authorized. At most two focused corrections per real-test route.

## Fixed behavior (gate before code)

One stdlib Python script, `deployment/continuity/aiws-continuity/hooks/aiws_continuity.py`, shared by Claude Code and Codex, read-only.

- `session-start` (matcher `startup|resume|clear|compact`): find the repository root by walking up from the payload `cwd` (fallback: process cwd) to a `.git` entry; read `project/context.md`; take its single `active_plan:` line outside code fences. Missing context, missing line or `none` emits nothing. Resolve the pointer the same way `evals/four-pillars/check_continuity.py` does (`project/plans/x.md` or `plans/x.md`, parent must be `project/plans/`). Emit `hookSpecificOutput.additionalContext` (`hookEventName: SessionStart`) with a summary (status, commits, done/open counts, next open step) and the bounded plan text, framed as project data with a random nonce and the plan's SHA-256. Total output stays under Claude's 10,000-character cap; truncation is declared.
- Inconsistencies (repeated `active_plan`, pointer outside `project/plans/`, missing file, plan not `status: active`, active plan without open steps, invalid closure lines) emit only a short notice naming the problem, never content outside `project/plans/`.
- `stop` (optional, adopted only if a small real test shows value): when the active plan is valid and has open steps, emit `{"systemMessage": ...}` informing the user; never `decision: block`; silent when `stop_hook_active` is true.
- Always exit 0 with empty output on any error; never write, create caches or bytecode; no network, no subprocess, no environment dumps. `AIWS_CONTINUITY=off` disables it.
- Delivery: an optional plugin folder with Claude (`.claude-plugin/`, `hooks/hooks.json`) and Codex (`.codex-plugin/`, `hooks/codex-hooks.json`) manifests. The setup engine and the main AIWS plugin stay unchanged. Antigravity keeps the instruction-based method.

## Tests fixed before code

Deterministic: no repo/context/pointer/`none` silent; valid plan injected (both runtimes); duplicate pointer, escape, missing file, completed plan, no open step and invalid lines produce notices; fenced steps ignored; truncation bound; nonce frame not spoofable; stop notice shape and silence rules; malformed stdin; kill switch; no file written (tree hash before/after); parity with `check_fixtures.parse_plan`; manifests reference existing files. Real: fresh Claude session (tools disabled, so recall can only come from injection) with candidate vs baseline; same for Codex if authorized execution works; no-plan session silent. Regression: setup, package, distribution and continuity suites equal to baseline; Worker Core untouched.

## Steps

- [x] Verify sources: JP-09201 evidence (lab/pwf-09201 ff10bd4); PWF 2362ca3 hooks.json, claude-hook.sh, codex-hooks.json, .codex-plugin, run_sh.py, stop.py, inject-plan.py and MIT license reviewed; official docs confirm SessionStart `hookSpecificOutput.additionalContext` in both runtimes, Codex Stop requires JSON, Claude caps context at 10,000 characters; CI-equivalent baseline on main recorded in `evals/archive/aiws-09201/evidence/ci-baseline-main.txt`.
- [x] Implement the hook script, plugin manifests, README with provenance and upstream comparison, and deterministic tests: `deployment/continuity/`; 14 tests OK on Python 3.9.13 and 3.13.
- [x] Real tests: Claude forgetting case baseline UNKNOWN vs candidate full recall (ORCHID-731), no-plan hook output 0 bytes, read-only tools 5 tool calls/US$0.116 vs 0/US$0.057; Codex baseline UNKNOWN vs candidate full recall with 0 commands. Two corrections per route used (Claude: exec form; Codex: CLIXML silenced and workspace-write sandbox). Stop notice fired correctly but duplicated the Worker report: excluded. Isolated official install/uninstall PASS for both CLIs. Codex trust-entry incident recorded in `evals/archive/aiws-09201/REPORT.md`.
- [x] Regression suites equal to baseline; independent review of the diff by a non-author Worker; fixes: CI-equivalent battery equals main and all four distribution ZIPs are byte-identical; Python 3.13 setup 67 and continuity scorers 45 OK on both sides (`evals/archive/aiws-09201/evidence/ci-*.txt`). Codex gpt-6.1-sol/high review: CHANGES REQUESTED twice (4 + 1 majors: link/junction confinement, UNC before resolve, HTML ambiguity, oversized prefix, link guards that followed links), fixed in 4e5494e and f184e51, then APPROVE; 23 deterministic tests (2 Windows privilege skips); real Claude and Codex sessions repeated on the final script with the same recall.
- [x] Human demo (before/after) and evidence; close plan and context; verify Git, plan and Worker release: `evals/archive/aiws-09201/demo.html` and `REPORT.md`; reviewer dispatches ctx_e632ea1a32c9, ctx_4ad8fdd0e913 and ctx_903d8d23eabd released and exited.

Pending outside this mission's DONE: the Human's acceptance, rejection or adjustment of candidate 0.9.201; any merge, release or installation; and the Human decision on removing the three synthetic-directory Codex trust entries recorded in `evals/archive/aiws-09201/REPORT.md`.

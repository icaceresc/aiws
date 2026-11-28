# Step 5 — one local record of what the controls did (JP-AIEWS-09500)

Acceptance (proposal, step 5): a scripted fixture produces at least one event of each kind; a test proves no event
holds a command, an output or a credential value; the schema is one page in `deployment/continuity/README.md` with a
version field; `bench_guard.py`, run before and after on the same machine, shows the guard's subprocess p50 within
15%. Writers only: no reader, no change in AIEWS Monitor.

## Gate A2 (before code)

Schema v1 proposed to the Strategic Companion through `ask` and approved with adjustments before any code
(2026-11-28, Orca run of item #54): no session or task identifier; closed lists with strict ASCII; emitters pass
reduced metadata, never the raw payload; counts above range documented (here: saturating); append and rotation in one
local, non-blocking critical section on every OS, dropping only the event whose writer finds the lock taken; a
concurrency test; short writes and disk errors without changing a control's result; `guard/events.log`, its dedupe
and every control's verdict and output kept; integration only from the distribution's own path, the standalone
Evidence Loop keeping its dependencies; no new `AIEWS_EVENTS` switch; the p50 of the same benchmark, covering a path
that writes events besides allow. The final schema is the README section "Local event record (0.9.500, schema v1)".

## What changed

| File | Change |
|---|---|
| `deployment/continuity/aiews-continuity/hooks/aiews_events.py` | New writer: schema v1, closed validation (`build`, `valid`, whole-string formats), lock, rotation, torn-line guard, link checks on every ancestor and bound to the opened file, never raises |
| `.../hooks/aiews_guard.py` | `note()` after a deny, the canary answer and an exposure (count only); `events_writer()` loads the writer by its exact path; `guard/events.log` unchanged |
| `.../hooks/aiews_report.py` | `report.verdict` with counts per level, after printing the result (CLI only), writer loaded by path |
| `.../hooks/aiews_continuity.py`, `.../hooks/aiews_hook.py` | `session.start` after the answer (Antigravity; Claude Code and Codex through the continuity core's loader); none while `AIEWS_CONTINUITY=off` |
| `deployment/evidence-loop/aiews_verify/live.py`, `__main__.py` | `loop.verdict`: at turn end by the parent after the check returned and the notice is decided, with the agent's channel; at pre-commit after the gate's answer; loaded by exact path only when packaged |
| `tools/build_continuity_plugin.py`, `deployment/setup/aiews_setup.py` | the new file in the package allowlist and in Codex's cache check |
| `deployment/continuity/test_aiews_events.py` (new), `.github/workflows/aiews-checks.yml` | tests, run in CI |
| `deployment/continuity/test_aiews_continuity.py` | test processes point `AIEWS_HOME` at an absent folder, never the real home |
| `deployment/continuity/README.md` | the schema page and the test line |

## Evidence

`python -B deployment/continuity/test_aiews_events.py` (12 tests, OK; Windows 11, Python 3.13.11):

- **Every kind from its real emitter** (`test_every_kind_from_its_emitter_and_nothing_it_must_not_hold`): guard deny
  (`git commit --no-verify`, Codex shape), canary (Claude shape), exposure (Antigravity stop with a fake credential in
  the environment and the transcript), report check PASS on a two-commit fixture, the live loop from the packaged
  layout (Antigravity's turn-end entry, and the pre-commit call `--staged --brief`; a plain `live-check` records
  nothing), session start through `aiews_hook.py` (Codex) and `aiews_continuity.py` (Antigravity). The record holds
  exactly these 8 events, each valid against schema v1:

  ```text
  guard.deny codex rule=hook-bypass | guard.canary claude | guard.exposure antigravity vars=1 notified=true
  report.verdict cli PASS fail=0 review=0 | loop.verdict antigravity SKIP turn-end | loop.verdict cli SKIP pre-commit
  session.start codex | session.start antigravity
  ```

- **Exclusion.** The fixture puts sentinels in every place a value could leak from: the command text, the session id,
  the working-directory path, the transcript text, the credential variable's name and value, the temporary folder and
  the user's home path. None appears in the record's bytes (also with escaped or forward-slash path forms); the record
  is ASCII and does not even hold the denied command's verb. The guard's own log still records its fields.
- **Schema.** `Schema.test_closed_fields_enums_and_saturating_counters`: a free-text rule, an extra or missing field,
  a count below range, a bool for an int and the reverse, a lowercase verdict and an unknown kind are refused; 100,000
  credential variables saturate at 4096; a reader's `valid()` refuses extra fields, reordered fields, `v: true`, a
  prerelease version and a bad time; a version or time with a trailing newline is refused.
- **Loaded by path only.** A module named `aiews_events` that prints on import, put first on `PYTHONPATH`, never runs:
  the guard's answer is byte-identical and both events come from the real writer; a hooks folder without the writer
  answers the same and records nothing.
- **Failure never changes a control.** With the record's folder replaced by a file, and with an absent AIEWS home, the
  guard's exit code, stdout and stderr are byte-identical to the healthy run; the report check's output too; an absent
  home is never created.
- **Standalone Evidence Loop** (`deployment/evidence-loop/aiews_verify/__main__.py live-check --staged --brief`,
  isolated): exit 0 and no record folder.
- **Writer.** A junction as the record folder, or as a parent of the AIEWS home, is never written through; a record
  file with a second hard link is refused and the other link is unchanged; a folder created by another writer is used;
  a held lock makes another process return False at once (not blocked); a torn last line stays apart and a reader keeps
  only the valid event. A paused continuity (`AIEWS_CONTINUITY=off`) records no session start on any entry.
- **Concurrency** (`test_concurrent_writers_keep_whole_lines_and_rotation_keeps_the_limit`, limit lowered to 4,096
  bytes): 60 events without contention force a rotation; then 8 processes x 150 events; both files stay at or under
  the limit, end with a newline, and every kept line is a whole, valid event.

Residual window: the checks are bound to the opened files (`fstat` against `lstat`), and rotation renames directory
entries without following links, but a folder on the path could still be swapped for a junction between its check and
the open. Doing that needs write access to the AIEWS home, which already holds the hook code AIEWS runs, so it adds no
new capability to an attacker.

### Event loss (measured, by design)

| Scenario (Windows 11, this PC) | Attempted | Written |
|---|---:|---:|
| 1 process, 300 events in a loop | 300 | 300 |
| 2 processes, 150 each in tight loops | 300 | 22 |
| 8 processes, 150 each in tight loops | 1,200 | 57-58 |
| 10 bursts of 2 processes, 1 event each, same start instant | 20 | 10 |
| 10 bursts of 8 processes, 1 event each, same start instant | 80 | 10 |

One write takes about 6 to 10 ms on this PC (two file opens, lock, append, unlock). Under the approved contract a
writer that meets the lock drops its own event, so processes that write within the same few milliseconds keep one
event per burst. Hooks write one event per process and rarely at the same instant, but agents started together
(several Orca workers at once) can lose `session.start` events. A bounded wait would recover them; it changes the
"non-blocking" contract and is left as a decision (below). (Measured before review round 1; the round added checks
but not waits, so the loss pattern is the same.)

### Guard benchmark (same machine, same benchmark, before and after)

`python -B evals/aiews-09400/s1-guards/bench_guard.py 60`, run from two scratch copies (base `release/0.9.500`
`642d061`'s hooks; the candidate's hooks after review round 1), five rounds interleaved base/candidate, p50 in ms. The
denied path writes an event in the candidate (its bench home exists), so it is the path that writes events.

| Path | Base r1-r5 | Candidate r1-r5 | Median base → candidate | Change |
|---|---|---|---|---:|
| bare `python -c pass` | 33.7 / 33.4 / 33.5 / 31.4 / 32.2 | 33.2 / 33.5 / 33.3 / 32.4 / 31.9 | 33.4 → 33.2 | -0.6% |
| allowed command | 66.1 / 65.9 / 65.7 / 62.7 / 63.2 | 66.5 / 65.9 / 66.1 / 63.5 / 62.4 | 65.7 → 65.9 | +0.3% |
| denied command (writes an event) | 76.8 / 75.1 / 75.2 / 72.2 / 71.7 | 88.5 / 88.8 / 86.0 / 85.1 / 84.5 | 75.1 → 86.0 | +14.5% |
| allowed 200-line heredoc | 66.2 / 66.1 / 66.6 / 63.2 / 62.8 | 66.6 / 66.1 / 63.2 / 63.2 / 63.1 | 66.1 → 63.2 | -4.4% |

Within the 15% of the proposal, **with little margin on the path that writes**: about 11 ms more per denial (writer
load about 3 ms, one locked append about 8 to 10 ms on Windows, measured in process). The allowed path, the one every
shell command takes, does not load the writer and stays within the run-to-run spread. Before review round 1 the same
benchmark (40 runs, 3 rounds) gave +11.7%; the reviewer's own run on its checkout gave +17.9% on the denied path,
above the bound. Limits: one machine, warm disk cache, a few rounds; denials are rare events (a policy hit), not the
per-command cost.

## Not done (out of scope)

No reader and no change in AIEWS Monitor's repository. No live agent session wrote to the real home: the candidate is
not installed; the fixtures use isolated homes. Two runs from this branch's checkout wrote into the real
`~/.aiews/events` and were removed (only what they created): a test that passed an empty `AIEWS_HOME` (fixed; the
module now asserts the real folder is unchanged) and one report check of this PR run from the candidate's code (one
`report.verdict` line); report checks now run from a copy of the script without the writer beside it until install.

## Decisions for later

- A bounded wait for the lock (for example up to 50 ms) to keep simultaneous `session.start` events; it would change
  the approved non-blocking contract (A2).
- The cost of one event on Windows (about 11 ms per denial): a cheaper writer (one file instead of lock plus data)
  would change the approved critical section (A2).
- A stable task id for Monitor needs a verified source in the hook's environment (none today).

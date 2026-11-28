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
| `deployment/continuity/aiews-continuity/hooks/aiews_events.py` | New writer: schema v1, closed validation (`build`, `valid`), lock, rotation, torn-line guard, never raises |
| `.../hooks/aiews_guard.py` | `note()` after a deny, the canary answer and an exposure (count only); `guard/events.log` unchanged |
| `.../hooks/aiews_report.py` | `report.verdict` with counts per level, after printing the result (CLI only) |
| `.../hooks/aiews_hook.py`, `.../hooks/aiews_continuity.py` | `session.start` after the answer (Claude Code and Codex; Antigravity) |
| `deployment/evidence-loop/aiews_verify/__main__.py` | `loop.verdict` from `live-check`, loading `../aiews_events.py` by exact path only when packaged |
| `tools/build_continuity_plugin.py`, `deployment/setup/aiews_setup.py` | the new file in the package allowlist and in Codex's cache check |
| `deployment/continuity/test_aiews_events.py` (new), `.github/workflows/aiews-checks.yml` | tests, run in CI |
| `deployment/continuity/test_aiews_continuity.py` | test processes point `AIEWS_HOME` at an absent folder, never the real home |
| `deployment/continuity/README.md` | the schema page and the test line |

## Evidence

`python -B deployment/continuity/test_aiews_events.py` (8 tests, OK; Windows 11, Python 3.13.11):

- **Every kind from its real emitter** (`test_every_kind_from_its_emitter_and_nothing_it_must_not_hold`): guard deny
  (`git commit --no-verify`, Codex shape), canary (Claude shape), exposure (Antigravity stop with a fake credential in
  the environment and the transcript), report check PASS on a two-commit fixture, live-loop SKIP from the packaged
  layout for `--worktree` and `--staged`, session start through `aiews_hook.py` (Codex) and `aiews_continuity.py`
  (Antigravity). The record holds exactly these 8 events, each valid against schema v1:

  ```text
  guard.deny codex rule=hook-bypass | guard.canary claude | guard.exposure antigravity vars=1 notified=true
  report.verdict cli PASS fail=0 review=0 | loop.verdict unknown SKIP turn-end | loop.verdict cli SKIP pre-commit
  session.start codex | session.start antigravity
  ```

- **Exclusion.** The fixture puts sentinels in every place a value could leak from: the command text, the session id,
  the working-directory path, the transcript text, the credential variable's name and value, the temporary folder and
  the user's home path. None appears in the record's bytes (also with escaped or forward-slash path forms); the record
  is ASCII and does not even hold the denied command's verb. The guard's own log still records its fields.
- **Schema.** `Schema.test_closed_fields_enums_and_saturating_counters`: a free-text rule, an extra or missing field,
  a count below range, a bool for an int and the reverse, a lowercase verdict and an unknown kind are refused; 100,000
  credential variables saturate at 4096; a reader's `valid()` refuses extra fields, reordered fields, `v: true`, a
  prerelease version and a bad time.
- **Failure never changes a control.** With the record's folder replaced by a file, and with an absent AIEWS home, the
  guard's exit code, stdout and stderr are byte-identical to the healthy run; the report check's output too; an absent
  home is never created.
- **Standalone Evidence Loop** (`deployment/evidence-loop/aiews_verify/__main__.py live-check`, isolated): exit 0 and
  no record folder.
- **Writer.** A junction as the record folder is never written through; a held lock makes another process return
  False at once (not blocked); a torn last line stays apart and a reader keeps only the valid event.
- **Concurrency** (`test_concurrent_writers_keep_whole_lines_and_rotation_keeps_the_limit`, limit lowered to 4,096
  bytes): 8 processes x 150 events; both files stay at or under the limit, end with a newline, and every kept line is a
  whole, valid event.

### Event loss (measured, by design)

| Scenario (Windows 11, this PC) | Attempted | Written |
|---|---:|---:|
| 1 process, 300 events in a loop | 300 | 300 |
| 2 processes, 150 each in tight loops | 300 | 22 |
| 8 processes, 150 each in tight loops | 1,200 | 57-58 |
| 10 bursts of 2 processes, 1 event each, same start instant | 20 | 10 |
| 10 bursts of 8 processes, 1 event each, same start instant | 80 | 10 |

One write takes about 6 ms on this PC (open, lock, stat, append, unlock; measured 5.8 ms per event in a loop). Under
the approved contract a writer that meets the lock drops its own event, so processes that write within the same few
milliseconds keep one event per burst. Hooks write one event per process and rarely at the same instant, but agents
started together (several Orca workers at once) can lose `session.start` events. A bounded wait would recover them; it
changes the "non-blocking" contract and is left as a decision (below).

### Guard benchmark (same machine, same benchmark, before and after)

`python -B evals/aiews-09400/s1-guards/bench_guard.py 40`, run from two scratch copies (base `release/0.9.500`
`642d061`'s hooks; the candidate's hooks with the record), three rounds interleaved base/candidate, p50 in ms. The
denied path writes an event in the candidate (its bench home exists), so it is the path that writes events.

| Path | Base r1 / r2 / r3 | Candidate r1 / r2 / r3 | Median base → candidate | Change |
|---|---|---|---|---:|
| bare `python -c pass` | 32.0 / 31.7 / 32.2 | 31.8 / 34.1 / 32.0 | 32.0 → 32.0 | 0% |
| allowed command | 62.6 / 62.7 / 63.9 | 62.5 / 64.1 / 65.7 | 62.7 → 64.1 | +2.2% |
| denied command (writes an event) | 71.7 / 71.5 / 73.5 | 80.1 / 79.3 / 80.9 | 71.7 → 80.1 | +11.7% |
| allowed 200-line heredoc | 62.9 / 64.8 / 63.3 | 64.1 / 66.9 / 63.0 | 63.3 → 64.1 | +1.3% |

All within the 15% of the proposal. The allowed path does not import the writer; its difference is within the run-to-run
spread (the bare interpreter moved by 2 ms between rounds). The denied path pays the import and one locked append.
Limits: 40 runs per path, one machine, a warm disk cache; the p95 of the denied path went from 74.5-79.3 to 86.7-91.8 ms.

## Not done (out of scope)

No reader and no change in AIEWS Monitor's repository. No live agent session wrote to the real home: the candidate is
not installed; the fixtures use isolated homes. A test run while writing this step wrote two `report.verdict` lines
into the real `~/.aiews/events` (a test passed an empty `AIEWS_HOME`, which means the default home); the test was
fixed, the module now asserts the real folder is unchanged, and the folder this test created (two lines and an empty
lock file, nothing else) was removed.

## Decisions for later

- A bounded wait for the lock (for example up to 50 ms) to keep simultaneous `session.start` events; it would change
  the approved non-blocking contract (A2).
- The channel of a turn-end `loop.verdict` is `unknown` because the background check does not receive the agent;
  passing it would change the Evidence Loop's CLI.
- A stable task id for Monitor needs a verified source in the hook's environment (none today).

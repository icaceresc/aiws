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
| `deployment/continuity/aiews-continuity/hooks/aiews_events.py` | New writer: schema v1, closed validation (`build`, `valid`, whole-string formats), lock, rotation, torn-line guard, link checks on every ancestor and bound to the opened file, never raises; `import_guard_log()` with its crash-safe cursor (option C) |
| `.../hooks/aiews_guard.py` | nothing new on the pre-tool path (its own log line stays the only write); the exposure (count only) recorded at turn end; `aiews_guard.py stop` imports the guard log after its answer; `events_writer()` loads the writer by its exact path; `guard/events.log` unchanged |
| `.../hooks/aiews_report.py` | `report.verdict` with counts per level, after printing the result (CLI only), writer loaded by path |
| `.../hooks/aiews_continuity.py`, `.../hooks/aiews_hook.py` | `session.start` after the answer (Antigravity; Claude Code and Codex through the continuity core's loader), none while `AIEWS_CONTINUITY=off`; the guard log import at session start and, in `aiews_hook.py`, at turn end |
| `deployment/evidence-loop/aiews_verify/live.py`, `__main__.py` | `loop.verdict`: at turn end by the parent after the check returned and the notice is decided, with the agent's channel; at pre-commit after the gate's answer; loaded by exact path only when packaged |
| `tools/build_continuity_plugin.py`, `deployment/setup/aiews_setup.py` | the new file in the package allowlist and in Codex's cache check |
| `deployment/continuity/test_aiews_events.py` (new), `.github/workflows/aiews-checks.yml` | tests, run in CI |
| `deployment/continuity/test_aiews_continuity.py` | test processes point `AIEWS_HOME` at an absent folder, never the real home |
| `deployment/continuity/test_no_real_home_writes.py` (new, CI) | fails if a suite writes into the default AIEWS home |
| `deployment/evidence-loop/tests/test_live.py` | its turn-end test runs `aiews_hook.py` with an absent `AIEWS_HOME` |
| `deployment/continuity/README.md` | the schema page and the test line |

## Evidence

`python -B deployment/continuity/test_aiews_events.py` (27 tests, OK; Windows 11, Python 3.13.11):

- **Every kind from its real emitter** (`test_every_kind_from_its_emitter_and_nothing_it_must_not_hold`): guard deny
  (`git commit --no-verify`, Codex shape), canary (Claude shape), exposure (Antigravity stop with a fake credential in
  the environment and the transcript), report check PASS on a two-commit fixture, the live loop from the packaged
  layout (Antigravity's turn-end entry, and the pre-commit call `--staged --brief`; a plain `live-check` records
  nothing), session start through `aiews_hook.py` (Codex) and `aiews_continuity.py` (Antigravity). After the denial and
  the canary the record is still empty (nothing on the command path); the Antigravity turn end records the exposure and
  then imports both from the guard's log. The record holds exactly these 8 events, each valid against schema v1:

  ```text
  guard.exposure antigravity vars=1 notified=true | guard.deny codex rule=hook-bypass | guard.canary claude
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
  the guard's answers are byte-identical and both denials reach the record from the real writer at turn end; a hooks
  folder without the writer answers the same and records nothing.
- **Failure never changes a control.** A denial followed by a turn end that reports an exposure: with the record's
  folder replaced by a file, and with an absent AIEWS home, both hooks' exit codes, stdout and stderr are the same as
  the healthy run (the exposure marker, which carries the session, aside); the report check's output too; an absent
  home is never created.
- **Guard import, exactly once** (`GuardImport`, 13 tests): new deny and canary lines are imported once with their own
  time, exposure and error lines never (no cwd or session of the guard log reaches the record); a line still being
  written waits for its newline; a hook killed after the pending batch was written and before the append, or after the
  append and before the commit, is finished by the next import with every event once, also when another event (a
  session start) was appended in between; two identical denials in the same second are both kept when the second
  batch is cut; a batch cut after 30 bytes of its write is completed in place, and when other lines follow the cut
  prefix the prefix stays a torn line and the batch is written whole; a guard log rotated between imports is read on
  from where it stopped, and one truncated in place is read again from its start; a guard log line over 4 KiB is
  skipped without blocking the next ones; a guard folder that is a junction is never read, and a pending batch is
  finished even when the logs are gone; a hard link at the cursor's temporary name is never truncated (each commit uses
  a new, uniquely named temporary file); four importer processes at once over 180 guard lines import each line exactly
  once. Against the round-4 writer (`d5f2132`) the duplicate, hard-link, long-line and truncated-log tests fail.
- **Standalone Evidence Loop** (`deployment/evidence-loop/aiews_verify/__main__.py live-check --staged --brief`,
  isolated): exit 0 and no record folder.
- **Writer.** A junction as the record folder, or as a parent of the AIEWS home, is never written through; a record
  file with a second hard link is refused and the other link is unchanged; a folder created by another writer is used;
  a held lock makes another process return False at once (not blocked); a torn last line stays apart and a reader keeps
  only the valid event. A paused continuity (`AIEWS_CONTINUITY=off`) records no session start on any entry.
  A REVIEW from the turn-end check (exit 3) is recorded as REVIEW with the agent's channel, and no notice; a
  session start outside a repository is recorded on every channel (review round 2).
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

`python -B evals/aiews-09400/s1-guards/bench_guard.py 60`, run from two scratch copies (base: `release/0.9.500` at
`a4ac9e3`, before step 5; candidate: the final hooks, option C), five rounds interleaved base/candidate, p50 in ms.

| Path | Base r1-r5 | Candidate r1-r5 | Median base -> candidate | Change |
|---|---|---|---|---:|
| bare `python -c pass` | 30.2 / 30.2 / 30.0 / 30.3 / 30.2 | 30.3 / 29.9 / 29.9 / 30.2 / 30.0 | 30.2 -> 30.0 | -0.7% |
| allowed command | 60.2 / 60.1 / 60.2 / 59.9 / 59.9 | 60.4 / 60.3 / 60.6 / 60.4 / 60.1 | 60.1 -> 60.4 | +0.5% |
| denied command | 68.6 / 68.8 / 68.7 / 68.3 / 68.2 | 68.9 / 69.0 / 68.8 / 68.6 / 68.5 | 68.6 -> 68.8 | **+0.3%** |
| allowed 200-line heredoc | 60.4 / 59.9 / 60.3 / 60.5 / 60.2 | 60.4 / 60.5 / 60.7 / 60.5 / 60.9 | 60.3 -> 60.5 | +0.3% |

Within the 15% line on the median of five rounds, with every round within 1%: no command, allowed or denied, pays for
the record. How it got here (same benchmark, same PC): with the guard writing each event on the command path (the
contract first approved, A) the denied path measured +11.7% (3x40), +14.5% and +14.8% (5x60, author), +16.8%, +17.9%
and +18.8% (reviewers); 8 KiB segments (option B, implemented and measured, never committed) gave +15.8%, because the
cost was not the file's size: in a new process, loading the writer took about 2.4 ms and opening the record's existing
`.jsonl` file, which another process had just modified, 4.4 to 6.6 ms (the Windows real-time scanner), against
0.2 ms to create a new one and under 0.1 ms for the lock. With option C the denial pays nothing new.

### Turn-end cost of the import (option C)

p50 of 30 runs, five rounds interleaved, one new guard deny line before each run (so every turn end imports one
event), `AIEWS_MEMORY=off`, base hooks at `a4ac9e3`:

| Hook | Base median | Candidate median | Added |
|---|---:|---:|---:|
| Claude Code and Codex: `aiews_hook.py stop` | 178.3 ms | 202.9 ms | +24.6 ms |
| Antigravity: `aiews_guard.py stop` | 59.5 ms | 93.2 ms | +33.7 ms |

Both under the about 50 ms the Companion set as the point to warn (measured after review round 4; before it, +23.5
and +31.8 ms). With an `fsync` on each cursor commit they were +34.7 and +44.6 ms; it was dropped (it only protects against a power cut between the append and the commit, which
could then import one batch twice).

Decisions (A2, the Strategic Companion through the Home Chat): first A was accepted on a median of five rounds, with B
approved in advance if a median passed 15%; when the reviewers' medians passed it and B did not help, the Orchestrator
escalated with this evidence, and **C was approved**: the guard keeps denying on the command path exactly as before;
only when its events are written changes. Conditions: a robust cursor (no duplicates or losses when a session is cut,
tested mid-read and with two writers), the Stop cost measured per channel, the deny benchmark back within 15% on the
median of five rounds, this README explaining that guard events appear at turn end, and another independent review.
B's patch was discarded; D and E were not needed.

**Guard events appear at turn end.** A denial or a canary answer is written to the guard's own log at once, and reaches
the event record at that session's next turn end, or at the next session start if the session was cut first; it keeps
the time it happened, so the record is ordered by write, not by event time.

## Not done (out of scope)

No reader and no change in AIEWS Monitor's repository. The candidate is not installed; the fixtures use isolated homes.

## Writes into the real AIEWS home (scope violation, recorded)

Four times, code of this branch run on this PC wrote metadata into the real `~/.aiews/events/`. Each time the folder
did not exist before; it was inspected (only the lines below, no other file) and removed whole. No content, command,
path or value was in any line: schema v1 holds none.

| When (UTC) | Cause | Created | Removed |
|---|---|---|---|
| 09:41 and 09:52 | `test_aiews_events.py` passed an empty `AIEWS_HOME` (empty means the default home) | `events/`, `events-v1.jsonl` (2 `report.verdict` lines), `events-v1.lock` (empty) | all three |
| 09:58 | the Orchestrator's own `aiews_report.py check` of this PR, run from this branch's code | `events/`, `events-v1.jsonl` (1 `report.verdict` line), `events-v1.lock` | all three |
| 10:30 | `test_aiews_continuity.py` after step 4 was merged in: its size test dropped the test `AIEWS_HOME` (found by the round-2 reviewer) | `events/`, `events-v1.jsonl` (6 `session.start` lines), `events-v1.lock` | all three |
| 11:24 | `deployment/evidence-loop/tests/test_live.py` ran the repository's `aiews_hook.py stop` without an isolated `AIEWS_HOME`; with option C that turn end imported this PC's real guard log | `events/`, `events-v1.jsonl` (5 `guard.deny` lines from this session's own denials), `events-v1.lock`, `guard-cursor-v1.json` | all four |

Fixes: the tests resolve the AIEWS home through an isolated variable or fixture (`test_env()`, a per-test temporary
home, an absent home); `test_aiews_events.py` asserts at the end that the real events folder is unchanged; the
Orchestrator runs report checks from a copy of the script with no writer beside it until install. Regression test
`deployment/continuity/test_no_real_home_writes.py` (in CI): it runs the events, continuity, guard and report suites
and the Evidence Loop's `test_live.py` with HOME and USERPROFILE pointed at a fake user folder that holds an AIEWS home
with a guard log (so a stray import would have something to write) and with `AIEWS_HOME` unset, and fails if anything
new appears there. It passes (96 s); with the step-4 bug put back for a moment it fails naming
`test_aiews_continuity.py`, and with `test_live.py` unfixed it fails naming the Evidence Loop test.

## Decisions for later

- A bounded wait for the lock (for example up to 50 ms) to keep simultaneous `session.start` events; it would change
  the approved non-blocking contract (A2).
- A turn-end import that takes long backlogs faster (today 4 batches of 50 guard lines per turn end).
- A stable task id for Monitor needs a verified source in the hook's environment (none today).

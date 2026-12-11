# JP-AIEWS-09400 step 5 — context hygiene: evidence

Goal: less of what AIEWS loads in every session, without weakening any rule; Orca-owned pains written as requests.
Step 2's baseline sets the scale: a session's first call reads 38k-72k tokens, AIEWS's fixed part was about 4.8k of
it, and what accumulates in long sessions costs more than the first load. So this step trims what is repeated in every
session and moves detail to where it is read on demand.

## What changed

| Piece | Before | After | Rule kept by |
|---|---|---|---|
| Agent Memory at session start | 5 memories + a 4-line command guide whose maintenance line lists every command | the same 5 memories + 4 lines: CLI, recall, save (with "never conversations, logs, secrets or personal data"), a one-line maintenance duty | the full command list in `<CLI> --help`; the turn-end reminder repeats save, `merge` and `forget` when a save is due; "Maintenance is yours" and "`purge` is the Human's" stay verbatim |
| Active plan injected at session start | the whole plan, completed steps with all their evidence | completed steps cut to their first 100 characters, with a note that their evidence is in the plan file | the open steps, status, commits and authorizations are injected whole; the file is unchanged and is read before closing |
| Companion SOUL block (`integrations/orca/companion/SOUL-block.md`) | 1,971 bytes | 1,794 bytes, with two rules added: the mechanical report check first (step 4) and a short `MEMORY.md` | every bullet of the old block is still there, in fewer words; the review restored four qualifiers the first cut had dropped ("high-risk", "to decide", "Needs-you buttons", "private") |
| Bot `MEMORY.md` | no guidance | one line in the SOUL block and a section in `integrations/orca/companion/README.md`: an index of one line per topic, details in linked topic files | setup still never edits `MEMORY.md`; the bot or the Human applies it |
| Orca-owned pains | not written down | requests ORCA-3 (token use per task), ORCA-4 (queryable per-agent quota), ORCA-5 (no wake-up for a bot's own changes), ORCA-6 (watchers sharing a chat, free precheck) in `integrations/orca/orca-requests.md` | AIEWS does not patch Orca from outside |

## Measured

**Fixed text per session** (`tools/measure_overhead.py`, same command before and after;
[overhead-before.json](overhead-before.json), [overhead-after.json](overhead-after.json)):

| | Before | After |
|---|---:|---:|
| Session-start hook context, Claude Code (no active plan) | ~541 tokens | ~484 tokens (-57, -10.5%) |
| Fixed tokens per session (contract + Skill listing + hook context) | ~4,604 | ~4,547 |
| Session-start continuity text in this repository, with this mission's real active plan (`aiews_continuity.py session-start`) | 8,323 chars, ~2,085 tokens | 5,674 chars, ~1,423 tokens (-662, -32%) |

**Real sessions** (`python -B evals/aiews-09400/s5-context/first_context.py --before <plugin before> --work <dir>`,
Claude Code 2.1.332, Haiku 5.5, this repository with its active plan, the plugin loaded with `--plugin-dir` from the
pre-step-5 tree and from this checkout, a copy of the memory store; first-call context with step 2's
`tools/token_meter.py`; [first-context.json](first-context.json)):

| Plugin | Session 1 | Session 2 |
|---|---:|---:|
| Before step 5 | 59,597 | 59,600 |
| After step 5 | 58,844 | 58,836 |

About **-758 tokens per session start** in a repository with an active mission (-1.3% of the first call), matching the
hook-level measurement (-662 continuity, -57 memory, plus framing). Each of those tokens is also re-read at the cache
rate on every later call of the session. The SOUL block saves about 44 tokens in every session of the Companion bot;
a short `MEMORY.md` saves what the bot's own memory file weighs today (not measured here: the bots are outside this
mission's reach).

`overhead-after.json` also records one Codex `Stop` run past the 10 s deadline (p95 11.7 s); the turn-end hook is
not touched by this step (it adds no text), so this is the Windows start-up variance step 3 also observed, kept as
measured.

## What was not cut, and why

- The Worker Core (3,234 tokens) and the Skill listing (829) are the rules and the routing; cutting them would weaken
  rules, which the Job Packet excludes.
- `project/context.md` of this repository (9 KB) is already replaced by a reference when it does not fit, as before.
- The memory recall itself (5 short lines) is the feature; its size was already reduced in 0.9.302.

## Checks

| Check | Result |
|---|---|
| `python -B deployment/continuity/test_aiews_continuity.py` | 52 OK (4 skipped, as before) |
| `python -B deployment/continuity/test_aiews_memory.py` | 61 of 62 OK. The failure, `Migration.test_contenders_racing_over_an_old_lock_of_a_live_owner_never_overwrite` (a `.migrate.lock` left behind), is **pre-existing and intermittent on Windows**: the memory module is byte-identical in `main` and this branch, and the test fails 2 of 3 runs on a `main` export too. Recorded as an open defect outside this mission; CI on Ubuntu passes it. |
| `python -B tools/measure_overhead.py` before and after | above |
| Setup tests (the SOUL block is installed by the `orca-companion` component) | see the PR's CI |

## Pending for the owner's personal PC (Human, not a mission step)

1. With the candidate installed, open a Codex and an Antigravity session in a repository with an active plan and
   check that the session-start text shows the open steps whole and the completed ones shortened with the note.
2. Install the Companion block on a test bot (`install --orca-bot <test bot>`) and check `verify` passes; the bot keeps
   the stable block until the owner upgrades it.
3. Apply the short-`MEMORY.md` guideline to the Companion bot when convenient and measure its file before and after.

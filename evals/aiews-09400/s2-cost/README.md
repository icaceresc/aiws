# JP-AIEWS-09400 step 2 — cost per task: meter and baseline

Orca reports no token use (`usage.status = unavailable`), so no architecture change could be judged against a cost.
This step adds a meter that reads what the agents' own CLIs already write, and fixes a baseline with it.

## The meter: `tools/token_meter.py`

Read-only, offline, standard library only. Three views, all with the same filters (`--since`, `--until`, `--cwd`,
`--session`, `--task`, `--agent`):

```text
python -B tools/token_meter.py sessions --cwd <workspace>          one row per session
python -B tools/token_meter.py tasks --since 2026-11-27            one row per Orca task (or session)
python -B tools/token_meter.py summary --group-by model --hide-paths    totals and p50/p90/max per session
```

- **Claude Code:** `~/.claude/projects/<project>/<session>.jsonl`. Each assistant line carries `message.usage`; a
  message written as several lines repeats the same usage, so each `message.id` counts once (this session's own
  transcript: 289 usage lines, 139 messages). Subagents (`<session>/subagents/agent-*.jsonl`, or older inline
  `isSidechain` lines) count in the parent session and are reported apart. Synthetic messages are skipped.
- **Codex:** the last `token_count` event of each `~/.codex/sessions/**/rollout-*.jsonl` (cumulative; cached input
  is part of input). Built from the documented rollout format and tested on a fixture; not run here (Codex is not on
  this machine).
- **Antigravity, OpenCode:** not read; reported as UNKNOWN, never as zero.
- **Task:** an Orca worker's first prompt carries `Your task ID is: task_…` and `--dispatch-id ctx_…`; sessions with
  the same task id (of any agent) form one task. A session without one is its own task.
- **`in_eq` (input-equivalent tokens):** one comparable number for input cost under different caching, weighting
  each part by Anthropic's published price multiplier relative to base input: uncached ×1, cache write 5 min ×1.25,
  cache write 1 h ×2, cache read ×0.1. Output is reported apart. Not money and not quota; `--prices FILE` gives a USD
  estimate from a price table the user supplies.
- **`first_context`:** the input context of a session's first main call, the fixed load (system prompt, tools,
  instructions, hook context) before any work.
- Output never contains message text; `--hide-paths` replaces working folders with a short hash.

Tests: `python -B tools/test_token_meter.py` (dedupe, subagents, inline sidechains, synthetic messages, task and
dispatch ids, the 1 h / 5 min cache split, Codex cumulative totals, filters, path hiding, no message text, price
table). Run in CI.

## Baseline (this workstation, Claude Code, 2026-10-28 → 2026-11-27)

`python -B evals/aiews-09400/s2-cost/baseline.py --until 2026-11-27T23:59:59 --out baseline.json` →
[baseline.json](baseline.json). 662 sessions with usage; Codex, Antigravity and OpenCode: none here or not read.

**Per session** (in_eq and output in tokens; p50 / p90):

| Main model | Sessions | in_eq p50 | in_eq p90 | Output p50 | Calls p50 | First-call context p50 |
|---|---:|---:|---:|---:|---:|---:|
| All | 662 | 152,606 | 1,946,276 | 2,333 | 8 | 62,906 |
| Opus 5.5 | 131 | 1,218,548 | 10,611,923 | 52,060 | 64 | 55,165 |
| Sonnet 5.5 | 214 | 49,785 | 1,423,110 | 235 | 1 | 37,822 |
| Haiku 5.5 | 303 | 150,466 | 180,415 | 2,139 | 7 | 71,502 |
| Fable 5.2 | 14 | 209,427 | 1,795,933 | 5,190 | 10 | 55,568 |

**Per Orca task** (101 tasks, 113 sessions; 1 session per task at p50, 2 at most): in_eq p50 **918,021**, p90
4,866,147, max 21,570,461; output p50 52,077, p90 202,016; model calls p50 40, p90 161.

**Where input cost goes** (share of all in_eq):

| | Uncached input | Cache write 5 min | Cache write 1 h | Cache read |
|---|---:|---:|---:|---:|
| All sessions | 0.1% | 2.1% | 24.6% | **73.2%** |
| Opus sessions | 0.1% | 2.8% | 20.9% | 76.2% |

Context read per model call averages **231,986 tokens** (Opus 251,378); output averages 991 tokens per call.
Subagents are 5.0% of all in_eq (Opus sessions 6.8%).

**This project's own AIEWS work** (6 sessions in `baseline.json`, folders shown): the Upgrader bot's session of
2026-11-27 2.27 M in_eq; this mission's orchestrator session through step 1 7.20 M in_eq, 238 calls, 3 subagents
(18.5% of the group's in_eq in subagents, the independent review); the four live guard probes 55k-72k each.

## What the baseline says (inference from the numbers above)

1. **Cost scales with context times calls.** Three quarters of input cost are cache reads: the whole context is read
   again on every model call, so long sessions with many calls dominate (Opus sessions: p50 64 calls, p90 10.6 M
   in_eq). What is in the context, and for how many calls it stays there, matters more than its first load.
2. **AIEWS's fixed part is small.** The first call of a session reads 38k-72k tokens. AIEWS's own fixed share was
   measured at 4,772 tokens in 0.9.302 (`evals/aiews-09302/measurements.md`; Worker Core, Skill listing, memory
   recall), so about 7-12% of the first load; the rest is the harness (system prompt, tools, other plugins). Each of
   those tokens is then re-read at ×0.1 on every call: 4,772 × 0.1 ≈ 477 in_eq per call against about 31,000 per
   average call (≈1.5%). Step 5 can still shave it, but it is not where the money is; the evaluation's "first measure"
   is confirmed.
3. **Subagents are not the cost driver** (5%), and an Orca task is usually one session.
4. **Not yet known:** cost split by phase inside a session (reading files vs tool output vs reasoning), and anything
   for Codex, Antigravity and OpenCode on this machine.

These numbers are the reference for steps 3 and 5: their changes are judged by `first_context` and per-call in_eq on
comparable sessions, measured with the same tool.

## Limits

- Tokens, not money or subscription quota. The multipliers are list-price ratios; a plan's quota accounting may
  differ.
- Claude Code's transcript format is not a public contract; fields read here were checked on version 2.1.332. A
  field rename shows up as missing usage (fewer sessions), not as wrong numbers.
- Long-lived sessions span days; the window filters by first and last activity of a session, not per call.
- The baseline is one workstation, one month, mixed work (not only AIEWS); its distributions describe this
  workstation, not AIEWS in general.

## Pending for the owner's personal PC (Human, not a mission step)

1. `python -B tools/test_token_meter.py` → OK.
2. `python -B tools/token_meter.py summary --group-by agent --hide-paths` → a row for `claude` and, if Codex has run
   there, a row for `codex` with non-zero sessions. If Codex sessions exist but no `codex` row appears, send the
   output of `python -B tools/token_meter.py sessions --agent codex` and the first lines' `type` values of one
   `~/.codex/sessions/**/rollout-*.jsonl` (types only, no content): the rollout format then differs from the one
   implemented.
3. Optional: `python -B evals/aiews-09400/s2-cost/baseline.py --out baseline-personal.json` to compare the personal
   PC's distributions with this one.

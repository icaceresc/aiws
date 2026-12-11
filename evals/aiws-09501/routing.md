# AIWS 0.9.501 — Smart Routing evidence (2026-11-30)

Evidence behind [`integrations/orca/smart-routing.md`](../../integrations/orca/smart-routing.md). Personal PC, Windows 11. No account identity, credential or private content is recorded here: rate-limit fields only, synthetic prompts only ("Reply with exactly: OK", a red square image).

## Versions

Claude Code 2.1.332 · Codex CLI 0.172.0 · Antigravity (`agy`) 1.5.20 · Orca 1.4.282 · Python 3.13.11.

## Catalogs as each CLI lists them

| Agent | Command | What it lists (2026-11-30) |
|---|---|---|
| Claude Code | `/model` picker (interactive; opened and closed with Esc, default unchanged) | Default (Opus 5.5), Opus 5.5, Fable 5.2, Sonnet 5.5, Haiku 5.5; "More models": Fable 5.1, Haiku 4.5, Sonnet 5, Opus 5, Fable 5, Opus 4.8, Opus 4.7, Opus 4.6, Sonnet 4.6. Effort (`claude --help`): low, medium, high, xhigh, max |
| Codex | `codex debug models` (raw catalog JSON) | Visible (`visibility: list`): `gpt-6.2-sol` (priority 1, "fast, go-to model for coding and everyday work"), `gpt-6.2-astra` ("most capable … complex coding"), `gpt-6.1-terra` ("visual understanding and computer use"), `gpt-6.1-sol`, `gpt-6-astra`, `gpt-6-sol`, `gpt-6-luna` ("fast and affordable … easier tasks"), `gpt-5.6-sol` and `gpt-5.6-terra` (retire 2026-12-23), `gpt-5.6-luna`. Hidden (`hide`): `gpt-reserve`, `codex-auto-review`. Effort: low … max, plus `ultra` except the Luna models. Feature `image_generation` stable and on (`codex features list`) |
| Antigravity | `agy models` | `gemini-4-{hydrogen,neon}-{low,medium,high,xhigh}`, `gemini-4-{carbon,argon}-{low,medium,high}`, `gemini-pro-orchestrator`, `-neon`, `-argon`, `gemini-3.8-flash-{low,medium,high}`, `claude-opus-5-5-{low,medium,high}`, `claude-sonnet-5-5-{low,medium,high}`, `gpt-oss-120b-medium` |

Machine-readable snapshot: [`catalog-2026-11-30.json`](catalog-2026-11-30.json). Orca passes `--model` and `--effort` through unchecked (`orca orchestration worker-start --help`: "opaque provider model ids"), so the catalog that matters is each CLI's.

Primary documentation read the same day (dated, the local test wins): Google's Antigravity models page announces the retirement of Gemini 4 Argon, Gemini 3.8 Flash, GPT-OSS-120b and the Claude 4.6 models on 2026-11-30 (Argon and Flash still answered a probe that day); Hydrogen is "fast, dependable execution" on every plan, Neon sits between Hydrogen and Carbon, Carbon is the strongest and most token-hungry; the image tool uses Nano Banana 2; quota is a five-hour and a weekly limit per meter ("Gemini Models", "Claude and GPT models"). Codex's models page: GPT-6.2 Sol for everyday work, GPT-6.2 Astra for demanding work, GPT-6.1 Terra for visual understanding and computer use, GPT-6 Luna the most efficient for focused high-volume tasks; Ultra splits work among subagents; it gives no 5-hour or weekly figures.

## Microtasks (synthetic, one short turn each)

| Agent · model · effort | Command | Result |
|---|---|---|
| Claude `claude-haiku-5-5` · low | `claude -p … --model claude-haiku-5-5 --effort low --output-format json --no-session-persistence --setting-sources ""` | OK; `modelUsage` names `claude-haiku-5-5` |
| Claude `claude-fable-5-2` · low | same, `--model claude-fable-5-2` | OK; `modelUsage` names `claude-fable-5-2` |
| Codex `gpt-6.2-sol`, `gpt-6.2-astra`, `gpt-6-luna`, `gpt-6.1-terra` · low | `codex exec --skip-git-repo-check -C <empty dir> -s read-only -m <id> -c model_reasoning_effort=low …` | OK for the four; the session header names each model |
| Antigravity `gemini-4-hydrogen-low`, `gemini-4-argon-low`, `gemini-4-neon-low`, `gemini-4-carbon-low`, `gemini-3.8-flash-low` | `agy -p … --model <id> --print-timeout 150s` (in an empty folder) | OK for the five (Argon and Flash still answered on their announced removal day; not routed). `gpt-oss-120b-medium` was listed but not probed |
| Antigravity `gemini-4-hydrogen-low`, image | `agy -p "<generate a red square>" --model gemini-4-hydrogen-low --output-format json` | Hydrogen has no image tool of its own; it invoked the `image-generator` subagent (`generate_image`), which failed with `RESOURCE_EXHAUSTED` (HTTP 429, reset in about 4.5 h). No file written |
| Codex `gpt-6.2-sol` · low, image | `codex exec … -s read-only -m gpt-6.2-sol -c model_reasoning_effort=low "<generate a red square>"` | `image_gen` succeeded: one new PNG under the Codex home's `generated_images/` |

A first image attempt with `agy --dangerously-skip-permissions` was blocked by the AIWS guard (sandbox-disable) and not retried in another form; the probe ran without that flag.

## Orca starts (real mission work)

| Role in this mission | Agent · model · effort requested | Orca result |
|---|---|---|
| Project Orchestrator | `claude` · `claude-sonnet-5-5` (started by the Companion) | running |
| Code rebrand and tests (Worker A) | `codex` · `gpt-6.2-sol` · `high` | started and reporting through `ask` |
| README rebrand (Worker B) | `antigravity` · `gemini-4-hydrogen-medium` (level in the id, no `--effort`) | started |

The independent reviews of this mission (Claude Opus 5.5 · high on the Codex-authored setup code, Codex `gpt-6.2-sol` · high on the rest) are recorded in the PR and in the [plan](https://github.com/icaceresc/aiws/blob/archive/pre-half-cut/project/plans/archive/jp-aiws-09501.md).

## Headroom: where to read it

Read before each spawn; the values are account data and stay in the mission's working notes, not in the repository.

| Source | Windows | What it gives | When it is missing |
|---|---|---|---|
| `orca account list --json` → `result.rateLimits.claude` | `session` (5 h), `weekly`, `fableWeekly` | `usedPercent`, `resetsAt` | `status` not `ok` → UNKNOWN |
| `orca account list --json` → `result.rateLimits.codex` (the active Codex account) | `session` (5 h), `weekly` | `usedPercent`, `resetsAt` | `status` not `ok` → UNKNOWN |
| `agy -p /usage` → "Gemini Models" and "Claude and GPT models" | weekly and five-hour | remaining share and reset time | not printed → UNKNOWN |
| Antigravity image tool | — | not listed by `/usage` | UNKNOWN until a synthetic probe returns an image (on 2026-11-30 it answered `RESOURCE_EXHAUSTED`) |

All four sources answered on 2026-11-30 with `status: ok` for Claude and Codex. Orca reports the used share and `agy` the remaining share. `agy -p /usage` returns the table itself, with no model reply (whether it costs a turn is not documented). For a meter never used, `agy` printed a reset time of `1970-01-01T00:00:00Z` (inference, not documented: no window running). Synthetic example of the rule: a provider whose weekly window shows 85 % used (15 % remaining) is below a fifth, so new work goes to a sufficient setup elsewhere unless it is the only one.

## Representative cases: route and operability

`python -B evals/aiws-09501/check_routing.py` checks every routed id against the snapshot (present, visible, no retirement announced; in a table row, each effort counts for the model named before it and a Codex model must offer it; the Codex efforts listed as offered exist), that each case below has a route, and that the Skill and the SOUL block point to the same table: `PASS: 43 routed ids, 8 cases, 3 sources`. Altered catalogs make it FAIL (exit 1) on exactly the altered entries: without `gpt-6.2-astra` and with Neon announced as retiring; `gpt-6.2-sol` without `high` (found by the independent review, then covered); no Codex model offering `ultra`. Each effort counts for the model named before it in its row, so `gpt-6.2-astra` without `medium` still passes (it is routed only at `high`).

| Case | Route (smart-routing.md) | Operable evidence |
|---|---|---|
| Mechanical | `claude-haiku-5-5` · low, or Codex `gpt-6-luna` · low | both CLI microtasks OK |
| Configuration | `claude-sonnet-5-5` · medium | this Orchestrator runs on `claude-sonnet-5-5` in Orca |
| Implementation | Codex `gpt-6.2-sol` · medium/high, or `claude-sonnet-5-5` | Worker A started in Orca on `gpt-6.2-sol` · high |
| Review | other family than the author | Orca reviewers on Claude `claude-opus-5-5` · high and Codex `gpt-6.2-sol` · high (PR) |
| Reading and drafts | Antigravity `gemini-4-hydrogen-medium` | Worker B started in Orca on it |
| Image | Codex `gpt-6.2-sol` · low (`image_gen`) | PNG produced; Antigravity image tool exhausted → UNKNOWN, not routed until a probe answers |
| High risk | `claude-opus-5-5` · high / Codex `gpt-6.2-astra` · high, review on the other family | the setup-engine change (migration, SOUL) reviewed by `claude-opus-5-5` · high, author Codex (PR) |
| Quota insufficient or UNKNOWN | route to verified headroom, shrink, or wait for the reset | Antigravity images UNKNOWN → Codex; Argon, Flash and GPT-OSS (retirement announced by Google) → never routed |

## Limits

Catalogs and quotas are a dated snapshot of one machine and accounts; another account can see other models. Optimality, savings and relative prices are unmeasured. Claude Code has no non-interactive model list: the picker was read through a terminal and the four ids were confirmed by microtasks. The Antigravity `claude-*` ids and the `gemini-pro-orchestrator*` profiles were listed but not started.

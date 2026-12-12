# Smart Routing in Orca

The concrete table behind the provider-neutral [Smart Routing table](../../skills/aiws-orchestration/references/worker-routing.md#smart-routing-table). It is a **maintained heuristic**: a first choice that evidence (capability, quota, sufficiency, rework) overrides. Optimality, savings and relative prices are unmeasured. Model ids are dated observations (2026-11-30: Claude Code 2.1.332, Codex CLI 0.172.0, Antigravity 1.5.20, Orca 1.4.282; evidence in [`evals/aiws-09501/routing.md`](../../evals/aiws-09501/routing.md)); confirm them in the runtime before use and never invent one. Flags: `orca orchestration worker-start --help` owns them.

Fast lane: one agent does the task directly; a coordinating agent only for hours of work or parallel parts; independent cross-family review only for risk (public code, security, data, anything irreversible); the guard, checks, CI and the Human's decisions stay in every lane.

**Default = the minimum sufficient setup for the task.** Each plan (Claude, Codex, Antigravity) has a 5-hour and a weekly window; Claude Fable also has its own weekly window. Every Worker runs on the smallest model and effort that completes its task and goes up one step only on evidence. A role never fixes a tier, and a stronger model is never the first answer.

## Models you can route to

| Agent (`--agent`) | Model id (`--model`) | Effort (`--effort`) | Use it for |
|---|---|---|---|
| `claude` | `claude-haiku-5-5` | `low` | Mechanical edits, quick lookups, format and consistency checks |
| `claude` | `claude-sonnet-5-5` | `medium` (`high` for a hard diagnosis) | Configuration, ordinary reasoning, documentation, project orchestration, review of Codex or Antigravity work |
| `claude` | `claude-opus-5-5` | `high` | Only the named high-risk cases below and demanding coordination (several repositories, gates and parallel high-risk Workers at once) |
| `claude` | `claude-fable-5-2` | `medium` | Selective consultancy on a hard problem (see below); never a default, a role or a fallback |
| `codex` | `gpt-6.2-sol` | `medium` (`high` for a material multi-file change) | Implementation, debugging, independent review of Claude or Antigravity work; image generation (`image_gen` tool) at `low` |
| `codex` | `gpt-6.2-astra` | `high` | Demanding implementation or diagnosis across components, and the independent review of a named high-risk change authored by Claude |
| `codex` | `gpt-6-luna` | `low` | High-volume mechanical work: extraction, summaries, focused edits |
| `codex` | `gpt-6.1-terra` | `low`–`medium` | Visual understanding and computer use (reading screenshots, checking a rendered page) |
| `antigravity` | `gemini-4-hydrogen-low` / `-medium` | in the id | Bulk reading, summaries, first drafts, documentation drafts |
| `antigravity` | `gemini-4-neon-medium` / `-high` | in the id | Synthesis and reasoning over many sources when Hydrogen is thin |
| `antigravity` | `gemini-4-carbon-medium` / `-high` | in the id | Long-horizon reasoning on Antigravity, only on evidence that Neon is insufficient |

Effort values offered: Claude Code `low`, `medium`, `high`, `xhigh`, `max`; Codex `low`, `medium`, `high`, `xhigh`, `max`, and `ultra` (Codex splits the task among its own subagents; not offered for `gpt-6-luna`); Antigravity models carry their level in the id (`-low`, `-medium`, `-high`, `-xhigh`), so pass no `--effort` and do not infer the effective effort from the suffix. Routing uses `low` to `high`; `xhigh` and `max` only in a named case below, and `ultra` never (Orca already controls parallelism).

**Not routed (observed 2026-11-30):** `gemini-4-argon-*`, `gemini-3.8-flash-*` and `gpt-oss-120b-medium`, whose retirement on 2026-11-30 Google announced in Antigravity's documentation (Argon and Flash still answered a probe that day; GPT-OSS was not probed); `gpt-5.6-sol`, `gpt-5.6-terra` (Codex announces their retirement on 2026-12-23) and `gpt-5.6-luna`; the previous-generation `gpt-6.1-sol`, `gpt-6-astra`, `gpt-6-sol`; the hidden Codex entries `gpt-reserve` and `codex-auto-review`; the older Claude models under "More models" (Fable 5.1, Opus 5, Sonnet 5, Haiku 4.5…); the Antigravity `gemini-pro-orchestrator*` profiles (a planner model paired with Hydrogen inside one Antigravity conversation; effort does not apply; Orca already orchestrates); and the `claude-*` ids inside `agy models`, which draw on Antigravity's separate "Claude and GPT models" meter: a possible spill-over for Claude-family work, unverified as an Orca Worker, so check it with a microtask before relying on it.

## Task → first choice

| Task | First choice | Raise it when | Session | Orca flags |
|---|---|---|---|---|
| Head of Engineering chat | The bot's own (the Human's choice) | the Human decides | Long-lived: the bot's own | the bot's own session; no worker |
| Project orchestration (one mission; only when a coordinating agent is delegated, for hours of work or parallel parts) | `claude` · `claude-sonnet-5-5` · `medium` | several gates, repositories or parallel Workers → `high`; several of those with high-risk changes at once → `claude-opus-5-5` · `high` | New per mission, kept open | `worker-start --spec-file <jp> --agent claude --model claude-sonnet-5-5 --effort medium --item <n> --keep-open` |
| Mechanical edits (rename, formatting, replace) | `claude-haiku-5-5` · `low`, or `codex` `gpt-6-luna` · `low`: the one with more headroom | the check fails → `medium`, then the next model up | New; disjoint files if parallel | `--agent claude --model claude-haiku-5-5 --effort low` |
| Configuration, setup, ordinary reasoning | `claude-sonnet-5-5` · `medium` | a hard diagnosis → `high` | Reuse for the same context | `--agent claude --model claude-sonnet-5-5 --effort medium` |
| Implementation (bounded, multi-file) | `codex` `gpt-6.2-sol` · `medium`, or `claude-sonnet-5-5` · `medium`: the one with more headroom | material diff or hard diagnosis → `high`; still failing with complete inputs → `gpt-6.2-astra` · `high` or `claude-opus-5-5` · `high` | Reuse for the same context and worktree | `--agent codex --model gpt-6.2-sol --effort medium --worktree current` |
| Independent review (only for risk: public code, security, data, anything irreversible) | The other family from the author: author Claude → `codex` `gpt-6.2-sol` · `medium`; author Codex → `claude-sonnet-5-5` · `medium`; author Antigravity → Codex or Claude | material multi-file diff → `high`; named high-risk change → the strongest setup below | Always new; read-only; gets the diff and criteria, not the author's reasoning | `--agent <other> --model <m> --effort medium` |
| Bulk reading, summaries, research, first drafts | `antigravity` `gemini-4-hydrogen-medium` (`-low` for plain extraction); Codex `gpt-6-luna` · `low` when Antigravity is short | thin or wrong result → `gemini-4-neon-medium`, then `-high` | New per set; small task prompts | `--agent antigravity --model gemini-4-hydrogen-medium` |
| Synthesis and reasoning over sources | `antigravity` `gemini-4-neon-medium`, or `claude-sonnet-5-5` · `medium` | insufficient → `gemini-4-carbon-high` or `claude-sonnet-5-5` · `high` | New per set | `--agent antigravity --model gemini-4-neon-medium` |
| Images | `codex` `gpt-6.2-sol` · `low` with its `image_gen` tool (verified 2026-11-30); Antigravity's image tool when a synthetic probe answers | — | New per asset set | `--agent codex --model gpt-6.2-sol --effort low` |
| Visual checks of a rendered page or screenshot | `codex` `gpt-6.1-terra` · `low`, or `claude-sonnet-5-5` · `medium` | — | New | `--agent codex --model gpt-6.1-terra --effort low` |
| Quick lookup or small question | Answer directly, or `claude-haiku-5-5` · `low` | — | New and short | `--agent claude --model claude-haiku-5-5 --effort low` |
| Hard consultancy (selective) | `claude-fable-5-2` · `medium`, with a focused question and the verified findings | — | New, read-only, one question | `--agent claude --model claude-fable-5-2 --effort medium` |

**Antigravity images.** Hydrogen is not an image model: in a probe on 2026-11-30 it handed the request to Antigravity's `image-generator` subagent (the image tool, Nano Banana 2 according to Antigravity's documentation), which answered `RESOURCE_EXHAUSTED` (HTTP 429) with a reset several hours later. That capacity is separate and not shown by `/usage`, so treat it as UNKNOWN until a synthetic probe returns an image.

## Strongest setup and Fable: named cases only

The strongest setup is `claude-opus-5-5` · `high` for Claude and `gpt-6.2-astra` · `high` for Codex. It is chosen only for: (1) irreversible or data-risky work, a migration, security-sensitive code, or the independent review of such a change (Claude-authored → Codex `gpt-6.2-astra` · `high`; Codex-authored → `claude-opus-5-5` · `high`); (2) drafting a Human-level decision (architecture, ownership, methodology) for the Human; (3) a capability failure: a cheaper setup failed the acceptance check after one correction cycle with complete inputs. `xhigh` or `max` need the approval of whoever approves the coordinating agent's material changes (the Head of Engineering, else the Human) and a recorded reason.

**Fable** (`claude-fable-5-2`) is a consultant, not a tier: one focused, read-only question when a hard problem resists the strongest setup, or a second opinion on such a draft, with only the verified findings in the task prompt. It draws on its own weekly window (`fableWeekly`), never becomes a default, a role or an automatic fallback, and its answer is evidence for the coordinating agent, not an acceptance.

## Read the headroom, do not guess it

- **Claude and Codex:** `orca account list --json` returns under `result.rateLimits` the share used and the reset time of the 5-hour window (`session`) and the weekly window (`weekly`) for `claude` and `codex`, and Claude's separate `fableWeekly`. The same answer lists account identities, so never display it: pipe it into a script that prints only those fields (the example below, which works in PowerShell and Git Bash); the raw response never goes to tool output, a transcript, a spec, an item or a report. A provider whose `status` is not `ok` stays UNKNOWN.
- **Antigravity:** when Orca runs, prefer `orca account list --json` (`result.rateLimits.antigravity`, only `status`, `session`, `weekly` and `buckets`), parsed without displaying the raw answer, as in the example below. Otherwise run, in PowerShell: `agy -p /usage`; in Git Bash: `MSYS_NO_PATHCONV=1 agy -p /usage` (Antigravity 1.5.29, verified 2026-12-11): without `MSYS_NO_PATHCONV=1`, Git Bash converts `/usage` to `C:/Program Files/Git/usage` and `agy` spends a model call instead of printing the quota. The command prints the **remaining** share and reset of the weekly and five-hour limits for two meters, "Gemini Models" and "Claude and GPT models"; image capacity is not listed: UNKNOWN until a probe.
- **Reading the account list safely** (one form for PowerShell and Git Bash; verified 2026-12-12 on this setup, it prints only quota fields and no identity):

  ```text
  orca account list --json | python -c "import json,sys; r=json.load(sys.stdin)['result']['rateLimits']; [print(p, json.dumps({k: r[p][k] for k in ('status','session','weekly','buckets','fableWeekly') if k in r[p]})) for p in ('claude','codex','antigravity') if p in r]"
  ```
- Keep a mission-local view (remaining share, reset time or UNKNOWN; UNKNOWN is not spare capacity). Before a spawn, prefer among sufficient setups the provider with the most headroom in **both** windows; below about a fifth of either window, route new work elsewhere unless it is the only sufficient option. Do not force equal shares: spread by task, capability and headroom.
- Default split of one mission when a coordinating agent is delegated (otherwise one agent does it directly, the fast lane): orchestration on Claude Sonnet, implementation alternating Codex Sol and Claude Sonnet by headroom, review always on the other family, bulk reading and drafts on Antigravity Hydrogen, images on Codex.

## Escalation and fallback

- **Escalate one step on evidence:** first effort on the same model (missed checks with sound reasoning), then the next model of the same family (Haiku → Sonnet → Opus; Luna → Sol → Astra; Hydrogen → Neon → Carbon), keeping valid artifacts and sending only the verified findings. Fable only as the consultancy above.
- **Fallback** on quota exhaustion, a startup failure or a model that does not answer: use another authorized setup evidenced as sufficient, after a check that it responds. Implementation: Codex Sol ↔ Claude Sonnet, then Antigravity Neon. Review: any other family than the author's, at the same or a higher level; never the author's family. Bulk: Hydrogen ↔ Codex Luna ↔ Claude Haiku. Images: Codex `image_gen` ↔ Antigravity's image tool. Do not change accounts, plans or provider settings to keep a choice, and never route to a retired or "not routed" model.
- **Quota insufficient or UNKNOWN:** do the smallest sufficient part directly, shrink the task prompt, move the task to the provider with verified headroom, or wait for the reset; if no sufficient setup has headroom, report the blocker with the reset times instead of starting work that may stop half-way.

## Policy, not automation

All of this is applied by the coordinating agent or the Head of Engineering when they call `worker-start`: Orca passes `--model` and `--effort` to the agent as given and checks neither the catalog nor the quota, so a wrong id fails only at startup. Nothing chooses or falls back automatically, and Claude Code's own `--fallback-model` is not used for Workers. Record the requested and the effective agent, model and effort; an omitted or inherited setting is not proof of the effective one (an Orca Codex Worker without `--model` runs the model of that Codex home's `config.toml`).

## Facts and rules

- **Antigravity** starts in Orca with `--agent antigravity --model <id from agy models>` (verified with `gemini-4-hydrogen-medium` on 2026-11-30); if Orca answers `runtimeNotInstalled`, see [deployment/antigravity/README.md](../../deployment/antigravity/README.md).
- **Codex** needs `/hooks` trust in the home it uses (system or Orca-managed), again after every AIWS update that changes a plugin file. Codex binds the approval to the plugin's contents, and the guard starts running there once trust is renewed. Check `aiws_setup.py verify`, row `trust:codex`, for the home in use, homes marked inactive and not urgent, or a warning that usage is unknown. A home can be out of quota while another answers: check that Codex responds before routing to it.
- **Effort** requires `--model`, and neither combines with `--terminal` reuse.
- **Session.** Reuse a settled session for the same context and worktree; start a new one for a different domain, stale context or an independent review. A terminal handle alone is not proof of a provider session.

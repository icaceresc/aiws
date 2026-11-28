# Smart Routing in Orca

The concrete table behind the provider-neutral [Smart Routing table](../../skills/aiews-orchestration/references/worker-routing.md#smart-routing-table). It is a **maintained heuristic**: a first choice that evidence (capability, quota, sufficiency, rework) overrides. Optimality and savings are unmeasured. Slugs are dated; confirm them in the runtime and never invent one. Flags are from Orca 1.4.265; `orca orchestration worker-start --help` owns them.

**Default = the cheapest sufficient setup.** The Human's plans have 5-hour and weekly limits (Claude, Codex, Antigravity): every agent runs on the smallest agent, model and effort that completes its task, and goes up one step only on evidence. Opus is reserved for the named cases below, never a role default.

| Task | Default agent · model · effort | Raise it when | Session | Orca flags |
|---|---|---|---|---|
| Strategic Companion chat | The bot's own (the Human's choice) | the Human decides | Long-lived: the bot's own | the bot's own session; no worker |
| Project orchestration (one mission) | Claude Code · `claude-sonnet-5-5` · medium | several gates, repositories or parallel Workers → high | New per mission, kept open | `worker-start --spec-file <jp> --agent claude --model claude-sonnet-5-5 --effort medium --item <n> --keep-open` |
| Ordinary implementation (bounded, multi-file) | Claude Code `claude-sonnet-5-5` · medium, or Codex default · medium: the one with more headroom | hard diagnosis → high | Reuse for the same context and worktree | `--agent claude --model claude-sonnet-5-5 --effort medium --worktree current` |
| Mechanical broad edits (rename, formatting, replace) | Codex default · low, or Claude Code `claude-haiku-5-5` · low | the check fails → medium | New; disjoint file ownership if parallel | `--model <m> --effort low` |
| Docs and translation | Claude Code `claude-sonnet-5-5` · medium; first drafts on Antigravity `gemini-3.8-flash-medium` | the draft misses the criteria → high | Reuse across the documents of one mission | `--agent claude --model claude-sonnet-5-5 --effort medium` |
| Bulk reading, summaries, research | Antigravity `gemini-3.8-flash-medium` (or Codex low when Antigravity is short) | wrong or thin result → `gemini-4-neon-medium` | New per set; small packets | `--agent antigravity --model <slug from agy models>` |
| Images and visual generation | Antigravity (native image generation) | — | New per asset set | `--agent antigravity --model <slug from agy models>` |
| Independent review | The other family from the author (author Claude → Codex default · medium; author Codex → `claude-sonnet-5-5` · medium; author Antigravity → Codex) | a material multi-file diff → high; a named high-risk change (below) → the strongest setup | Always new; read-only; gets the diff and criteria, not the author's reasoning | `--worktree current --agent <other> --model <m> --effort medium` (`high` for a material diff) |
| Quick lookup or small question | Answer directly, or Claude Code `claude-haiku-5-5` · low | — | New and short | `--agent claude --model claude-haiku-5-5 --effort low` |

## Opus and the highest effort: named cases only

The strongest setup is `claude-opus-5-5` · high for Claude; Codex has no larger model, so for it the strongest setup is its default model at `xhigh` (its `high` is ordinary routing for material work). It is chosen only for: (1) irreversible or data-risky work, a migration, security-sensitive code, or the independent review of such a change; (2) drafting an A3 decision (architecture, ownership, methodology) for the Human; (3) a capability failure: a cheaper setup failed the acceptance check after one correction cycle with complete inputs. `xhigh` needs the approval of whoever approves the Orchestrator's A2 gates (the Strategic Companion, else the Human) and a recorded reason; nothing else raises effort past `high`. Flags, with the verified findings only in the packet: Claude `--agent claude --model claude-opus-5-5 --effort high --worktree new-child`; Codex `--agent codex --model <Codex default slug> --effort xhigh --worktree new-child` (after that approval). A high-risk review of Claude-authored work runs on Codex at `xhigh`, and of Codex-authored work on Claude Opus at `high`.

## Spread the load across Claude, Codex and Antigravity

- Keep a mission-local view of what each provider reports: remaining share, reset time or UNKNOWN (UNKNOWN is not spare capacity). Before a spawn, prefer the sufficient setup whose provider has the most headroom; below about a fifth of a window, route new work elsewhere unless it is the only sufficient option.
- **Read the headroom, do not guess it.** `orca account list --json` (Orca 1.4.280, verified 2026-11-27) returns under `result.rateLimits` the share used and the reset time of the 5-hour window (`session`) and the weekly window (`weekly`) for `claude` and `codex`, with `status` and `updatedAt`; Claude also has a `fableWeekly` line. Read only those fields: the same answer lists account identities, which never go into a spec, an item or a report. A provider whose `status` is not `ok`, and Antigravity (no figure in that answer), stay UNKNOWN. Codex also writes both windows into each session rollout (`rate_limits` in its `token_count` events).
- Default split of one mission: orchestration on Claude (medium), implementation alternating Claude and Codex by headroom, review always on the other family, bulk reading, first drafts and images on Antigravity.
- Do less before routing more: do direct work when a handoff costs more than it saves, one Worker before several (at most three in parallel unless the packet says otherwise), reuse settled sessions, small packets.
- An Antigravity worker starts in Orca 1.4.269 with `--agent antigravity --model gemini-3.8-flash-low` (verified 2026-11-23); if Orca answers `runtimeNotInstalled`, see [deployment/antigravity/README.md](../antigravity/README.md).
- `agy models` also lists Claude (Opus, Sonnet) and `gpt-oss-120b` slugs. Whether they draw on the Antigravity quota or on the Claude plan is UNKNOWN until observed: check before relying on them as a spill-over route.

## Facts and rules

- **Slugs.** Claude: `claude-opus-5-5`, `claude-sonnet-5-5`, `claude-haiku-5-5`, `claude-fable-5-2`. Codex: the default observed was `gpt-6.2-sol` at effort `high`. Antigravity: run `agy models` (read-only) and use the slug verbatim (the Gemini slugs in this file were observed in `agy models` on 2026-11-23; confirm them before use); some embed a thinking level, so do not infer effective effort from the suffix.
- **Effort.** `--effort` requires `--model`, and neither combines with `--terminal` reuse. Routine work gets `low` to `medium`; `high` on evidence; `xhigh` only in a named case above.
- **Codex** needs `/hooks` trust once per Codex home (the system home and Orca's managed account home) for the AIEWS hooks to run, and works with any account. A home can be out of quota while another answers: check that Codex responds before routing to it.
- **Fallback.** On quota exhaustion, a startup failure or an unavailable model, use another authorized agent that is evidenced as sufficient: implementation Claude ↔ Codex, then Antigravity; review any other family; bulk Antigravity ↔ Codex low. Do not change accounts or provider settings to keep a choice.
- **Session.** Reuse a settled session for the same context and worktree; start a new one for a different domain, stale context or an independent review. A terminal handle alone is not proof of a provider session.
- **Record** requested and effective agent, model and effort; an omitted or inherited setting is not proof of the effective one.

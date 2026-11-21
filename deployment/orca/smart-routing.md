# Smart Routing in Orca

The concrete table behind the provider-neutral [Smart Routing table](../../skills/aiews-orchestration/references/worker-routing.md#smart-routing-table). It is a **maintained heuristic**: a first choice that evidence (capability, quota, sufficiency, rework) overrides. Optimality and savings are unmeasured. Slugs are dated; confirm them in the runtime and never invent one. Flags are from Orca 1.4.265; `orca orchestration worker-start --help` owns them.

| Task | Agent | Model · effort | Session | Orca flags |
|---|---|---|---|---|
| Strategic Companion chat | Claude Code | `claude-opus-5-5` · high | Long-lived: the bot's own | the bot's own session; no worker |
| Project orchestration (one mission) | Claude Code | `claude-opus-5-5` · high | New per mission, kept open | `worker-start --spec-file <jp> --agent claude --model claude-opus-5-5 --effort high --item <n> --keep-open` |
| Data-risky, migration, security-sensitive code | Claude Code or Codex | `claude-opus-5-5` · xhigh, or Codex default · xhigh | New, with the verified findings only | `--model <m> --effort xhigh --worktree new-child` |
| Ordinary implementation (bounded, multi-file) | Claude Code or Codex | `claude-sonnet-5-5` · high, or Codex default (`gpt-6.2-sol` observed) · high | Reuse for the same context and worktree | `--agent claude --model claude-sonnet-5-5 --effort high --worktree current` |
| Mechanical broad edits (rename, formatting, replace) | Codex or Claude Code | Codex default · low–medium, or `claude-haiku-5-5` · low | New; disjoint file ownership if parallel | `--model <m> --effort low` |
| Docs and translation | Claude Code | `claude-sonnet-5-5` · medium–high | Reuse across the documents of one mission | `--agent claude --model claude-sonnet-5-5 --effort high` |
| Independent review | A different agent from the author (author Claude → Codex; author Codex → Claude) | Strong model · high | Always new; read-only; gets the diff and criteria, not the author's reasoning | `--worktree current --agent <other> --model <m> --effort high` |
| Quick lookup or small question | Claude Code | `claude-haiku-5-5` · low | New and short; or answer directly | `--agent claude --model claude-haiku-5-5 --effort low` |
| Images and visual generation | Antigravity (native image generation) | A slug from `agy models`, verbatim | New per asset set | `--agent antigravity --model <slug from agy models>` |
| Free or low-cost bulk (Human-selected) | OpenCode | A slug from `opencode models`, verbatim | New; keep the packet small | `--agent opencode --model <slug> --worktree current` (effort is unsupported) |

## Facts and rules

- **Slugs.** Claude: `claude-opus-5-5`, `claude-sonnet-5-5`, `claude-haiku-5-5`, `claude-fable-5-2`. Codex: the default observed was `gpt-6.2-sol` at effort `high`. Antigravity: run `agy models` (read-only) and use the slug verbatim; some embed a thinking level, so do not infer effective effort from the suffix. OpenCode: run `opencode models` (read-only) and use the slug verbatim.
- **Effort.** `--effort` requires `--model`, and neither combines with `--terminal` reuse. OpenCode takes no effort and needs an existing worktree. Use `xhigh` only where data risk, migration or security justifies it; routine work gets `low` to `high`.
- **Codex** needs `/hooks` trust once per Codex home (the system home and Orca's managed account home) for the AIEWS hooks to run, and works with any account. A home can be out of quota while another answers: check that Codex responds before routing to it.
- **Fallback.** On quota exhaustion, a startup failure or an unavailable model, use another authorized agent (for example Codex → `claude-sonnet-5-5`). Do not change accounts or provider settings to keep a choice. OpenCode is Human-selected and never enters automatic fallback.
- **Session.** Reuse a settled session for the same context and worktree; start a new one for a different domain, stale context or an independent review. A terminal handle alone is not proof of a provider session.
- **Record** requested and effective agent, model and effort; an omitted or inherited setting is not proof of the effective one.

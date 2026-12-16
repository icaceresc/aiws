# Smart Routing in Orca

A short **heuristic** for quota reading, escalation and cross-family review in Orca, paired with [AIWS Orchestration](../../skills/aiws-orchestration/SKILL.md). Optimality, savings and relative prices are unmeasured. This guide carries no static model catalog: confirm live model ids and effort values from each CLI before routing (Claude Code `/model` and `claude --help`, Codex `codex debug models`, Antigravity `agy models`), never invent an id, and never route to a model its provider lists as retired. Exact launch flags belong to `orca skills get orchestration` and `orca orchestration worker-start --help`.

Fast lane: one agent does the task directly; a coordinating agent only for hours of work or parallel parts; independent cross-family review only for risk (public code, security, data, anything irreversible); the guard, checks, CI and the Human's decisions stay in every lane.

## Minimum sufficient setup and named tiers

- **Start small, raise on evidence.** Pick the smallest model tier and lowest effort that can finish the task (small/fast for mechanical edits, lookups and bulk reading; mid-tier for ordinary implementation, configuration, docs, orchestration and standard review). A role never fixes a tier, and a stronger model is never the first answer.
- **Strongest setup and high effort (`xhigh`/`max`) — named cases only.** Reserve top-tier coding/reasoning models for: (1) irreversible or data-risky work, migrations, security-sensitive code, and the independent review of such a change; (2) drafting a Human-level decision (architecture, ownership, methodology); (3) a capability failure where a cheaper setup failed the acceptance check after one correction cycle with complete inputs. `xhigh` or `max` require the approver's OK (Head of Engineering, else Human) and a recorded reason. Never use Codex `ultra` (Orca already controls parallelism).
- **Selective consultant model.** A top model with its own weekly window (such as Claude Fable, `fableWeekly`) is for one focused, read-only question on a hard problem or a second opinion on a high-risk draft, passing only verified findings. Never make it a default, a role or an automatic fallback; its answer is evidence, not acceptance.

## Read the headroom, do not guess it

Each provider has a 5-hour (`session`) and a weekly (`weekly`) window (plus any separate model window such as `fableWeekly`). Never display raw `orca account list --json` output—it contains account identities—so always filter it to quota fields only:

```text
orca account list --json | python -c "import json,sys; r=json.load(sys.stdin)['result']['rateLimits']; [print(p, json.dumps({k: r[p][k] for k in ('status','session','weekly','buckets','fableWeekly') if k in r[p]})) for p in ('claude','codex','antigravity') if p in r]"
```

- **Claude and Codex:** read `result.rateLimits.<provider>` via the filtered command above. Any provider whose `status` is not `ok` stays `UNKNOWN`.
- **Antigravity:** prefer `orca account list --json` when Orca runs. Otherwise run, in PowerShell: `agy -p /usage`; in Git Bash: `MSYS_NO_PATHCONV=1 agy -p /usage` (without `MSYS_NO_PATHCONV=1`, Git Bash rewrites `/usage` to a Windows path and spends a model call instead of printing quota). Image capacity is not reported by `/usage`: treat it as `UNKNOWN` until a synthetic probe returns an image.
- **Spread the load.** Keep a mission-local headroom view (remaining share, reset time, or `UNKNOWN`; `UNKNOWN` is not spare capacity). Among sufficient setups, prefer the provider with the most headroom in **both** windows; below about a fifth (~20 %) of either window, route new work elsewhere unless it is the only sufficient option. Spread by task, capability and headroom rather than forcing equal shares.

## Escalation, cross-family review and fallback

- **Escalate one step on evidence.** Raise effort first on the same model (missed checks with sound reasoning), then step up one model tier within the same family, keeping valid artifacts and passing only verified findings.
- **Independent cross-family review (risk only).** Always route review to a **different agent family** from the author (never the author's family), in a fresh read-only session given only the diff and acceptance criteria. Use mid-tier by default; raise to high effort or the strongest tier only for material multi-file or named high-risk changes.
- **Fallback.** On quota exhaustion, startup failure or an unresponsive model, switch to another authorized setup evidenced as sufficient after verifying it responds (for review, still a family other than the author's). Never change accounts, plans or provider settings to keep a choice; never put a Human-selected free/low-cost agent in automatic fallback; never route to a retired model.
- **Quota insufficient or UNKNOWN:** do the smallest sufficient part directly, shrink the task prompt, move the task to a provider with verified headroom, or wait for the reset. If no sufficient setup has headroom, report the blocker with reset times instead of starting work that will stop half-way.

## Policy, not automation

- Orca passes `--model` and `--effort` unchecked, so an invalid id fails only at startup. Nothing falls back automatically, and Claude Code's `--fallback-model` is not used for Workers. Record requested and effective agent, model and effort separately (omitted or inherited ≠ proof; an Orca Codex Worker without `--model` runs that home's `config.toml`).
- `--effort` requires `--model`; Antigravity models carry their thinking level in the id (pass no `--effort`, and do not infer effective effort from the suffix). Neither `--model` nor `--effort` combines with `--terminal` reuse.
- **Codex** requires `/hooks` trust per home (system or Orca-managed), renewed after any AIWS update that changes a plugin file (`aiws_setup.py verify`, row `trust:codex`). One Codex home can be out of quota while another answers, so check responsiveness before routing.
- **Antigravity** `runtimeNotInstalled`: see [deployment/antigravity/README.md](../../deployment/antigravity/README.md).
- **Sessions:** reuse a settled session for the same context and worktree; start a new one for a different domain, stale context or independent review. A terminal handle alone does not prove a provider session.

# AIEWS after 0.9.400 — research for 0.9.500

Mission JP-AIEWS-09500-R. Sources consulted on **2026-11-27** (local; 2026-11-28 UTC). Baseline: AIEWS 0.9.400,
`main` `2a34a14`. Companion documents: [dogfooding.md](dogfooding.md) (0.9.400 in real use) and
[JP-AIEWS-09500-proposal.md](JP-AIEWS-09500-proposal.md) (the proposed Job Packet).

Evidence labels used throughout:

- **[L]** local measurement or observation on this workstation (details in `dogfooding.md`).
- **[E]** external primary source, quoted; the list with links is in section 4.
- **[I]** inference: a conclusion drawn here from [L] and [E]; not a fact of either.
- **[D]** alternative considered and discarded, with the reason.

Reading limits: the vendor pages are long and were read through a fetch tool that returns the first part verbatim
and the rest as an extract; claims marked *(extract)* come from that second part and deserve a second look before
anything is built on their exact wording. Product documentation carries no page date; the access date stands in.
The hierarchy Human → Head of Engineering → specialist bots → Project Orchestrator → Workers is treated as design
context: nothing here decides it, and a comparison of tools is not an architecture decision.

## 1. What the sources agree on

Five statements appear, in different words, in the current guidance of all three vendors, and they frame the rest.

1. **A check the harness executes beats a rule the model reads.** Anthropic: deterministic means "Claude Code (the
   harness) has to execute this"; "If you keep adding emphasis to a `CLAUDE.md` line and Claude still misses it,
   that's a sign the line belongs in a hook" [E-A5]. OpenAI: "By enforcing invariants, not micromanaging
   implementations"; "Dedicated linters and CI jobs validate that the knowledge base is up to date" [E-O6]. Google:
   "Combine fast deterministic checks with real runtime checks" [E-G5]. This is the direction 0.9.400 took.
2. **Hooks are guardrails, not a security boundary.** OpenAI says it outright (below). Anthropic's hooks page
   says it for one mechanism, "Because the `if` filter is best-effort, use the permission system rather than a hook
   to enforce a hard allow or deny", and notes that "Command hooks execute shell commands with your full user
   permissions" [E-A1]; [I] taken with its sandbox page (section 2.2), the documented place for a hard deny in
   Claude Code is the permission system, not a hook. OpenAI: "Treat tool hooks as a useful guardrail, not a complete
   enforcement boundary" *(extract)*, and a hook "error, timeout, or malformed response can let the tool run"
   *(extract)* [E-O1]. The AIEWS guard is a hook on all three channels.
3. **The author should not be the judge.** Anthropic: "agents reliably skew positive when grading their own work";
   "Separating the agent doing the work from the agent judging it proves to be a strong lever" [E-A2]. Google: "For
   high-stakes changes, run `/swarm` and pin `@verifier` to a different model" [E-G5]. OpenAI: "we've pushed almost
   all review effort towards being handled agent-to-agent" [E-O6].
4. **Every extra agent costs tokens, and a harness component must earn its place.** Anthropic: a full
   planner/generator/evaluator harness was "over 20x more expensive" than a solo run in one comparison (20 min and
   $9 against 6 h and $200); the evaluator "is worth the cost when the task sits beyond what the current model does
   reliably solo" and otherwise "became unnecessary overhead"; "every component in a harness encodes an assumption
   about what the model can't do on its own" [E-A2]. Agent teams use "approximately 7x more tokens than standard
   sessions when teammates run in plan mode" [E-A6]. OpenAI: "subagent workflows consume more tokens than comparable single-agent runs" [E-O4].
5. **Instructions are a budgeted map, with detail loaded on demand.** Anthropic: "target under 200 lines per
   CLAUDE.md file"; Skill descriptions share a listing budget of 1% of the context window *(extract)* [E-A4, E-A7].
   OpenAI: "give Codex a map, not a 1,000-page instruction manual", an `AGENTS.md` of "roughly 100 lines" [E-O6];
   project instructions stop loading at `project_doc_max_bytes` "(32 KiB by default)" [E-O3]. Google: a rule file
   over 24,000 bytes is truncated and always-on rules share a 20,000-token budget [E-G4].

## 2. Matrix: practice → 0.9.400 → gap → option → impact, cost, risk

Impact, cost and risk are judgments on a three-step scale (low, medium, high) with the reason given; none is a
measurement. "Now" in the last column means the change was started in this mission as a first change.

### 2.1 Independent verification and the Evidence Loop

| Practice (source) | State in 0.9.400 | Gap | Option | Impact · cost · risk |
|---|---|---|---|---|
| Separate the judge from the author; a different model for high stakes [E-A2, E-G5] | Review by another agent family is a rule in Smart Routing; the Orchestrator applies it by hand | Works: in this mission a Codex reviewer found a blocker and a major in Claude-authored code that 13 green tests missed [L]. Nothing records which SHA was reviewed by whom | V1: the report check accepts a `--reviewed-sha` claim and compares it with the PR head, so "reviewed" cannot silently refer to an older commit | Medium · low · low |
| Grade outcomes with code-based graders where possible: "Fast", "Cheap", "Objective" [E-A3] | `aiews_report.py check` compares a report with Git, the remote and GitHub | Two of the three delivery reports of this mission got a **false FAIL**: any 7 to 40 hex token in prose is read as a commit id (fixture commits, an agent-memory id, a hash prefix the packet had asked for) [L, `dogfooding.md` section 5]. FAIL is documented as "send it back, never accept" | V2: an unknown hex id in prose becomes REVIEW ("not a commit of this repository"); ids passed with `--commits` keep FAIL | High (first move of every review) · low · low to medium: it softens one verdict, so it is a decision for the Companion |
| Same check, exact refs | Same | `--branch` failed on a remote-only branch; review then found a pre-existing false PASS in `--pushed` [L] | **Now: C2** | High · low · low |
| "20-50 simple tasks drawn from real failures is a great start"; regression evals "should have a nearly 100% pass rate" [E-A3] | Evidence Loop: registered controls replayed against their defect, in CI, pre-receive, pre-commit and turn end | The registry convention (`evidence/controls/`, production under `src/`, tests under `tests/`) does not fit AIEWS's own repository, which has no control registered; in real work the live loop checked nothing [L]. The failures AIEWS has actually had (this mission's four leads, the fire test) live in agent memory and prose, not as replayable cases | V3: a small harness regression set: each real failure becomes one scripted case under `evals/` with a deterministic grader, run per release on each channel that can run it. V4 (larger): let a repository declare its own check command for the turn-end loop, so the loop works outside the fixture layout | V3: high · medium (cases are small; live cases cost quota) · low. V4: high · high · medium: changes what the loop trusts; A3 |
| "the single most useful line in your `CLAUDE.md` is the command that runs it" [E-A5] | The Worker Core tells Workers to run "the required checks"; a project's check command lives wherever its docs put it | No standard place where an adopted repository states its check command for agents | Part of V4, or a one-line convention in `project/context.md` | Medium · low · low |
| The evaluator is itself tuned and read: "Out of the box, Claude is a poor QA agent"; "read the transcripts and grades from many trials" [E-A2, E-A3] | Reviewer packets are written per review; lessons go to the plan | No reusable reviewer brief; each Orchestrator rewrites the rules (read-only, unique scratch folder, never delete, reviewed SHA) [L] | V5: a reviewer brief template beside the Job Packet template | Medium · low · low |

### 2.2 Governance and permissions

| Practice (source) | State in 0.9.400 | Gap | Option | Impact · cost · risk |
|---|---|---|---|---|
| Codex binds a plugin hook approval to the bundle's content: "If a plugin update changes a bundled script, Codex requires a new review even if the hook definition stays the same" [E-O1, E-O7] | `trust:codex` compares the declaration hash only | **False PASS**: after any update that changes a plugin file Codex runs none of the three hooks, guard included, and setup says "1 of 3" or PASS. Algorithm reproduced exactly from the public source [L] | **Now: C1** | High (a control silently off) · low · low |
| Hooks are not an enforcement boundary; a hook error can let the tool run [E-A1, E-O1] | The guard is a hook everywhere and fails open by design; denials are logged, allows are not | No positive evidence that the guard runs on a channel. The live probe cannot show it on Codex because the model refuses the probe's commands first [L] | **Now: C3 (canary)**. Then G1: `verify --live` uses the canary on every channel after an install | High · low · low |
| Flags that switch controls off exist on every CLI (`--dangerously-bypass-hook-trust`, `disableAllHooks`, `features.hooks = false`) [E-A1, E-O1] | The guard denies the skip-permission and full-access flags | It allows the hook-off launch flags and `AIEWS_GUARD=off` for a child agent [L, classifier] | Tried in the pilot and **withdrawn** [D for now]: the independent review found that the first implementation lost existing denials for Codex payloads, covered only part of the real switches (each CLI also has its own disable-feature, bare and safe-mode options; a launch through `orca terminal create --command` or a package launcher passed) and added a slow path. G5: decide first which launch switches are absolute (a policy question), then implement it as its own rule with a base-parity test | Medium · medium · medium |
| "On native Windows, Claude Code runs commands unsandboxed"; hard denies belong to the permission system [E-A8, E-A1] | On this PC the guard hook is the only command-level control for Claude Code; Codex and Antigravity have native sandboxes | [I] The four absolute boundaries could also be native deny rules where the CLI has them (Claude Code `permissions.deny`, Antigravity `Deny` rules, Codex managed hooks "trusted by policy"). That means writing the user's own settings, which AIEWS has always left alone | G2: document the native rules as an optional hardening the Human applies; setup only verifies. **Decision for the Human** (it touches user settings and, for managed config, admin rights) | High · medium · medium |
| Protected `.git` in Codex `workspace-write`; Antigravity recommends a `write_file(.git/)` deny rule [E-O2, E-G5] | The Worker Core tells Workers to commit their work | An agent in a native sandbox may be unable to commit; under Orca the Codex workers of this mission committed and pushed normally, a headless `codex exec` could not in the 0.9.400 validation [L]. Antigravity headless soft-denies: "the run continues, exits `0`" [E-G2], so exit 0 is not success | G3: one paragraph in the Worker Core and the Orca loop: when the runtime denies `.git`, leave the tree, report the exact error, and the Orchestrator commits by path after its checks; a headless Antigravity run is judged by its artifacts, never by exit code | Medium · low · low |
| The guard's rules | Heuristic, tested, documented limits | False positives met in real work: a path containing `pkill`, a quoted test string, a script writing documentation that quotes a flag (2 real denials, both resolved with the file tools) [L] | G4: keep; add the three shapes to the documented limits and, if they recur, a rule for path arguments. No change now [D: loosening rules on one evening's evidence] | Low · low · — |
| A credential in the agent's environment | Exposure sensor at turn end; request ORCA-1 | Still present in the worker's environment on Orca 1.4.280 (checked for presence only) [L] | Keep ORCA-1 open; nothing AIEWS can close alone | — |

### 2.3 Resumable state and observability

| Practice (source) | State in 0.9.400 | Gap | Option | Impact · cost · risk |
|---|---|---|---|---|
| A "structured handoff that carries the previous agent's state and the next steps" [E-A2]; the repository as "system of record" [E-O6] | `project/plans/` with machine-checkable lines, `project/context.md` with one `active_plan:`; read at session start, verified at turn end | Works for the mission in flight [L]. **Closure drift is not checked**: after the tag and the GitHub release, the context and the release note still said "candidate"; `aiews_continuity.py check` passed [L] | S1: fix the two files (done in this mission's research PR). S2: a release-closure check: when the tag of the declared version exists, the release note must not say candidate and the context must name it as adopted | Medium · low · low |
| SessionStart context is capped: each string "capped at 10,000 characters", then replaced by a file and a 2,000-character preview [E-A1] | Session start injects two outputs: the continuity text (about 1,423 tokens, 5,674 characters, with a mission plan) and the memory block (about 484 tokens), per S5 of 0.9.400 | [I] Under the cap today (the cap applies to each string), but nothing tests it: a long plan could take the continuity text over 10,000 characters and silently turn it into a preview on Claude Code | S3: a unit test that the hook's output for a worst-case fixture stays under the cap | Low · low · low |
| Telemetry through a standard: Claude Code exports OpenTelemetry metrics and events (`claude_code.token.usage`, `tool_decision`, `hook_execution_start` *(extract)*) with prompts "Redacted by default" *(extract)* [E-A9]; Codex `turn.completed` carries `usage` *(extract)* [E-O5]; Antigravity headless JSON carries `usage` with `input_tokens`, `output_tokens`, `thinking_tokens`, `cache_read_tokens` [E-G2] | Three separate local files: guard log (denials), continuity output (per session), token meter (computed on demand from transcripts) | No single record of "what the controls did in this task" that a human or AIEWS Monitor could read; no heartbeat [L] | S4: one append-only local event file with a small versioned schema (guard deny/exposure/canary, report-check verdict, live-loop verdict, session start with version and channel); the existing tools write it, nothing reads transcripts. It is the contract AIEWS Monitor would consume. OpenTelemetry export is the later option [D for now: needs a collector and an endpoint decision] | High for observation · medium · low (no content, no values, same rule as the guard log) |

### 2.4 Coordination of bots

| Practice (source) | State in 0.9.400 | Gap | Option | Impact · cost · risk |
|---|---|---|---|---|
| Add a layer only where the task exceeds what one agent does reliably [E-A2]; agent teams cost about 7x "when teammates run in plan mode" [E-A6]; subagents "consume more tokens" [E-O4] | Human → Companion → Project Orchestrator → Workers | [L] Each layer pays a session start: the first call of the four Claude Code sessions of this mission (three workers and the orchestrator) read 51,280 to 55,050 tokens before any work; the meter does not record a first-call figure for Codex, and Antigravity is unread. [I] A Head of Engineering plus specialist leads adds at least one more start per mission and one more handoff where detail is lost, so each lead should exist because it changes a result | B1: before adding bots, state per role the failure it prevents and how that will be measured; the evidence above supports an independent verifier role (QA Lead) more directly than a relay role. **Human decision (A3)**; not started | High · high · high |
| Google's `/swarm` pairs workers with a verifier and a monitor on a shared board; an Orchestrator model "plans and reviews" while an executor implements [E-G6, E-G7] | AIEWS does the same split across sessions and providers through Orca | [I] Comparable patterns; no reason found to move coordination into one vendor's runtime, which would end portability across the three channels | Keep Orca as the coordinator [D: adopting one vendor's team feature as the AIEWS coordinator] | — |
| Orca can now report quota per provider [E-R1, L] | Smart Routing says "keep a mission-local view … or UNKNOWN"; ORCA-4 open | The command exists for Claude and Codex (`orca account list --json`, field `rateLimits`); the AIEWS docs do not name it; Antigravity has no figure | B2: name the command in Smart Routing and update ORCA-4 (done in this mission's research PR) | Medium · low · low |
| A bot woken by its own changes; watchers that pay a session each | ORCA-5, ORCA-6 | Not re-tested here | Keep open | — |

### 2.5 Cost per task and Smart Routing

| Practice (source) | State in 0.9.400 | Gap | Option | Impact · cost · risk |
|---|---|---|---|---|
| Know what a task cost | `tools/token_meter.py` for Claude Code and Codex; baseline on the work PC | Works on this PC for both [L]. Antigravity unread, though its headless JSON and its transcripts are documented [E-G2, E-G1] | C-1: read Antigravity usage (headless `usage` events first; the transcript format needs a look before a promise) | Medium · medium · low |
| Record requested and effective settings (AIEWS's own rule) | Orca keeps the requested agent, model and effort | Effective model is in the transcripts but not printed by `tasks`/`sessions`; effective effort is nowhere [L] | C-2: `token_meter.py tasks` prints the models seen per task; reports quote that line instead of a self-report. Effort stays UNKNOWN until a CLI records it | Medium · low · low |
| Route by headroom | Heuristic table; quota UNKNOWN | Observable now for two of three providers [L] | B2 above; then C-3: a `headroom` view in the meter that merges Orca's figures and Codex rollouts, so routing needs one command | Medium · low · low |
| "Sonnet handles most coding tasks well and costs less than Opus. Reserve Opus for complex architectural decisions or multi-step reasoning"; also subagents on a smaller model, lower effort, clearing between tasks (paraphrase) [E-A6] | Smart Routing: cheapest sufficient setup, Opus for named cases | [L] One mission is not a comparison: per-task figures, with their units and correction cycles, are in `dogfooding.md` section 6 (C2 on Claude Sonnet, C1 and C3 on Codex). No cheaper or dearer run of the same task exists to compare with | C-4: when a first change is cheap, run it on two setups and keep both costs and review outcomes; five to ten such pairs would be the first measured routing evidence. Not started [I: until then savings stay unmeasured, as the current docs say] | Medium · medium (doubles the cost of those tasks) · low |

About S2's numbers: the denominator is 662 Claude Code sessions of the work workstation in one month of mixed work,
and "73%" is the share of cache reads in input-equivalent tokens. Nothing in this section extrapolates a saving from
it.

### 2.6 Instruction and Skill loading, memory scope

| Practice (source) | State in 0.9.400 | Gap | Option | Impact · cost · risk |
|---|---|---|---|---|
| Keep the always-loaded file short: under 200 lines (Claude Code), about 100 lines (OpenAI's own repository) [E-A4, E-O6] | Worker Core: 104 lines, 12,934 bytes, loaded globally on all three channels | Within Anthropic's line target. On Codex, project instructions stop at 32 KiB combined [E-O3]; [I] if the global file counts toward that total, the Worker Core uses about 39% of it before a project's own `AGENTS.md` is read. Whether it counts is not stated on the page | M1: one measured check on Codex (a fixture project `AGENTS.md` of known size after the global core: is its last line still in context?) before any change | Medium · low · low |
| Skill descriptions are always in context under a budget; when exceeded Claude Code "drops descriptions starting with the skills you invoke least" *(extract)* [E-A7]; Codex caps the list at 2% of the window *(extract)* [E-O8] | Ten Skills | [I] The Human's sessions also load Orca's and the vendor's own skills; AIEWS cannot see whether its descriptions are being dropped | M2: measure once per channel whether all ten AIEWS descriptions are listed in a session with the usual plugins | Low · low · low |
| Memory scopes: Claude Code keeps auto memory per project and loads "the first 200 lines or 25KB" of `MEMORY.md` [E-A4]; Antigravity's `/learn` "Proposes before writing" and saves a rule or a skill at workspace or global scope [E-G8] | One store per workstation, shared by all agents, scoped by Git remote; five most recent memories at session start | Recall helped this mission because the relevant memories were the newest [L]. [I] Recency is not relevance; with a busier repository the five newest may all be about something else. No scope for a role or a bot, which the proposed hierarchy would need | M3: recall by match against the task text when one is available (the store already has FTS5), falling back to recency. Role or bot scope waits for the hierarchy decision | Medium · medium · low |
| `AGENTS.md` is read natively by Claude Code only when no `CLAUDE.md` exists [E-A4]; Antigravity reads `AGENTS.md` and `GEMINI.md` at each level up to the repository root [E-G3] | Root `AGENTS.md` imported by `CLAUDE.md` | Consistent with all three; no gap found | — | — |

### 2.7 Installation experience

| Practice (source) | State in 0.9.400 | Gap | Option | Impact · cost · risk |
|---|---|---|---|---|
| Codex: "Non-managed hooks must be reviewed and trusted before they run" [E-O1] | The release note lists `/hooks` as a Human step | With content binding it is a step for **every** release that changes a plugin file, in every Codex home, and until it is done the guard is off there [L]. The trust row did not say so | **Now: C1** (true count and reason). I1: at the end of `install`, name each Codex home that needs `/hooks`, and after it `verify --live` proves the hooks run with the canary | High · low · low |
| Codex managed hooks are "trusted by policy" *(extract)* [E-O1] | Not used | Would remove the manual step on machines the owner administers, by moving trust from a per-user review to machine policy | I2: **Human decision (A3)**: it changes the trust model and needs admin rights. [D] `--dangerously-bypass-hook-trust`: it removes the control instead of satisfying it | Medium · medium · medium |
| Antigravity: plugin hooks "run automatically in the background while the plugin is enabled" [E-G1]; no approval step for hooks is documented (a workspace-trust gate was reported by the research worker without a source and is not relied on here) | Installed with `agy plugin install` | No trust step, so no drift of this kind on this channel | — | — |
| Removed channels leave state | OpenCode removed in 0.9.400 | `~/.aiews/state.json` still lists the OpenCode files of earlier installs; the release note asks the Human to delete them by hand [L] | I3: `plan` reports leftovers of a removed channel as an explicit, optional cleanup the Human approves | Low · low · low |

## 3. Recommended order

Ordered by evidence first, then impact per unit of cost; the proposal turns this into steps.

1. **Close what is silently wrong** (all [L], reproduced): C1 trust false PASS, C2 report check, C3 canary,
   V2 false FAIL of the report check, S1 closure drift, B2 headroom in Smart Routing.
2. **Make the controls observable**: G1 canary in `verify --live`, I1 install message, S4 local event record, C-2
   models per task, S2 closure check.
3. **Turn real failures into a regression set** (V3) and add the reviewer brief (V5): the cheapest way to keep
   steps 1 and 2 from regressing across three channels.
4. **Measure before designing**: M1, M2, C-4, C-1. Each is a small experiment whose result decides whether a
   larger change is worth proposing.
   Left out of the proposal on purpose, each with its reason: C-3 (a `headroom` view in the meter) because
   `orca account list --json` already answers the question for two providers and the third has no source; M3
   (recall by match) because one mission where recency happened to work is no evidence that it fails; G4 (guard
   false positives) is kept as a list of expected verdicts in the regression set (V3) rather than as a rule
   change.
5. **Decisions that are the Human's** before any work: G5 which hook-off launch switches the guard denies, G2
   native deny rules, I2 managed Codex hooks, V4 a general check command for the live loop, B1 the bot hierarchy. Section 2 gives the evidence for each; none is
   recommended as decided.

## 4. Sources

All consulted 2026-11-27. Vendor documentation pages show no publication date; blog posts show theirs.

**Anthropic**
- [E-A1] Claude Code hooks reference: https://code.claude.com/docs/en/hooks (read in full)
- [E-A2] "Harness design for long-running apps", Anthropic Engineering, Mar 24, 2026: https://www.anthropic.com/engineering/harness-design-long-running-apps
- [E-A3] "Demystifying evals for AI agents", Anthropic Engineering, Jan 9, 2026: https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents
- [E-A4] Claude Code memory: https://code.claude.com/docs/en/memory
- [E-A5] Claude Code best practices: https://code.claude.com/docs/en/best-practices
- [E-A6] Claude Code costs: https://code.claude.com/docs/en/costs (read in full)
- [E-A7] Claude Code skills: https://code.claude.com/docs/en/skills
- [E-A8] Claude Code sandboxing: https://code.claude.com/docs/en/sandboxing
- [E-A9] Claude Code monitoring: https://code.claude.com/docs/en/monitoring-usage
- Also read: sub-agents (https://code.claude.com/docs/en/sub-agents), model configuration (https://code.claude.com/docs/en/model-config)

**OpenAI** (the `developers.openai.com/codex/...` addresses redirect to `learn.chatgpt.com/docs/...`)
- [E-O1] Codex hooks: https://developers.openai.com/codex/hooks
- [E-O2] Codex sandboxing: https://developers.openai.com/codex/concepts/sandboxing; protected paths are named on the configuration page as summarized by search (medium confidence; the dedicated section was not opened)
- [E-O3] AGENTS.md guide: https://developers.openai.com/codex/guides/agents-md (read in full)
- [E-O4] Codex subagents: https://learn.chatgpt.com/docs/agent-configuration/subagents
- [E-O5] Codex non-interactive mode: https://learn.chatgpt.com/docs/non-interactive-mode
- [E-O6] "Harness engineering: leveraging Codex in an agent-first world", OpenAI, Feb 11, 2026: https://openai.com/index/harness-engineering/ (read in full)
- [E-O7] openai/codex source, commit `2bf2bdf82c33f4c66ba3f0767b8e4b6a933aac40`, "Bind plugin hook approval to plugin contents (#54619)", 2026-10-16: `codex-rs/hooks/src/engine/plugin_fingerprint.rs`, `codex-rs/hooks/src/engine/plugin_trust.rs` (https://github.com/openai/codex)
- [E-O8] Codex skills: https://learn.chatgpt.com/docs/build-skills; pricing and limits: https://learn.chatgpt.com/docs/pricing

**Google** (collected by an Antigravity worker, `gemini-3.8-flash-medium`; 16 claims re-checked on the official pages by the Orchestrator: 14 confirmed, 2 "not stated")
- [E-G1] Antigravity hooks: https://antigravity.google/docs/hooks.md; plugins: https://antigravity.google/docs/plugins.md
- [E-G2] Antigravity CLI headless: https://antigravity.google/docs/cli/headless.md
- [E-G3] Customization discovery: https://antigravity.google/docs/customization-discovery.md
- [E-G4] Rules: https://antigravity.google/docs/rules.md
- [E-G5] Verification and guardrails: https://antigravity.google/docs/learn/verification-and-guardrails.md; sandbox: https://antigravity.google/docs/sandbox.md; permissions: https://antigravity.google/docs/permissions.md
- [E-G6] Swarm: https://antigravity.google/docs/swarm.md (not re-checked)
- [E-G7] Models: https://antigravity.google/docs/models.md (not re-checked)
- [E-G8] `/learn`: https://antigravity.google/docs/commands/learn.md (not re-checked)

**Orca**
- [E-R1] The version-matched guide and help of the installed CLI, Orca 1.4.280 (`orca skills get orchestration`, `orca account list --help`, `orca orchestration worker-show --help`); public repository https://github.com/stablyai/orca (release v1.4.280, 2026-11-27). Orca has no separate documentation page for these commands that was found; the CLI's own text is the source.

## 5. Not found, and open questions

- No primary source states whether Codex counts the global `AGENTS.md` toward `project_doc_max_bytes` (M1 measures it).
- No Google source describes hook approval, or what happens to a tool call when a hook errors or times out.
- No vendor documents a way to read the effective reasoning effort of a finished session.
- Antigravity quota: an interactive `/usage` panel is documented; no machine-readable source was found, and Orca reports none.
- The exact text of Codex's protected-path rule was not opened; `dogfooding.md` relies on observation instead.

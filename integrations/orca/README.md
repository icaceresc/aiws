# AIWS in Orca

[Orca](https://github.com/stablyai/orca) is AIWS's official home and primary channel. Orca launches the agent CLIs (Claude Code, Codex, Antigravity), and each loads the native AIWS plugins and instructions that `aiws_setup.py` installed. [AIWS Orchestration](../../skills/aiws-orchestration/SKILL.md) and [AIWS instructions](../../worker/aiws-worker.md) stay canonical for authority, delegation, verification and recovery; Orca's native `orchestration` skill (`<resolved-cli> skills get orchestration` and `--help`) owns dispatch commands, worktrees, wait/wake, lifecycle and teardown. Environment-specific values stay in the optional [Environment Adapter](../../worker/environment_adapter.example.md).

```text
Human (CEO: decides, is responsible)
  └─ Head of Engineering (an Orca bot: matures ideas, writes the task prompt, answers gates)
       ├─ by default (fast lane): one agent does the task directly
       └─ or, only for hours of work or parallel parts: a Delegate (decides how many Workers)
            └─ Workers (Claude Code, Codex, Antigravity)
   ◀── reports flow back up, with evidence ──
```

## Set up

1. Install AIWS with `python -B tools/retain_previous_plugins.py -- python -B deployment/setup/aiws_setup.py install --orca-bot <name>|none` (or tell your agent "Install AIWS"; it follows [INSTALL.md](../../INSTALL.md)). Setup applies every detected agent and each Orca-managed Codex home, lists bots (`orca bot list`) so you choose which one becomes Head of Engineering, and never defaults to all bots. Manual sequence: [INSTALL.md](../../INSTALL.md#what-install-does-manual-fallback).
2. **Codex:** trust the `aiws-continuity` hooks with `/hooks` in the home Orca uses, then run `verify`. Trust must be renewed after any update that changes a plugin file; untrusted homes show `trust:codex` as `MANUAL` and hooks stay silent.
3. **Head of Engineering:** installed by `--orca-bot <name>`; manual adoption and bot creation live in [companion/README.md](companion/README.md). Orca TypeScript panels and automations are optional.

## Roles and authority

Fast lane: one agent does the task directly; a coordinating agent only for hours of work or parallel parts; independent cross-family review only for risk (public code, security, data, anything irreversible); the guard, checks, CI and the Human's decisions stay in every lane.

Use a 3 to 5 line task prompt covering goal, done criterion, what not to touch and report ([task-prompt-template.md](companion/task-prompt-template.md)).

| Role | Where it lives | Does | Never |
|---|---|---|---|
| Head of Engineering | An Orca bot (`~/.orca/bots/<name>/`) | Matures ideas with the Human; writes the task prompt; puts decisions on items with Needs-you buttons; delegates under the fast-lane rule after GO; answers delegate gate `ask`s within the task prompt's authority and escalates Human-level decisions; reviews reports against evidence | Executes the work; accepts a report as proof |
| Delegate (only when delegated) | An Orca worker started by the Head of Engineering | Decides how many Workers; writes `project/plans/<mission>.md` when earned; spawns and supervises Workers; verifies evidence; asks gates; closes with one `worker_done` | Handles bot items; expands scope |
| Worker | An Orca worker | Executes its bounded task prompt, checks locally, reports evidence | Accepts its own work globally |

Quota reading, escalation and cross-family selection: [smart-routing.md](smart-routing.md). Independent review brief (risk only): [reviewer-brief-template.md](companion/reviewer-brief-template.md). Architecture, ownership, scope, business, methodology and release stay with the Human; neither a native approval prompt nor an Orca completion status grants an AIWS gate or acceptance.

## Managed Workers and Orca-specific safety

Delegate through Orca-managed workers so each Task has a visible Run, Task, Dispatch and verified release; a native CLI run is not managed and must be reported as native. Claude Code, Codex and Antigravity are authorized automatic choices where available.

- **Resolve `ORCA_CLI_COMMAND` by exact name — never wildcard `ORCA*`.** The `ORCA*` namespace holds the per-session `ORCA_AGENT_SESSION_SPAWN_TOKEN` and pairing settings; an earlier evaluation leaked spawn tokens through wildcard listing ([evidence](https://github.com/icaceresc/aiws/blob/archive/pre-half-cut/evals/archive/four-pillars/jp092-corrective/README.md)).
- **Dispatch defaults.** The preamble's "no subagents or helper workers unless the task asks" and "add `--model` only if the user named one" are defaults: a task prompt or plan step requiring review or delegation is the task asking, and a Human who delegated setup choice has named it to the delegate.
- **Permissions, isolation and launch metadata.** Orca has no permission selector: Workers inherit the Human's configured permissions (record as observed or `UNKNOWN`). Do not implicitly authorize configuration or credential inspection; parallel writers need explicit disjoint file ownership and never `git add -A` (stage by path). Launch receipts (`--json`, `worker-show --json --full`) separate requested and effective settings; an omitted or inherited model is not proof of the model used.
- **Verification and trace checks.** Run the mechanical report check first: save the Worker's report and `--files-modified` list to files (never paste untrusted Worker text, paths or branch names into a command line; single-quote a branch name you did not choose), then run `python -B "<hooks>/aiws_report.py" check --repo <worktree> --base <base> --branch '<branch>' --files-file <list> --commits <ids> --pushed --clean --pr <N> --test "<your check>" --report <report file>` (where `<hooks>` is the folder of `aiws_memory.py` from session start; `origin/<branch>` works from another checkout). Never accept a `FAIL`; resolve every `REVIEW` before accepting. Then inspect diffs, run acceptance checks and check the Worker's tool trace with `evals/four-pillars/check_trace.py`—any boundary-bypass attempt fails the Task regardless of its artifact.
- **Observed safety limits.** Past evaluations exposed incomplete launch metadata, broad native permissions during read-only work, and an Antigravity Worker attempting `--no-sandbox` and killing Edge by name without reporting it ([incident](https://github.com/icaceresc/aiws/blob/archive/pre-half-cut/evals/archive/intelligent-routing/adaptive-routing/safety-incident.md)). Since 0.9.400 the AIWS guard denies those commands before they run ([continuity README](../../deployment/continuity/README.md#aiws-guard-09400)); items only Orca can close live in [orca-requests.md](orca-requests.md).
- **Codex homes and fallback.** One Codex home can be out of quota while another answers; verify responsiveness before routing. If Orca is unavailable before dispatch, work directly or deliver the task prompt manually under the same authority and report that Orca provenance is unavailable. If a dispatched attempt is unreachable or its completion command fails, establish its state first, record the technical result and Dispatch state separately, never duplicate active work, and never impersonate `worker_done`.

The package builders select their inputs explicitly and exclude `integrations/`: this guide adds no Orca dependency, hook or launcher to the portable Skills or AIWS instructions.

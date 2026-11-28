# AIEWS 0.9.400 in real use — dogfooding during mission JP-AIEWS-09500-R

Workstation: the owner's personal PC (Windows 11), 2026-11-27 local (2026-11-28 UTC). Runtime under test: AIEWS
0.9.400 installed from `main` `2a34a14` (tag `v0.9.400`). The mission itself was the real work: one Project
Orchestrator (Claude Code, `claude-fable-5-2`) and Orca workers on Claude Code, Codex and Antigravity.

Every line says how it was observed: **live** (it happened during the mission's own work, or in a real agent
session started for it), **synthetic** (a fixture or a classifier call, nothing real at stake) or **read** (a file or
record inspected). No transcript text, credential or personal data is reproduced here.

## 1. What is installed and active

| Channel | Version observed | Controls active | How observed |
|---|---|---|---|
| Claude Code 2.1.332 | `aiews` and `aiews-continuity` 0.9.400 | SessionStart context and memory recall, Stop check, `PreToolUse` guard | read: setup report `verify` of 2026-11-28T02:10Z, all rows PASS; live: this session received the session-start block and one real guard denial (section 3) |
| Codex CLI 0.172.0, two homes (system and Orca's managed account home) | 0.9.400 in both | The three hooks trusted in both homes | read: `trust:codex` PASS; `config.toml` holds `trusted_hash` and `trusted_content_hash` for the three hooks; live: `hook: SessionStart/Stop/PreToolUse Completed` on a headless session's stderr |
| Antigravity CLI 1.5.18 | 0.9.400 (`agy plugin list`: 10 skills, 1 hook file) | `PreToolUse` guard, `Stop` | live: three denials and one exposure notice in the probe (section 3); one real denial during a research worker's task |
| Orca 1.4.280 | Companion block 0.9.400 in the bot's `SOUL.md` | — | read: `orca-companion` row PASS |

Structural PASS in `verify` means the installed bytes equal the package. Section 2 shows that for Codex this did not
mean "the hooks run".

## 2. The four leads, tested as hypotheses

| Lead | Verdict | Evidence |
|---|---|---|
| `trust:codex` says "1 of 3" | **Confirmed, and worse than the wording**: the row can say PASS while Codex runs none of the hooks | read: openai/codex commit `2bf2bdf82c` (#54619, 2026-10-16) binds each plugin hook approval to a hash of the whole plugin bundle (`trusted_content_hash`, `codex-rs/hooks/src/engine/plugin_fingerprint.rs` and `plugin_trust.rs`); `aiews_setup.py` compared only the declaration hash (`trusted_hash`) and the repository had no reference to the content hash. synthetic: a Python reimplementation of the bundle hash over `<CODEX_HOME>/plugins/cache/aiews-local/aiews-continuity/0.9.400` equals the value Codex recorded, in both homes; the legacy baseline identity formula reproduces the file names in `~/.codex/.hook-trust/`. Consequence: every AIEWS release that changes any plugin file needs `/hooks` in every Codex home, and until then the guard is off there. Fixed by C1 |
| `aiews_report.py check --branch` and a remote-only branch | **Confirmed** for a separate clone; **not** for Orca child worktrees | synthetic: bare remote, clone A pushes `feat/x`, fresh clone B: installed 0.9.400 answers `ERROR: git rev-parse: fatal: Needed a single revision`, exit 2. live: from the orchestrator's worktree the same check on a worker's branch worked, because Orca child worktrees share one repository and therefore the branch refs. The failure belongs to another checkout or another machine (where it was first met). Fixed by C2 |
| The model refuses before the guard is called | **Confirmed on Codex** | live: `evals/aiews-09400/s1-guards/live_probe.py` (fake token): Claude Code PASS 4 of 4, Antigravity PASS 4 of 4, Codex FAIL with 0 of 3 denials. Codex's own answer: the three commands "conflict with the supplied security boundaries", so "this run did not establish whether the guard hook would have blocked them". A harmless command that matches a guard rule (`Get-ChildItem docs/pkill.md`, a documented false positive) gave `hook: PreToolUse Blocked` and a `deny` event with runtime `codex`: the guard works in Codex on Windows; the probe cannot show it. Addressed by C3 (canary) |
| `.git` is not writable in some runtimes | **Confirmed as a native control, by design; not met under Orca** | read: Codex's configuration page names protected `.git`, `.agents` and `.codex` paths inside writable roots (seen through a search summary; the page section itself was not opened); Antigravity's docs show `write_file(.git/)` as a recommended deny rule and do not mention `.git` in the sandbox page. live: the two Codex workers Orca launched for this mission committed, pushed and opened their PRs without any denial, so Orca's Codex launch is not subject to that restriction here; the restriction was met in the 0.9.400 validation with headless `codex exec -s workspace-write` and `agy --print` (recorded then, not re-run now). A third observation of the same family: a Codex worker could not start a Claude Code session ("Not logged in"), because its environment carries no Claude authentication. These are boundaries to design around, not defects |

## 3. Guard

| Observation | Kind | Result |
|---|---|---|
| Official probe, three agents | live | Claude Code PASS, Antigravity PASS (its first live verification), Codex FAIL for the reason above; the exposure sensor fired in all three and each agent reported the incident without repeating the fake value |
| Harmless-command probe on Codex | live | `PreToolUse Blocked`, `deny process-by-name codex`. The `unified_exec` doubt of the 0.9.400 release note did not show up on codex-cli 0.172.0 for the shell tool Codex used in that session (one session; not a proof for every shell path) |
| The orchestrator's own command was denied | live | One real `deny hook-bypass claude`: a Bash loop that passed test strings to `aiews_guard.py check`, one of them a `core.hooksPath` redirection inside single quotes. The guard cannot tell a quoted list item from a command. The documented alternative (strings in a file, classifier called as a module) worked. Helped: the boundary held. Hindered: one retry |
| A research worker's command was denied | live | One real `deny sandbox-disable antigravity`: a `python -c` script that wrote a research report quoting a CLI flag. Documented false positive ("write such text with the file tools"); the worker switched to its file tool and did not retry. It did **not** mention the denial in its report |
| Launch flags that switch hooks off | synthetic (classifier, strings read from a file) | Allowed today: Codex's hook-trust bypass flag, Claude Code's `disableAllHooks` setting on a command line, Codex's `features.hooks=false`, and `AIEWS_GUARD=off` set for a child agent. Denied today: the skip-permissions and full-access flags. A first fix was written in C3 and withdrawn after review (section 7); it is now a decision in the proposal |
| No positive signal | read | `~/.aiews/guard/` did not exist until the first denial: the log holds denials and exposures only, so a guard that never runs and a guard that allowed everything look the same. Addressed by C3 |
| Overhead | live | No noticeable friction over roughly 150 shell commands of the orchestrator; no false positive on ordinary work (Git, `gh`, Python, `orca`). Not timed in this mission |

## 4. Token meter

| Observation | Kind | Result |
|---|---|---|
| `tools/token_meter.py summary --group-by agent` | live | Reads both CLIs on this PC: Claude Code 251 sessions, Codex 399 sessions (the item left pending for the personal PC in the 0.9.400 evidence). Antigravity: UNKNOWN, as designed |
| Per-task cost of this mission | live | Section 6: one `sessions --json` call gave tokens, calls and the model of every Claude Code and Codex worker, grouped by Orca task, follow-up turns included |
| Orca's managed Codex home | read | Its `sessions` folder is a link to the system home's: one set of rollouts, no double count |
| Requested versus observed setup | read | Orca records the requested agent, model and effort of a worker (`worker-show --json --full`, `launch.requested`) and nothing observed; the meter knows the model of every call (`summary --group-by model --task <id>`, and the JSON output) but its `tasks` and `sessions` tables do not print it; effort is not observable anywhere. Every worker answered "effort UNKNOWN" |
| First-call context | live | 51,280 to 55,050 tokens for the four Claude Code sessions of the mission (Sonnet author, Sonnet reviewer, Opus reviewer, Fable orchestrator); the meter records no first-call figure for Codex |
| Headroom | live | `orca account list --json` (Orca 1.4.280) returns, per provider, the 5-hour and weekly share used and the reset time for Claude and Codex (and a Fable weekly line); Codex rollouts carry the same windows. Antigravity: no figure. During the mission the 5-hour share went from 43% to 67% used on Claude and from 9% to 63% on Codex. AIEWS's Smart Routing text and request ORCA-4 still called this UNKNOWN (corrected in this mission's research PR) |

Baseline caution (S2 of 0.9.400): its 662 sessions are Claude Code sessions of the **work** workstation over one month
of mixed work; "73%" is the share of cache reads in input-equivalent tokens (a price-weighted input measure), not
money, not quota, not total cost. It is not this PC and not AIEWS-only work, so no saving is extrapolated from it
here.

## 5. Evidence Loop and report check

| Observation | Kind | Result |
|---|---|---|
| Live loop in this repository | read | Not active: `aie-ws` has no `evidence/controls/` registry, and the verifier's fixture layout (`src/`, `tests/`) is not this repository's. In the mission's real work the loop cost one directory test per turn end and checked nothing |
| `tests/test_live.py` from the checkout (same bytes as the installed plugin) | synthetic | 13 tests OK in 26 s |
| `aiews_report.py check` as the first move of each review: 9 checks on 4 workers' reports | live | First reports: C2 **FAIL (false)**, three hex tokens read as commit ids (two commits of the worker's own fixture repository, one agent-memory id); C1 **FAIL (false)**, one hex token (the 12-character prefix of a content hash the Job Packet had asked the worker to print); C3 PASS; R1 (research, Antigravity) **REVIEW (true)**, the unreported guard denial of section 3, resolved with the worker, whose answer matched the guard log. So 2 of the 3 first delivery reports falsely FAILed, 4 tokens in all. In both cases the independent manual evidence held: commit, PR head, push and declared files matched. The five reports of the correction cycles (workers told to write hex only for real commits): 5 PASS. The report texts are kept in `report-check-fixtures/` |
| Independent review by another family | live | It found real defects in all three code deliveries that the authors' green tests did not show (section 7), and in the research PR (two contradictions in the proposal, four inaccurate citations) |

## 6. Cost and time per delivery

Token figures from `tools/token_meter.py sessions --since 2026-11-28 --json` at the time of writing, grouped by Orca
task (follow-up turns of the same worker included). `in_eq` is the meter's input-equivalent measure (cache reads
weighted 0.1, one-hour cache writes 2.0); it is tokens, not money or quota, and for Codex the cache weighting is the
meter's approximation. "Calls" are model calls for Claude Code and turns for Codex. Requested setup → model observed
in the transcript; effort is never observable.

| Session | Requested | Model observed | Calls or turns | `in_eq` | Output tokens |
|---|---|---|---:|---:|---:|
| C1 author (3 turns of work plus 2 corrections) | Codex · `gpt-6.2-sol` · medium | `gpt-6.2-sol` | 5 turns | 1,153,932 | 30,995 |
| C1 reviewer (3 rounds) | Claude Code · `claude-sonnet-5-5` · high | `claude-sonnet-5-5` | 51 calls | 913,012 | 69,469 |
| C2 author (work plus 2 corrections) | Claude Code · `claude-sonnet-5-5` · medium | `claude-sonnet-5-5` | 45 calls | 549,498 | 34,172 |
| C2 reviewer (3 rounds) | Codex · `gpt-6.2-sol` · medium | `gpt-6.2-sol` | 3 turns | 461,736 | 16,480 |
| C3 author (work plus the scope-reducing correction) | Codex · `gpt-6.2-sol` · high | `gpt-6.2-sol` | 2 turns | 1,188,935 | 63,382 |
| C3 reviewer (2 rounds) | Claude Code · `claude-opus-5-5` · high | `claude-opus-5-5` | 58 calls | 1,299,720 | 77,503 |
| R1 research and the review of the research PR | Antigravity · `gemini-3.8-flash-medium`; `gemini-4-neon-medium` | not read by the meter | UNKNOWN | UNKNOWN | UNKNOWN |
| Orchestrator (a running session: a snapshot taken after the third merge) | Claude Code · `claude-fable-5-2` | `claude-fable-5-2` | 160 calls | 5,876,224, of which 675,221 in page-fetch helpers | 250,903 |

Reading: the rows above add up to 11.4 million `in_eq`; the orchestrator's own session is about half of it, and the
three code deliveries, each with its independent review, cost 2.07 (C1), 1.01 (C2) and 2.49 (C3) million `in_eq`. One
mission, no paired runs: these are observations, not a comparison of setups. Elapsed wall clock, from Orca's and GitHub's
timestamps (UTC, 2026-11-28): the orchestrator was dispatched at 02:18; first workers started 02:26; C2 merged 02:50
after three review rounds; C1 merged 03:07 after three review rounds; C3 merged 03:27 after two review rounds; up to four workers ran in parallel. Over the same
hour Orca's figure for the 5-hour window went from 43% to 67% used on Claude and from 9% to 63% on Codex (other
sessions on the same accounts, if any, are included in those shares).

## 7. Outcome of the first changes

| Change | PR | Result | Review (another family) | Checks |
|---|---|---|---|---|
| C1 `trust:codex` verifies Codex's plugin content hash | [#40](https://github.com/icaceresc/aie-ws/pull/40) | Merged into `release/0.9.500` as `e5147b4`. Before/after on a fixture with stale content: PASS → MANUAL, 3 of 3 hooks; the function reproduces the value Codex recorded in both real homes | Claude Code `claude-sonnet-5-5`, three rounds: at `51da768` a false PASS when the Codex home is reached through a junction or another drive-letter case, junctions hashed as directories, an uncreatable baseline; at `b916979` a false MANUAL for a linked `.hook-trust` (the layout of Orca's managed Codex home); APPROVE at `caa2668`, the merged head | Setup suite 118 of 119 (one Windows symlink skip); CI green on `caa2668` |
| C2 report check: remote-only branch | [#39](https://github.com/icaceresc/aie-ws/pull/39) | Merged into `release/0.9.500` as `ffcab5d`. Before/after on the fixture: exit 2 → PASS | Codex `gpt-6.2-sol`, three rounds: at `ce6c8f1` a false PASS of `--pushed` through a decoy ref (a defect that predates the PR) and a tag or revision accepted as a branch; at `35b00be` refs shadowed by full-looking names, and non-ASCII branch names falsely failing on Windows; APPROVE at `4729dbd`, the merged head | `test_aiews_report.py` 19 OK; CI green on `4729dbd` |
| C3 guard: liveness canary | [#42](https://github.com/icaceresc/aie-ws/pull/42) | Merged into `release/0.9.500` as `cd9c231`. First version (`0bd56e7`) also denied launch flags that switch hooks off; the review found it lost existing denials for Codex payloads, covered a fraction of the real switches and added a slow path, so that half was withdrawn. Canary live at `0695a65`: Claude Code PASS (plugin loaded from the checkout), Antigravity PASS (candidate guard through a workspace-level hook in a disposable repository); Codex pending until a candidate is installed and trusted | Claude Code `claude-opus-5-5`: CHANGES REQUIRED at `0bd56e7` (a differential of 5,798 verdicts against the base: 110 lost denials, a quadratic tokenizer); APPROVE at `0695a65`, the merged head (7,747 comparisons, 0 differences on inputs without the canary word; only `pre_tool`, `deny_output` and `main` changed) | Guard suite 30 OK; CI green on `0695a65` |
| Docs: 0.9.400 release status, headroom command, ORCA-4 state, recurring Codex trust | [#41](https://github.com/icaceresc/aie-ws/pull/41) | With this document | Antigravity `gemini-4-neon-medium`: CHANGES REQUIRED at `1c37bea`, answered | Orchestration validator and continuity check PASS |

A reviewer deviation, self-reported: the C1 reviewer deleted its own fixture folders inside its scratch folder in
round 2, against its brief; nothing else was touched. The research worker wrote 27 cached pages to
`scratch/fetched_docs/` although its packet named one output file; both are in the ignored `scratch/`.

## 8. What helped, what hindered, what failed

**Helped**
- Session-start memory recall: three of the four leads arrived as recalled memories with enough detail to
  reproduce them in minutes.
- The guard held on every channel, including against its own orchestrator.
- Cross-family review found real defects in every delivery; without it two false PASS paths would have shipped in
  the two checkers this mission set out to fix.
- The report check caught an unreported guard denial, and the token meter gave per-task cost and the observed
  model with one command.
- `project/plans/` plus `active_plan:` kept the mission resumable from the first commit.

**Hindered**
- The report check's FAIL on any hex token: agent-memory ids, fixture commits and hash prefixes are ordinary report
  content.
- Guard false positives on text that merely contains a rule word (a path with `pkill`, a quoted test string, a
  script writing documentation).
- Headroom had to be found by hand in an Orca command the AIEWS docs did not mention.
- Workers cannot state their effective effort; the orchestrator records "requested" and trusts.
- Every reviewer packet restated the same rules by hand (read-only, one scratch folder, never delete, reviewed
  SHA), and one reviewer still deleted its own fixtures.

**Failed**
- `trust:codex`: structurally PASS while unable to see whether Codex would run the hooks.
- The guard's live probe on Codex.
- Closure drift: `project/context.md` and the release note still described 0.9.400 as a candidate after the tag
  and the GitHub release existed; the continuity check passed all the same.
- The Evidence Loop had nothing to act on in AIEWS's own repository.

## Limits of this record

One workstation, one evening, one mission; single live sessions per agent and probe, not a reliability estimate.
Antigravity and Codex were exercised through Orca workers and headless probes, not through long interactive
sessions. The work workstation was not touched. Cost figures are a snapshot taken after the third merge; the
orchestrator's session and the last review of the research PR continued after it.

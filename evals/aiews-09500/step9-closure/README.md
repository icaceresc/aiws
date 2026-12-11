# Step 9 — closure of 0.9.500 (JP-AIEWS-09500)

Acceptance (proposal, step 9, and the Human's GO in Orca #54): version, release note with the `/hooks` step stated as
recurring for Codex, the places that said `/hooks` "once", plan and context, the closure check of step 4 shown on a
fixture carrying this version's tag (the real tag does not exist before integration), a rollback rehearsal in an
isolated root, the six READMEs with the same content and a language selector, and the regression set.

Machine: Windows 11, Python 3.13.11, Git for Windows; 2026-11-28. The checks below ran twice: first on a scratch
tree combining `release/0.9.500` (step 4 merged), this branch and PR #49 before it merged; then on this branch's tree
at `8ca70f3` (steps 4, 5 and 6 merged, the release changes and the plan), recorded here. The final PR's head is
checked again before integration.

## What changed

| File | Change |
|---|---|
| `distribution/plugin.json`, the three `aiews-continuity` manifests | version 0.9.500 |
| `distribution/RELEASE-0.9.500.md` | release note: what changes, install, `/hooks` after every update that changes a plugin file, return to 0.9.400, pending decisions, known limits |
| `README.md` and the five translations | version, a "New in 0.9.500" section beside 0.9.400's, `/hooks` recurring in the agents table and the install text, the Head of Engineering role played by the Strategic Companion profile with the Orca bot's name as alias, limits, links to the 0.9.500 note |
| `docs/hero-*.svg` | version |
| `deployment/continuity/README.md` | version in the title |
| `project/context.md`, `archive/pre-half-cut:project/plans/archive/jp-aiws-09500-steps456.md` | adopted version 0.9.500; the plan's closure and release steps |

`INSTALL.md` already said `/hooks` again "after every release" (lines 407 and 431) and needed no change.

## READMEs

All six keep the same language selector (flag, language name, links to the other five, checked by script: each has
the six links) and the same substance, applied by one script so the content cannot drift: the new section has the same
seven points; the agents table, install text and limits say the same in each language. The role text follows the
Companion's wording (option A, Orca #54): the main bot holds the Head of Engineering role and uses AIEWS's Strategic
Companion profile; Orca shows it under the name the user chose in `install --orca-bot <name>` (for example Punky), not
a new setting; a wider hierarchy remains a pending Human decision.

## Closure check on a fixture carrying the tag

The candidate tree in a scratch Git repository (`aiews_continuity.py check .`):

At `8ca70f3`, the same three results (PASS, PASS, FAIL):

```text
== before the tag
PASS: project control in <fixture> is consistent.                     exit 0
== with tag v0.9.500
PASS: project control in <fixture> is consistent.                     exit 0
== tag + note says candidate
FAIL: distribution/RELEASE-0.9.500.md has `Status: **candidate** as [v0.9.500](https://gith`, but tag v0.9.500
exists; the status must start with released or published.            exit 1
```

So the commit that will carry `v0.9.500` passes its own closure check, and the drift 0.9.400 was tagged with would
fail it.

## Rollback rehearsal in an isolated root

`scratch/tmp-*/rehearse.sh <v0.9.400 tree> <candidate tree> <out>` with `aiews_setup.py --root <out>/root --agents
claude,codex --orca-bot none`. Antigravity is left out on purpose: `--root` redirects `CLAUDE_CONFIG_DIR` and
`CODEX_HOME`, not Antigravity's CLI state.

| Step | Result |
|---|---|
| 1. `install` from a `v0.9.400` tree | exit 0, one apply (backup `20261128T123346787162Z`) |
| 2. `install` from the candidate (`8ca70f3`) | exit 0, one apply (backup `20261128T123418401139Z`) |
| 3. `verify` from the candidate | exit 0: `core:claude`, `core:codex`, `plugin:claude` 0.9.500, `continuity:claude` 0.9.500, `plugin:codex` 0.9.500, `continuity:codex` 0.9.500, `memory` PASS; `trust:codex` MANUAL (3 of 3 hooks need `/hooks` in the isolated home, as expected) |
| 4. `rollback --backup 20261128T123418401139Z` with the `CODEX_HOME` install printed | exit 0; it names the next backup (the 0.9.400 install) as `NEXT`, which a return to 0.9.400 does not take |
| 5. `verify` from the `v0.9.400` tree | exit 0: every component PASS at 0.9.400; `trust:codex` MANUAL |

Real profile files before and after (sha256 prefix), unchanged: `.codex/config.toml` `c30cf92228ba48dc`,
`.claude/settings.json` `2471b6baaac73937`, `.claude/plugins/installed_plugins.json` `09d3c47036f0e59c`,
`.claude/plugins/known_marketplaces.json` `1212dd771b241b08`, `.aiews/state.json` `08ee0850b441699d`; the real
`~/.aiews/events` stayed absent. Both runs of the script stopped at step 4 on a fault of the script itself (a
carriage return kept in the Codex home path it read back from Python's output); steps 4 and 5 were run by hand on the
same root each time, with the results above.

## Regression set

`python -B evals/aiews-09500/regressions/run.py` at `8ca70f3`: 15 PASS, 0 FAIL, 0 ERROR, 0 SKIP of 15 cases in 28 s;
with `--target v0.9.400`: 4 PASS, 9 FAIL, 2 ERROR, 0 SKIP (the baseline the set was built to show).

## The rest of CI, locally at `8ca70f3`

Every command of `.github/workflows/aiews-checks.yml`'s `aiews-checks` job (the nine Skill validators, the four
builds, the package and parity checks, the setup, guard, report, events, no-real-home-writes, check_trace, continuity
and memory suites) and the Evidence Loop suite: all exit 0; the checkout stayed clean and the real `~/.aiews/events`
absent.

## Integration, release and installation (after the Strategic Companion's gate, Orca #54)

| Step | Result |
|---|---|
| Final PR #51 `release/0.9.500` -> `main` | head `2489670`, Codex `gpt-6.2-sol` high APPROVE on that SHA, CI 6/6 green (pull-request run 46146802360 and the candidate branch's push run 46146777583, same SHA); merge commit `570cda7` (parents `2a34a14` = `v0.9.400`, `2489670`) |
| Tag | annotated `v0.9.500` (object `853a2a0`) on `570cda7`; `git ls-remote` shows `refs/tags/v0.9.500^{}` = `570cda7` |
| Release | Latest, https://github.com/icaceresc/aie-ws/releases/tag/v0.9.500: the four zips, `aiews-0.9.500-worker.md`, `SHA256SUMS` and `SOURCE.json`, built from an archive of `570cda7` (`verify_plugin_packages.py` OK); after download `sha256sum -c SHA256SUMS` all OK, `SOURCE.json` names `570cda7` and `v0.9.500` |
| CI of the published commit | `main` `570cda7`: aiews-checks, windows-bootstrap, evidence-loop-windows success (run 46147424298) |
| Local clone | `C:/Dev/AIE/aie-ws` fast-forwarded to `570cda7` = `v0.9.500`, clean |
| Remote branches | the 13 branches of the 0.9.500 batches, each an ancestor of `origin/main` before the deletion, deleted; right after (about 13:05 UTC) `git ls-remote --heads origin` listed only `main` (this closure's branch came later and is deleted after its merge) |
| Install | `install --orca-bot punky` through `tools/retain_previous_plugins.py`, exit 0: one apply in the system Codex home (backup `20261128T130611018656Z`); every component PASS at 0.9.500, `orca-companion:punky` PASS; `trust:codex` MANUAL in both homes until `/hooks` |
| Live check | `verify --live`: Claude Code, Codex, Antigravity PASS (Worker Core quoted, 10 of 10 Skills), before and after `/hooks` |
| `/hooks` | in each Codex home (system, Orca's managed account) through an Orca terminal: only the 3 hooks whose source is `aiews-continuity@aiews-local` approved (PreToolUse guard, SessionStart, Stop), each checked before approval; Codex's folder-trust prompt declined; Orca's own hooks unchanged |
| Final verify | both homes exit 0, `trust:codex` PASS ("the 3 aiews-continuity hooks are trusted (recorded hashes match their content)") |
| Event record | `~/.aiews/events/events-v1.jsonl`: 10 events, all valid schema v1 (session starts of the live checks on the three channels, denials imported from the guard log) |

Rollback to 0.9.400, if ever needed (PowerShell, from `C:/Dev/AIE/aie-ws`): `$env:CODEX_HOME='C:\Users\<user>\.codex'; python -B deployment/setup/aiews_setup.py rollback --backup 20261128T130611018656Z`, then `verify` from a `v0.9.400` checkout.

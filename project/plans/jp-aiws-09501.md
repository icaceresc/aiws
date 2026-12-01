# JP AIWS 0.9.501 — back to AI Work System (AIWS) and the Smart Routing hotfix

status: active
commits: authorized

Item #113. Human GO of 2026-11-30. Strategic Companion: Punky (items, evidence review, report). Project Orchestrator: the Orca worker on branch `icaceresc/aiws-routing-hotfix` (Claude Code, `claude-sonnet-5-5`). This plan's writer is the Project Orchestrator.

## Objective

Restore **AI Work System (AIWS)** as the product name, publish a small patch release `v0.9.501` from `icaceresc/aie-ws` (slug and URL unchanged), install it on the personal PC, and update Smart Routing to the catalogs actually offered by the installed Claude Code, Codex and Antigravity and to their quota windows, so the agent on the work PC can install the latest version with its known flow ("install aie-ws, the latest version": `INSTALL.md`, tip of `main`).

## Authorizations that still apply

Isolated branch, commits, branch push, PR, integration after the evidence gate with Punky, tag and release of the hotfix, installation on this PC, and an update of only the managed block of Punky's SOUL. If local hook verification needs it, approving the new package's hooks through the Codex interface (`/hooks`), with evidence only of the package identity and hash, in each Codex home that is available. The work PC only receives instructions: no changes, credentials, access, pairing or automation there. Nothing private in the repository, PR, logs, Job Packets or evidence. No other repositories, bots or the free part of SOUL. No new paid plans or overages; no account changes. Workers: chosen by the Orchestrator with Smart Routing (minimum sufficient, verified headroom); independent review for migration and distribution.

## Decisions (Orchestrator, within the JP; presented at the integration gate)

- **Data home stays `~/.aiews`** (and `AIEWS_HOME`), with clear wording: it is the AIWS data home since 0.9.300. `~/.aiws` stays the AIWS 0.9.2 home, read-only, which holds protected backups and the frozen 0.9.203 store. Moving the canonical home onto `~/.aiws` would collide with those backups and change no result. The setup engine already decides the active state from verified signals, never from dates: the configured home and its `state.json`, the agents' configuration (split-brain scan), the memory-copy record; an unmanaged home or diverging memory stops without writing.
- **Stable identifiers stay**: plugin ids `aiews` and `aiews-continuity`, marketplace `aiews-local`, Skill ids `aiews-*`, script and module names `aiews_*.py`, env vars `AIEWS_*`, component ids and event names. Renaming them would force reinstall and new Codex trust in every home, break the Orca and SOUL references, and break the work PC's known commands, for no gain. The brand changes everywhere a person reads it: descriptions, display names, messages, documentation, the SOUL block and its markers (the old `AIEWS` markers are still recognized and replaced in place).
- Version: patch `0.9.501` (repository convention: annotated tags `vX.Y.Z` on `main`; current Latest release `v0.9.500`).

## Steps

- [x] Baseline: branch `icaceresc/aiws-routing-hotfix` from `main` `df8dd45` (= `origin/main`); Latest release `v0.9.500`; `aiews_setup.py verify` all PASS on this PC (0.9.500, both Codex homes trusted, no legacy hooks, Punky block 0.9.500); CLIs Claude Code 2.1.332, Codex 0.172.0, Antigravity 1.5.20, Orca 1.4.282
- [x] Routing catalogs observed (2026-11-30): Claude `/model` picker, `codex debug models`, `agy models`, `agy -p /usage`, `orca account list --json` (rate limits only); CLI microtasks for Haiku, Fable, Codex Sol, Astra, Luna, Terra, Antigravity Hydrogen, Argon, Neon, Carbon, Flash; image tool probes on Antigravity and Codex
- [x] Implementation: rebrand of the setup engine, plugins, hooks, tools and tests, with SOUL marker compatibility and new tests (home coexistence, one hook installation per provider after a repeated install); version 0.9.501: `cdbe67f` by Worker A (Codex `gpt-6.2-sol` · high, Orca dispatch `ctx_1fd6b4721d46`), report check PASS (41 files, 1 commit)
- [x] Documentation rebrand (READMEs, INSTALL, AGENTS, deployment docs, Skills text, SOUL block) and Smart Routing update (`deployment/orca/smart-routing.md`, `skills/aiews-orchestration/references/worker-routing.md`): `e81f37d`, `696e5c6` (Orchestrator); READMEs and hero `2dbf7a6` by Worker B (Antigravity `gemini-4-hydrogen-medium`, dispatch `ctx_5633ec73e355`), report check PASS (8 files, 1 commit); `check_routing.py` PASS
- [x] Release note `distribution/RELEASE-0.9.501.md` and install evidence `evals/aiws-09501/install.md` (isolated rehearsal with real Claude Code and Codex CLIs: 0.9.500 → candidate → repeat → rollback → 0.9.500 PASS; legacy home byte-identical)
- [x] Repository checks and isolated installs with synthetic homes; independent reviews (migration and distribution): local CI and `aiews-checks` PASS; isolated rehearsal with the real Claude Code and Codex CLIs repeated on `d1fe053` (0.9.500 → 0.9.501 → repeat → rollback → 0.9.500 PASS, legacy home identical); read-only `plan` against this PC's installation: UPDATE everywhere, Punky block replaced in place, no CONFLICT. Review A (`claude-opus-5-5` · high, setup code by Codex): APPROVE in two rounds (fixes `83d20f4`); review B (Codex `gpt-6.2-sol` · high, docs, Skills, routing, distribution): APPROVE in round 4 on `d1fe053`
- [x] PR #54 and integration gate with Punky (`ask`): required checks PASS on `d1fe053`; the gate asked to drop account quota figures and the read time from versioned docs, to say "retirement announced by Google" for Argon, Flash and GPT-OSS, and to integrate by squash (GitHub allows it; no merge policy is declared), without rewriting the branch
## Blocker (2026-11-30)

The required checks of PR #54 did not run on head `992fc31` (the gate's corrections): GitHub Actions refused the three jobs before they started ("recent account payments have failed or your spending limit needs to be increased"; run 46445178289). They passed on `d1fe053`; the delta is documentation and one message string in `evals/aiws-09501/check_routing.py`. The full CI command list passed locally on `992fc31` in a clean clone (Windows, EXIT 0, clean tree). The Companion did not answer the choice (fix billing and re-run, accept local evidence, or wait); the Orchestrator chose to wait, because the Job Packet stops on a required check that did not run and billing is the Human's. Nothing was merged, tagged, released or installed live.

To continue: once the Human has resolved Actions billing, re-run the checks of PR #54 (`gh run rerun 46445178289 -R icaceresc/aie-ws`, or push the next commit) and confirm the three required checks PASS on the PR head; if the head changed, verify again; then carry out the remaining steps below. The authorizations above still apply (squash integration with a clean message without account quota figures, tag, release, installation here with backup, Punky's managed SOUL block, Codex `/hooks` through the Codex interface).

- [ ] Squash-merge PR #54, annotated tag `v0.9.501` on the squash commit, release with the assets of v0.9.500's layout (four zips, Worker Core, SHA256SUMS, SOURCE.json) built from the tag in a clean checkout, verify it is Latest
- [ ] Install on this PC with backup; verify version, providers, no duplicated hooks, SOUL managed block, clean-checkout verify; Codex trust per home
- [ ] Close: plan `completed` with the install evidence, context `active_plan: none`, through a closure PR into `main` after the tag (no retag), report to the Companion

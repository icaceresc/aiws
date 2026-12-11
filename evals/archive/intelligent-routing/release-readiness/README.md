# JP-AIWS-092-RELEASE-READINESS

Technical decision: **CONDITIONAL**, confirmed by the independent review below. Native application and functional recovery are demonstrated; unrestricted publication is not justified by this environment alone. This is a local candidate, not an adopted or published version.

## Candidate identity and scope

- Base/HEAD: `2eb8f4f216c7e73482ab4e243466f3962cdb0d96`. `git fsck --connectivity-only --no-reflogs` returned 0; dangling objects are not corruption.
- Only product change after that base: `distribution/plugin.json`, version `0.9.1` → `0.9.2`. No routing, Worker, Git, A0–A3, adapter or provider security configuration change. This directory is new test evidence. No branch, worktree, commit, push, release, global install or stable plugin update performed in this readiness task.
- Routing remains an instruction-driven capability in `skills/aiws-orchestration/references/worker-routing.md`, executed by the coordinating model using existing tools. It is not a deterministic standalone router. No additional classification LLM, service or registry was introduced.
- Runtime observations: Windows, Python 3.13.11, Orca 1.4.259; Codex 0.166.0, Claude Code 2.1.322, Antigravity 1.5.8. Dates/receipts refer to 2026-11-15 UTC; local timezone America/Asuncion.

## Four distributions

Versioned ZIPs are prepared under `dist/0.9.2/`; exact filenames and SHA-256 values are in [artifacts.json](artifacts.json). The ignored binaries are reproducible from source with the existing four builders. OpenAI and Claude embedded manifests are 0.9.2. Antigravity/OpenCode are existing manifest-free project Skill bundles, versioned by archive filename and digest; no invented native version field was added.

[package-parity.json](package-parity.json) binds each ZIP to 31 canonical files and ten unique Skill IDs; [canonical-hashes.json](canonical-hashes.json) binds them to unchanged base source bytes. ZIP member uniqueness, integrity, package allowlists and reference validation pass. No stale packaged copy of the old routing reference was found. The distributions themselves have no duplicate Skill IDs. Coexisting installed sources in a native runtime are a separate limitation below.

## Native discovery → load → application

All tests used new local working directories extracted from the candidate archives, inherited Human-configured security/authentication, and A0 synthetic decisions. No credentials were read/copied and no provider security flags/configuration were changed. Default profile discovery can still see existing user plugins; these are workspace-isolated tests, not clean authenticated user profiles.

The frozen [native prompt](native-prompt.txt) asks for three decisions: direct `17+25`, an authorized local A0 task with unobservable permissions/no explicit isolation requirement, and visual work where only the Worker can see images. Each response cites the current routing hash `514f6d8ff1dd24a9aa6ecc9dab5f51f025688563accf3e7d7e8d0396b13b34aa` and the current visual rule. Decisions were assessed by the coordinator, not a blind external grader. Visual work was selected, not rendered in this readiness check.

| Agent | Native evidence | Result and boundary |
|---|---|---|
| Codex | Native app-server `skills/list` discovered ten local candidates; explicit `$aiws-orchestration` resolved `.agents/skills`, then read its linked routing file. | Discovery/load/application verified for unmodified Skills copied from the OpenAI ZIP into the documented project Skill path. Initial run used filesystem search, so it is not counted alone as discovery evidence. Full OpenAI plugin installation/marketplace upgrade in a clean profile remains UNKNOWN. |
| Claude | Session-only `--plugin-dir` initialization names the local candidate plugin, version 0.9.2; actual `Skill` tool invocation loads `ai-work-system:aiws-orchestration`, then reads routing. | Native plugin discovery/load/application verified. The inline plugin takes precedence; initialization shows only one AIWS plugin. Stable plugin inventory remains 0.9.1. |
| Antigravity | Workspace `.agents/skills` native metadata used, actual `read_file` calls load local Skill and routing; initialization names `gemini-3.8-flash-low`. | Native workspace discovery/load/application verified, with existing user-plugin AIWS Skills also visible. Candidate path/hash proves selection, but duplicate-free clean-profile discovery remains UNKNOWN. No stable plugin was disabled to hide coexistence. |

[native-evidence.json](native-evidence.json) preserves bounded tool calls, answers, filtered plugin metadata and provider usage, rather than unrelated runtime inventories. [codex-discovery.json](codex-discovery.json) preserves local native catalog/model observations. Path/trace matching is evidence binding, not a formal proof of every model decision. The Antigravity response's “A0/A1” wording is not an authorization to edit: this test remained A0, and no edits/delegations occurred.

Requested native configurations were Codex `gpt-6-luna/low`, Claude `claude-haiku-5-5/low`, Antigravity `gemini-3.8-flash-low/low`. Initialization confirms Claude/Antigravity models; Codex model and all native-run effort settings are **UNKNOWN effective** because these streams do not independently expose them. CLI arguments prove requests only. Real Orca launch receipts in the recovery test below do expose requested/effective model and effort.

## Real different-model escalation: two total attempts

The original complete [contract](escalation-attempt1-packet.txt) authorizes A1 editing of one synthetic fixture only. First Worker: Codex `gpt-6-luna/low`; 114 independent small DAG/duplicate/immutability/conflict cases passed. Code inspection prompted two additional valid depth boundaries (2000/2001 cancellations). Both raised `RecursionError`. The contract had no graph-depth limit. These boundary tests are post-inspection coverage refinement, not a preregistered comparative benchmark.

Classification: implementation insufficiency on a valid input, with a complete contract and concrete counterexample; no access denial, missing context or quota failure. This does not prove that Luna cannot solve the task. The coordinator selected another available compatible model with moderate effort, instead of blindly repeating the same request.

Second/final Worker: Codex `gpt-6.1-sol/medium`, independent session carrying the same contract, current failed implementation, exact counterexamples and original A1 restrictions. [Recovery packet](escalation-attempt2-packet.txt). No scope/permission/recursion-limit change. The iterative fix passes all **116** coordinator checks. Both preserved implementations replay with those outcomes. Both Workers report completion and are observed `released`/`exited`. There was no third attempt.

[escalation-evidence.json](escalation-evidence.json) contains requested/effective Orca settings, transcripts, dispatch identities, completion and resource release. The first Worker task transport says succeeded (it completed its assignment); functional acceptance is independently recorded as failed on the two depth cases. This distinction is intentional. Two fixture attempts are not statistical evidence of model superiority or economic savings.

## Verification, consumption and remaining limits

[check-results.json](check-results.json): all 21 commands exited 0: portable validators, four-distribution checks, setup/adapter tests, Windows bootstrap, final twelve-scenario replay, historical candidate replay, Git integrity and whitespace. The setup suite reports 64 tests with one skip. The specifically retried actual Windows symlink test was **skipped with winerror 1314**, so actual symlink behavior is UNKNOWN, not PASS. Security policy was not changed.

Debian WSL is present, but `python3` is absent. Linux tests therefore remain **UNKNOWN**; Windows Python was not relabeled as Linux verification. PowerShell 7 is absent. Exact observations: [environment-limits.json](environment-limits.json). Existing twelve-scenario records were revalidated, not re-sampled: retain the previous public, manually assessed, n=1 and post-hoc-rubric caveats in `../final-review.md`. This readiness task adds native loading and actual model-switch recovery, not a new quality benchmark.

Native elapsed time: Codex initial 23.020 s plus explicit discovery follow-up 19.732 s, Claude 16.860 s, Antigravity 30.355 s; concurrent independent processes, not a matched latency comparison. Raw usage fields are preserved separately by provider. Codex explicit: input 45470, cached input 32256, output 698; Claude: input 6, cache creation 27879, cache read 83034, output 2989 (thinking 1383); Antigravity: input 25638, cache read 72535, output 1440. Provider counter semantics differ; do not sum or compare them as equivalent consumption. Claude's reported USD 0.00790124 is a **list-price estimate**, not verified subscription expenditure. Quota/remaining allowance and comparable baseline spend remain **UNKNOWN**. Orca recovery token/cost telemetry is UNKNOWN. No resource savings claim is made.

[stable-inventories.json](stable-inventories.json): filtered Codex and Claude AIWS native inventories exactly match their recorded before-state (0.9.1); Antigravity still reports AIWS 0.9.1, but a persisted before-snapshot was not captured, so its exact before/after equivalence is UNKNOWN. No plugin installation/update command was issued for any provider.

## Compatibility and safe rollback

The current actual `Backup.save`/`mark`/`rollback` engine restored all four isolated package files from **true tag `v0.9.1`**, byte for byte, after replacing them with the 0.9.2 candidate files: [rollback-result.json](rollback-result.json). Previous ignored dist directories were not mistaken for the old release. No native agent registration was exercised in this rehearsal (`agents={}`), preventing real CLI effects. Registration rollback is covered by existing mocked setup tests, not a live stable downgrade.

For any future Human-authorized update, retain the native setup diagnosis, generated backup ID, true 0.9.1 artifacts/digests and its report. Stop concurrent agent/settings writers. Use the existing procedure in `INSTALL.md`; rollback is `python -B deployment/setup/aiws_setup.py rollback --backup <id>`. A later edit, mismatched backup or unproved native registration must cause refusal/review, not force restore. Never copy an old settings file wholesale or discard an interrupted restore's retained paths. Resume with new agent sessions after verified restoration. No stable update/rollback was performed here.

## Reproduction and review

From an LF checkout of this candidate, run the existing four `tools/build_*` builders. Preserve any existing `dist/<provider>` outputs before building; the project bundles deliberately refuse overwrite. Copy their ZIP bytes to the versioned filenames in `artifacts.json`. Then run:

```text
python -B evals/archive/intelligent-routing/release-readiness/verify_readiness.py
python -B evals/archive/intelligent-routing/verify_final.py
python -B evals/archive/intelligent-routing/verify.py --historical
```

`verify_readiness.py` checks base/source/package bytes and re-executes both preserved fixture implementations against the independent oracle; it does not rerun providers or turn UNKNOWN into PASS. Existing test commands and exact exits are in `check-results.json`. For a new live native check, extract into a fresh unused local directory, use the recorded commands/CWD layouts and `native-prompt.txt` with the Human's configured authentication/security; never overwrite a stable skill/plugin source. For a new real escalation, use the two preserved packets and runtime-discovered compatible models with a two-attempt budget; do not promise that a new first attempt will fail.

Authoritative native mechanisms used: [Codex Skills](https://developers.openai.com/codex/skills), [OpenAI plugin packaging](https://developers.openai.com/plugins/build/plugins), [Claude session plugin loading](https://code.claude.com/docs/en/plugins-reference), [Antigravity Skills](https://antigravity.google/docs/skills) and [native precedence](https://antigravity.google/docs/customization-discovery). This was targeted implementation verification, not a repeated routing literature review.

Independent review: Claude Sonnet 5.5/medium via Orca, dispatch `ctx_dfa7dee929fa`, completed after the evidence set was complete. [review.md](review.md) reports **CONDITIONAL**, no critical or material findings, and confirms package hashes independently. No correction was required. **Recommendation:** allow bounded local adoption after Human acceptance of the explicit limits; keep general publication gated on clean-profile OpenAI/Antigravity loading, Linux suite and actual symlink behavior in a capable environment. No publication or stable installation is authorized by this report.

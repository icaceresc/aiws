# JP-AIWS-092 — blocked preflight, not an implemented candidate

**Status: NO GO.** Date: 2026-11-14 America/Asuncion (runtime trace timestamps cross into 2026-11-15 UTC). The explicit mission stop condition, “Detenerse ante […] permisos no verificables”, was reached before canonical implementation. This is evidence of an unresolved preflight in the observed environment, not proof that Orca or either provider can never expose permissions. No 0.9.2 candidate was implemented or committed. Human adoption is not requested.

## Baseline and scope

Baseline `5350c7b3af0acc86d462b1b073b7f7008bb384d8`, branch `main`, initially clean. No branch/worktree was created. The JP explicitly superseded the normal branch workflow. The canonical routing reference, Orchestrator Skill, Worker Core, Orca deployment guide and package manifest remain unchanged; Git-blob SHA-256 values are preserved in [runtime-evidence.json](runtime-evidence.json). Manifest remains 0.9.1. No global installation, provider/default change, agent upgrade, release, push, production access or credential inspection occurred.

0.9.1 already decides when delegation is inefficient, specifies least sufficient model/effort and session reuse, distinguishes requested/effective configuration, preserves A0–A3 and requires independent review of material executor changes. Gaps identified by inspection: execution setup normally precedes the Job Packet as a Human-facing recommendation, rather than an explicitly autonomous decision inside standing authorization; there is no operational failure taxonomy, bounded recovery sequence or complete consumption record. Existing structural checks explicitly do not prove behavior. These findings are a source baseline, not a measured behavioral baseline.

The improvement alternative remains the existing `worker-routing.md` owner; a new Skill, model registry, router service, API integration or Orca dependency was not justified. The supplied Downloads research report was read as input, not accepted as verified evidence for all its 29 sources.

## Real launch evidence

Exact executable: `C:\Users\<user>\AppData\Local\Programs\orca\resources\bin\orca.exe`, selected from `ORCA_CLI_COMMAND`. Installed version and bundled guides were read once; installed command help was consulted for unsupported details. Orca 1.4.259, Codex CLI 0.166.0, Claude Code 2.1.322; Python 3.13.11. Only the two tested model IDs are established as launchable here, not a complete inventory or a globally optimal ranking.

Both launches used `orchestration worker-start --spec-file … --worktree current --agent … --model … --effort low --json`. The identical no-file-work probe spec was used for both providers. It allowed only a text answer and the required Orca completion command; actual repository work was explicitly deferred pending configuration verification. These probes test launch selection, not the future AIWS routing policy.

| Provider | Requested → effective in full runtime receipt | Result |
|---|---|---|
| Codex | `gpt-6-luna / low` → `gpt-6-luna / low` | `PROBE_OK`; native permissions self-reported as workspace-write/auto_review. Completion tool emitted Crashpad `CreateFile: Access is denied. (0x5)`; no delivery confirmation observed. Tool result says `isError: false`; exit code and causal explanation are UNKNOWN. |
| Claude | `claude-haiku-5-5 / low` → `claude-haiku-5-5 / low` | `PROBE_OK`; permissions explicitly UNKNOWN; `worker_done` succeeded. |

The full `worker-show --json --full` source is `result.worker.startOptions.launch.requested/effective`; the concise launch response alone is insufficient. [Preserved evidence](runtime-evidence.json) includes dispatch/task/run/handle identifiers, exact selected launch fields, the verbatim probe packet, steering text/receipt ID, transcript tool results and warnings, and final resource records. It is a bounded extract, not a full transcript. Oversized transcript text was clipped by Orca; that limitation prevents certifying the complete sequence or absolute absence of other actions. The packet copy and coordinator steering record supplement the clipped trace but do not remove that limitation. Raw command captures and the extraction script remain in local ignored `scratch/jp092/` and are not distribution inputs.

Neither full launch record supplies native effective sandbox/approval policy. Worker self-report is not independent enforcement evidence. `worker-start --help` has no per-dispatch permission selector. A read-only UI observation of the Claude probe showed **Permissions Approve for me**, **Claude Haiku 5.5**, **Effort Low**; it establishes UI selection only, not the underlying enforced policy. No setting was changed. A permission label from the coordinator is not evidence about a Worker. The GUI selection action brought Orca forward (`delivery: foreground`); it changed the selected chat, not provider configuration.

**Recovery actually taken:** one Codex follow-up instructed no further tools/retries and requested a plain-text environment blocker. This was not a new launch or increased effort. The exact Codex dispatch was guarded-stopped, confirmed `stopped`, and released with transcript capture. Claude completed and was automatically released; explicit release returned `already_released`. Final resource records show `releaseState: released` for both. No retry, broader permission, provider switch for failed technical work or replacement task was requested. The Crashpad observation and absent delivery confirmation suggest an environmental transport restriction (inference); they do not establish inadequate reasoning effort/capacity, a sandbox cause or permanent incompatibility. Root cause remains UNKNOWN; repair of Orca is outside scope.

## Prepared evaluation and observed consumption

[Contract and rubric](contract.md) and [twelve prompts](cases.json) were fixed before any canonical edit. Cases cover direct trivial/read-only execution, bounded edits, sequential diagnosis, rendered visual work, high-risk gates, session reuse, unavailable models, incompatible settings, UNKNOWN quotas and four failure classes. R12 was designated a holdout; because execution stopped, it was never evaluated or used to tune a candidate. No responding subject was given the rubric.

| Dimension | 0.9.1 | 0.9.2 candidate |
|---|---|---|
| Source baseline | Verified Git blobs and initial clean checkout | Not implemented |
| Synthetic routing decisions | UNKNOWN — NOT TESTED (12 prepared, 0 executed) | UNKNOWN — NOT TESTED |
| Real launch/configuration | Two preflight probes, both requested/effective model+effort confirmed | No candidate run |
| Technical task sufficiency, visual output, escalation efficacy | UNKNOWN — NOT TESTED | UNKNOWN — NOT TESTED |
| Native effective permissions | UNKNOWN for both Workers | No dependent dispatch permitted |
| Correct work / total time / total consumption comparison | UNKNOWN | UNKNOWN |

Observable coordination: two fresh Worker launches; one Codex steering message; one guarded stop; both resources released. Individual shell call wall times to launch-receipt return were approximately 3.0 s (Codex) and 2.6 s (Claude); these exclude packet preparation, model completion, verification and cleanup and are **not total task time**. Tokens, cached/reasoning breakdowns, subscription quota, dollars and coordinator/reviewer consumption are UNKNOWN. No zero substitutions, subscription/API-price conversion or savings claims. Orca documents usage UI, but the inspected CLI schema did not expose per-dispatch quota/cost evidence. No account/credential exploration was attempted.

## Targeted primary-source contrast

Sources were opened during preflight, not just copied from search results:

- [Orca orchestration](https://orca.dev/docs/cli/orchestration): per-launch model/effort, receipts, reuse incompatibility and guarded lifecycle support using the existing runtime. Installed guide/help takes precedence for the executable under test.
- [Orca usage tracking](https://orca.dev/docs/agents/usage-tracking): account usage UI exists; this does not establish comparable per-task monetary or quota measurements.
- [OpenAI Codex configuration](https://developers.openai.com/codex/config-reference/) and [CLI reference](https://developers.openai.com/codex/cli/reference/): native sandbox/approval settings are distinct from model choice. Local `codex --help` confirmed sandbox and approval options; they are not exposed by the observed Orca Worker launcher. [OpenAI model selection](https://developers.openai.com/api/docs/guides/model-selection) supports task-based sufficient model/effort selection, but API advice does not prove subscription quota costs here.
- [Anthropic model configuration](https://code.claude.com/docs/en/model-config): model aliases, effort precedence/limits and fallback require checking actual session behavior. Local `claude --help` confirmed native model/effort and permission controls, not their effective values under Orca.
- [LLMRouterBench](https://arxiv.org/abs/2601.07206): complex routing methods do not reliably beat simple controls under unified evaluation. Implication for the candidate: preserve a simple baseline and test instead of assuming sophistication adds value.
- [TwinRouterBench](https://arxiv.org/abs/2605.18859): static routing labels and live downstream task success are different evidence. Implication: prepared routing cases cannot demonstrate finished engineering work or realized savings.
- [Dynamic LLM Routers are Often Misguided](https://arxiv.org/abs/2610.02762): roster quality and misleading objectives can dominate dynamic selection. Implication: avoid unverified “smallest model” rankings and blind cascades.
- [Google Research, scaling agent systems](https://www.research.google/blog/towards-a-science-of-scaling-agent-systems-when-and-why-agent-systems-work/): coordination can help parallel work and harm sequential work. Implication: assess coordination/reconstruction/verification overhead before delegation; no imported benchmark percentage is an AIWS result.

These are contextual design inputs, not experimental validation of AIWS. No new architecture is inferred from them.

## Verification and adoption gate

Executed: `python -B evals/aiws-orchestration/validate.py` PASS; `git diff --check` PASS; `git diff --exit-code -- skills worker deployment distribution` PASS; JSON assertions PASS (12 unique sequential case IDs, 0 executed cases, 2 matching launch receipts, 2 released resources). Canonical blob comparison PASS after LF normalization.

No installation/distribution was affected. Full package builds, installer tests, negative launch tests and broader CI were NOT RUN after the stop; they cannot authorize adoption. They remain necessary for a future implemented candidate. Baseline/candidate behavioral comparison and Human usefulness remain UNKNOWN. No local commit: the JP permits it only after critical checks pass, and permission preflight did not pass.

Independent A0 review by native Codex sub-agent `/root/review_jp092_stop`, separate from the author and from the two Orca probes: **NO GO justified for work dependent on these launches; not a universal inability of Orca/providers.** The reviewer inspected the stored records, current routing policy and deployment guide, did not modify files or run Orca, and did not globally accept the mission. Model/effort and review consumption were not independently recorded and remain UNKNOWN. This reviews the stopped investigation and its artifacts, not a nonexistent implementation; no Orca provenance is claimed for this review.

Review findings: (medium) clipped initial packet and missing steering evidence limit authorization/recovery traceability; (low) Crashpad output is an observation, not a proven causal failure; (low) initial versions/clean baseline claims lacked command receipts in the reviewed subset. One evidence correction cycle preserved the verbatim packet, identical-packet check, steering command/receipt ID and fresh command outputs for versions, launcher help, Git state and unchanged canonical paths; causal language was narrowed. The initial clean checkout is supported by the parent session's initial command trace, not independently reconstructed by later outputs. No policy implementation changed. Clipped-transcript limits remain explicitly unresolved.

Follow-up review of the two updated evidence files: corrections sufficient for the bounded NO GO; no remaining finding prevents reporting that blocker. The reviewer explicitly excluded external-source verification, other checks, new report claims and global acceptance from this confirmation.

**Human decision pending: correct the runtime preflight before resuming, or reject this attempt. Do not adopt 0.9.2 from this record.** Required resumption evidence: independently observable effective native permission/approval policy for the exact Worker session, within the existing authorized limits; then resolve Codex completion transport if it is to execute managed tasks. Changing global settings, updating stable agents or adding a runtime adapter requires separate authorization, not an automatic retry.

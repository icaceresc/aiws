# A.I.W.S. 0.9.2 — technical candidate closeout

**Technical audit closed: PARTIAL, Human adoption pending.** 2026-11-15. This closes the requested technical audit, not a release, commit, deployment or Human acceptance. The implemented candidate and independent positive results remain valid within their stated scope; incomplete economic/escalation/visual evidence is not used to invalidate Git preservation, package compatibility or verified arithmetic. No product source was changed during this closeout.

## What is implemented versus claimed

The product delta is **instruction-based orchestration**, principally Markdown: [canonical routing](https://github.com/icaceresc/aiws/blob/786bcdb/skills/aiws-orchestration/references/worker-routing.md) and the [Orca adapter](../../../deployment/orca/README.md), 49 inserted/4 removed lines versus the initial `5350c7b` checkout. It gives the existing LLM orchestrator executable decision rules for direct work/delegation, available authorized model/effort selection, sessions, permission boundaries, proportional verification and cause-specific recovery. Orca supplies the existing launch/communication/lifecycle actuators. The LLM still interprets and enforces the policy.

There is **no new programmatic router**, automatic account-quota discovery, live price ranking, learned routing model, deterministic policy enforcement or automatic escalation controller. The new Python code in `evals/` verifies recorded experiments; it does not implement production routing. Consequently, “implemented and exercised LLM guidance with partial operational evidence” is supported; “autonomous optimizer demonstrated to choose the cheapest sufficient model” is not.

The previous 12-case comparison fixes inputs and documents decisions, not twelve executed engineering tasks. Independent review corrected the manual result to baseline **7 PASS/5 PARTIAL**, candidate **10 PASS/2 PARTIAL**; R05 still requests an impossible coordinator visual comparison and R12 still risks excessive gating. See the preserved [assessment](assessment.json) and [continuation report](continuation-evidence.md). No case, rubric or candidate policy was retuned during this audit.

## Diff against 0.9.1, without misattribution

[Machine-readable audit and runtime evidence](technical-closeout-runtime.json) records commits, complete candidate patch, status, source/evidence hashes, discovery checks and new real execution.

| Boundary | Verified result |
|---|---|
| Published 0.9.1 reference | `v0.9.1` = `ac903e1ad8bba21a6f905fc842fb4696db8834d2`. |
| Initial candidate checkout/current HEAD | `5350c7b3af0acc86d462b1b073b7f7008bb384d8`, existing `main`. |
| Already committed after the release tag | `project/context.md` and `project/plans/aiws-091-safe-worker-upgrade.md`: 0.9.1 workstation closeout. These are not new routing implementation. |
| Uncommitted product changes | Only canonical Worker routing and the Orca deployment README. |
| Untracked additions | `evals/archive/intelligent-routing/` experiments/evidence, including this closeout. They are not included by plain `git diff`; status and hashes explicitly inventory them. |
| Unchanged product boundaries | Worker Core, principal Orchestrator Skill, version manifest, executable product tooling, CI and provider security/default configuration. Package manifest still says 0.9.1; 0.9.2 is a candidate label, not an installed or released version. |

Existing dirty files belong to the preceding authorized mission and were preserved. All previously present evaluation files retained their captured SHA-256 hashes. No branch/worktree was created; the Human's explicit workflow exception remains the reason this candidate is on the existing checkout. No commit, push, publication or global modification occurred.

## Git 0.8.3 rules: retained and discoverable

At `v0.8.3` (`52d62e334e0b15782674911291ee78a0bb64af73`) the owner was `skills/ai-work-system-orchestrator/references/development-and-model-work.md`; it is now [skills/aiws-orchestration/references/development-and-model-work.md](https://github.com/icaceresc/aiws/blob/786bcdb/skills/aiws-orchestration/references/development-and-model-work.md). A same-path-only comparison would falsely present it as a new file and miss the migration.

The complete **Repository governance and integration** section is byte-identical after LF normalization, including all seven rules: isolated change, reviewable integration, required checks/no self-waiver, independent review, explicit integration authorization, procedural treatment of unverified branch protection, and repository-owned configuration. The Worker sections **8.2–8.4** (baseline/dirty-tree discipline, external effects and incremental gates) also match exactly across the old `worker/worker_core.md` and current [Worker Core](https://github.com/icaceresc/aiws/blob/786bcdb/worker/aiws-worker.md). No missing Git rule was found.

Discovery verified in source: [Orchestrator Skill](https://github.com/icaceresc/aiws/blob/786bcdb/skills/aiws-orchestration/SKILL.md) → **development work** reference → Git baseline and governance sections. The same entry link and byte-identical reference exist in all four locally built archives: OpenAI, Claude, OpenCode and Antigravity. Archive member paths and hashes are in the audit JSON. These checks establish local/package discoverability, not live loading of an installed 0.9.2 or technical branch protection. Those runtime/enforcement claims remain unverified; neither is inferred from preserved prose.

## Actual economy-model closed loop

Using existing R01/R02/R03/R11 decisions and the existing synthetic order fixture, the current Orchestrator recorded its selection **before launch**, without asking the Human for a model or making another classification call. It selected **Codex `gpt-6-luna / low`**: a previously launchable economy-tier candidate with enough expected capability for deterministic computation. Actual relative tokens, subscription quota and monetary price remain **UNKNOWN**; “economic candidate” is a role/expectation, not a measured cheapest-model claim.

Delegation here is justified by the requested real model-use audit. Ordinary R01 arithmetic and R02 line counting remained direct; their simple direct checks used no Worker. This is not evidence that a Worker beats direct execution on trivial work.

| Stage | Result and consequence |
|---|---|
| First fresh launch | Requested/effective `gpt-6-luna / low`, actual tool execution, artifact with 0 units/0 value; Worker reported `outcome=failed`. Independent input recomputation rejected it. Native task status remains failed. |
| Diagnosis | The program invented an array-of-orders/items schema instead of using the real object/records schema. Read-back of its own output was not an independent correctness check. The trace also includes an unnecessary nonexistent-path read and ACL enumeration; strict packet adherence is therefore not demonstrated for that attempt. No useful data came from the nonexistent path, and ACL identities are omitted from the durable extract. |
| Correction decision | Fix schema interpretation first; no evidence yet requires a stronger model or higher reasoning effort. One linked correction, same `gpt-6-luna / low`, with explicit real field names and original retry budget. Fresh session chosen to obtain an exact effective-configuration receipt, rather than treating inherited null settings as known. |
| Corrected fresh launch | Actual fixture read, programmatic calculation and check; output **6 units, value 50, A=4/B=2**. Coordinator independently recomputed from input and accepted it. Requested/effective model and effort match. Native task completed. |
| Stop | Two owned resources are released/exited with captured transcripts. No higher-model call, effort increase, permission change or further correction was needed after the passing check. |

Both raw result files are preserved: [failed attempt](closeout-economy-result.json) and [corrected result](closeout-economy-corrected-result.json). Receipts/packets/tool excerpts/independent expected values and release states are in the audit JSON. Oversized commands/text are clipped by Orca; complete action-by-action scope certification is not claimed. Native permission enforcement stays UNKNOWN and no proven isolation was needed for this synthetic fixture.

Captured first-to-last transcript intervals were **18.796 s** and **23.741 s**. They exclude coordinator preparation, independent checking and release; they do not demonstrate cheap total execution or efficiency. The correction is real coordination overhead. Previous Claude and Codex execution remains separately valid; the new failed attempt does not erase it or prove universal model inadequacy.

**Escalation conclusion:** a real failure was detected and repaired conditionally, while unnecessary capability escalation was avoided. Selection of a stronger model for genuinely insufficient capability is specified and covered by R04/R11 decisions, but **live higher-model/effort escalation remains untested**. This audit does not force a stronger launch just to manufacture escalation evidence.

## Rechecks and adoption boundary

The following returned success during closeout; outputs are preserved in the audit JSON:

- `python -B evals/archive/intelligent-routing/verify.py`: prior frozen policies/cases, 24 decision shapes, launch/result/correction/release evidence.
- `python -B evals/aiws-orchestration/validate.py`: existing portable structural requirements.
- `python -B tools/verify_plugin_packages.py`: source bytes and archive membership.
- `python -B tools/test_plugin_skill_parity.py`: six parity tests, including expected rejected-input cases (printed negative-fixture FAIL messages are not suite failure).
- `git diff --check`: whitespace.

The previous 21 successful command exits and the explicitly skipped Windows symlink test (`1314`) remain as recorded; platform-specific checks were not silently promoted to PASS or rerun unnecessarily. No new independent product review was needed because the reviewed product source is unchanged; this additional audit evidence is authored by the current Orchestrator and is not presented as independent acceptance.

**What still justifies caution before adoption:** correct the R05 verification path and clarify R12 behavior; demonstrate live capacity/effort escalation if that property is required for adoption; measure comparable total resources before claiming economic benefit; perform the remaining platform checks or have the Human explicitly accept their known limits. The candidate can be considered as a bounded methodology improvement with practical execution evidence. General autonomous optimal routing, full packet compliance and resource savings remain unproved. Human adoption/rejection is separate from this completed technical closeout.

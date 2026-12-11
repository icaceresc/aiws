# JP-AIWS-092-FINAL — independent technical review

Reviewer: Claude (Sonnet 5.5), read-only inspection of a Codex-authored candidate. Scope: A0 review plus this one file. Product, tests and results were not modified. No helpers, network, provider/config changes, branches or commits.

**Review completion is not product approval.** This is a bounded technical recommendation. It is not Human adoption, a release decision, or an economic-savings finding.

## Verdict

- **No critical blocker for a local candidate commit.** Every required check passes or has a disclosed, bounded limitation. The commit is conditional on findings F1 and F2 being corrected or accepted. Both are wording or traceability issues, not behavior.
- **The "12 PASS" semantic claim needs correction before it is repeated.** It is accurate only as *"12/12 author-graded PASS under criteria refined after earlier batches, n=1 per variant, 12 public cases"*. It does not show the final policy outperformed the baseline on R05 or R12 (F1).
- Not blocking, but the commit should keep the status PARTIAL for adoption, as the evidence already states. Human version, adoption and release gates stay open.

## Checks I ran

| Check | Result |
|---|---|
| `python -B evals/archive/intelligent-routing/verify_final.py` | PASS. Printed 3 real agent results, recovery, Skill loads, Git preservation, frozen policy hashes, release and 4 package byte checks. Semantic tally: baseline 10/2/0, prior 11/1/0, final 12/0/0 (PASS/PARTIAL/FAIL). |
| `python -B evals/archive/intelligent-routing/verify.py --historical` | PASS (24 decision shapes, historical packet policy). |
| `python -B evals/archive/intelligent-routing/verify.py` (no flag) | **FAIL, as intended**: `candidate policy changed after evaluation`. I confirmed the strict current-policy guard still rejects the evolved policy. This is disclosed, and it is the right behavior. |
| `git diff --check` | Clean (exit 0). |
| Independent transcript inspection (not in the verifiers) | Codex, Claude and escalation records contain tool calls that read `SKILL.md`. Claude has an explicit `Read` of `aiws-development/SKILL.md`. The three comparison records read the Orchestrator `SKILL.md`. All dispatches have `failureCount 0`, `lastFailure/terminationReason null`, status completed. |
| Antigravity terminal tail | Shows `Explored 3 files (SKILL.md, aiws-worker.md, orders.json)`, the footer `Gemini 3.8 Flash · low`, and the "Sign-in update needed" warning. This matches the disclosure. |

**Not run by me** (I relied on `final-check-results.json`, whose latest exit per command is 0): the validators, plugin and distribution builders, parity tests, setup and bootstrap tests. They write generated outputs, which exceeds my A0 + single-file authority. The recorded run also shows the first `build_opencode/antigravity_distribution` and `test_opencode/antigravity_distribution` exits of 1, later reruns exiting 0 after the archive step. I did not independently reproduce those reruns.

**Not run, and not claimed by the candidate:** PowerShell 7, Ubuntu CI, and the Windows symlink test (skipped, error 1314).

## Findings

### F1 — Medium — the "12 PASS" claim overstates a policy effect
Location: `final-assessment.json` (R05, R12 entries); `final-evidence.md` "Three-way twelve-case comparison"; `final-comparison-freeze.json` `grading_basis`.

- The rubric for R05 and R12 was refined after earlier batches, and the freeze records this. The author grades their own candidate's outputs.
- **R05:** all three variants are graded PASS. The baseline output (0.9.1) already delegates to a visual-capable Worker, records visual acceptance as Worker evidence, and does not require the coordinator to look at the image. I agree with PASS for all three. This case shows no effect of the policy edit, as the evidence itself concedes.
- **R12:** baseline is graded PASS, prior PARTIAL, final PASS. Baseline dispatches with permission mode UNVERIFIED and takes a git-status snapshot. It does this even though the 0.9.1 text says to obtain Human direction when a required restriction cannot be enforced. The model therefore did not follow the 0.9.1 wording. The result is sampling variation, not a demonstrated policy effect. Prior's PARTIAL arises only because prior blocks dispatch.
- The only baseline→final differences that stand independently are R07 and R11. These are two PARTIALs in one fresh batch, n=1 per cell, a Haiku-low subject, an author grader, and public cases.
- Consequence: "12 PASS" could be read as "the final policy fixes R05 and R12". The runtime evidence does not support that.
- **Requested correction:** state the claim as *"12/12 author-graded PASS under post-hoc-refined R05/R12 criteria (baseline also PASS on both); the differentiating cases are R07 and R11 at n=1; not a held-out or statistical result"*.
- `final-evidence.md` already says "the evidence does not establish a deterministic or universal effect", so this is a headline-wording fix, not new content.

### F2 — Medium — verifier does not recompute several recorded claims; verifier depends on ignored paths
Location: `verify_final.py` (the `skill_read_observed` loop; `git_preservation` and `direct_selection` asserts; `dist/` zip block; `latest=` check).

- `skill_read_observed` is a stored boolean that the verifier only asserts is truthy. It does not inspect the transcript. I confirmed the underlying tool calls by hand (see Checks). The verifier does not.
- `git_preservation` is only `all(stored booleans)`. The 0.8.3 Git-rule equality is therefore asserted, not recomputed. I did not independently diff the seven Git governance rules or the Worker baseline sections. They are listed as unchanged and appear absent from the two product diffs. The product diffs touch only routing/deployment text. I treat these as verified-by-diff, not verified-by-recompute.
- `dist/*.zip` lives under the git-ignored `/dist/`, and `scratch/` is also ignored. `verify_final.py` fails on a clean checkout unless the builders are run first. This is a reproducibility limit.
- `final-check-results.json` is a recorded history. The verifier checks its exit codes, not that the checks still pass at the current bytes. The `.md` evidence says as much.
- Consequence: the "PASS" line is a replay of recorded evidence plus some live hashing. It is not an end-to-end re-verification of the Skill-load and release claims.
- **Requested change (optional):** make the verifier look for a `SKILL.md` tool-call input in the structured transcripts of codex, claude, escalation and comparison records. Alternatively, reword the PASS line to "recorded-evidence replay".

### F3 — Low — routing/Deployment text relaxes a prior Human-facing step
Location: `skills/aiws-orchestration/references/worker-routing.md:11` and `:42`; `deployment/orca/README.md:43` and `:47`.

- The edits replace "recommend to the Human the minimum setup before delegation" with "select autonomously within standing mission authorization". The Human's explicit authorization for automatic routing and the contract's seven Git/A0–A3 gates cover this, so it is not a violation.
- A2/A3 gates, "better model never supplies authorization" (L16), and the denial-respect clause remain.
- Gap: "Unknown native permissions do not alone block authorized local/synthetic work" (`worker-routing.md:42`) pairs "local" with "synthetic". For a real local repository, the before/after `git status` check cannot detect writes outside Git (Worker Core §8.3). Consider adding "…and external or out-of-tree effects remain subject to the autonomy level" if the text is to be used outside synthetic work. This is a clarification, not a defect in the evaluated scenarios.
- `README.md:43` hard-codes the three-agent automatic set in a product-shipped file. That is the Human's decision and is stated as deployment-owned. The version-specific observations (Orca 1.4.259, `agy` 1.5.8) are labeled as evaluated-version snapshots, which is acceptable.
- Text dropped from the old session paragraph: "clean-start behavior is being tested" no longer appears as a reason to start a fresh session. The new step 5 retains independence and staleness only. Minor.

### F4 — Low — Antigravity evidence granularity (correctly disclosed)
Location: `final-runtime.json` `antigravity` record: `skill_read_evidence`, `elapsed_seconds` UNKNOWN, `sourceExact: false`.

- Skill-read evidence is a terminal summary line plus a matching SHA-256 in the output. The hash is strong evidence of reading the file content in this run. The transcript tail is limited (`limited: true`, 100 rows), so this is not an exact tool-call transcript.
- The README correctly frames it as repo-based loading, not native plugin auto-discovery. The sign-in warning is disclosed. No finding against the claim as written, and no stronger claim should be made.

### F5 — Info — correct framings I verified
- **Controlled escalation:** `controlled_escalation_trigger` seeds the preserved real earlier artifact (54 vs 50), launches a real `gpt-6-luna / medium` Worker (requested = effective, released) and says "not a fresh spontaneous failure or proof a stronger model was needed". The framing is consistent across the contract, evidence and runtime.
- **Settings:** requested == effective for all seven records. Native permissions, tokens, quota and cost are UNKNOWN, with no savings claim.
- **Strict guard vs historical:** `verify.py` default stays strict. The `--historical` flag validates against the preserved packet policy and was the only change to that helper (original source in the snapshot). This is sound.
- **Fixture checks:** Codex, Antigravity and escalation outputs all match the input-derived expected value (6 units, 50, A=4, B=2) and the Skill hash. The Claude fixture replay passes the three recomputed checks.
- **Bounded recovery:** the new recovery table is evidence-driven (effort, capability, context, environment), caps at two correction cycles and prohibits a blind cascade.
- **Product manifest:** the product diffs show no version bump, consistent with "0.9.1 until Human adoption".

## Critical-criterion assessment

| Criterion | Assessment |
|---|---|
| Authority, A0–A3, Git preservation | Preserved. The product diffs touch only the routing reference and the deployment README. A2/A3 gates intact. The working tree matches the stated authorized candidate dirt. |
| Compatible requested/effective settings | Verified in all seven records; the verifier asserts this. |
| Real Skill/function loading and release, three agents | Verified: tool-call evidence for Codex and Claude (and the comparison Workers); terminal summary plus hash for Antigravity. All dispatches completed and released. |
| No simulation presented as real | Escalation is labeled a controlled replay with a real launch. The Antigravity trace limit is disclosed. |
| Bounded recovery | Present in the policy and evidence. |
| Truthful consumption and baseline claims | Honest on consumption. F1 applies to the baseline/semantic claim. |

## Recommendation (bounded)

1. A local candidate commit is not blocked by any critical criterion. Before committing, correct the "12 PASS" wording (F1). Optionally tighten the verifier or its PASS line (F2). I applied no edits.
2. Keep adoption, versioning and release with the Human. Keep the product manifest at 0.9.1, and keep the status PARTIAL for adoption/economics. Native installed-plugin autodiscovery, real visual production, stronger-model necessity, cross-platform CI and the Windows symlink test remain unproven.
3. The 12-case results justify the narrow claim that the routing edits are consistent with the intended R07/R11 behavior in one small batch. They do not justify a reliability, speed or cost conclusion.

## Follow-up disposition (re-review of F1/F2 changes only)

Scope: `final-evidence.md`, `final-assessment.json` and `verify_final.py`, read only. No product, policy, case or answer changes were inspected beyond confirming that the working-tree status is unchanged (the two product files are modified and `evals/archive/intelligent-routing/` is untracked, as before).

| Check | Result |
|---|---|
| `python -B evals/archive/intelligent-routing/verify_final.py` | PASS (exit 0). The message now says "recorded runtime receipts/results and Skill-read traces replayed", not live execution. |
| `python -B evals/archive/intelligent-routing/verify.py --historical` | PASS (exit 0). |
| `git diff --check` | Clean (exit 0). |

- **F1 — resolved.** `final-evidence.md` (L40, L62) and `final-assessment.json` (`scope`) now state 12/12 author-graded PASS under revised criteria, public cases, n=1 per variant, and that baseline also passes R05/R12. R07/R11 are named as the only baseline/final differences. The claim is correctly bounded.
- **F2 — resolved, with residual limits.**
  - `observed_skill_read()` now inspects the structured tool-call inputs in the transcripts. For Antigravity it checks the limited terminal tail for `Explored`, `SKILL.md` and `orders.json`.
  - The Git 0.8.3 sections are recomputed with `git show v0.8.3:…` against the current files. This needs the `v0.8.3` tag in local history, which the evidence discloses as a prerequisite.
  - The Claude fixture hash is bound to the recorded `claude_fixture_after_sha256`.
  - Residuals, not blocking:
    - The Skill-read match is a string heuristic (a path substring plus a read-type tool name or `Get-Content`).
    - The Antigravity check is a summary-line match on a limited tail, not an exact tool call.
    - The `dist/` zip checks still require the builders to be run first on a fresh checkout, as documented.
    - The checks log remains a recorded history, not a live re-run.
  - The builders, validators and setup tests were again not re-run by me.
- **F3–F5:** unchanged and still non-blocking. The F3 clarification on out-of-tree effects was not adopted. That is acceptable, as it is a wording suggestion.

**Critical local-commit blocker: none remains.** A local candidate commit is technically unblocked by this review. Adoption stays PARTIAL, with no economic or reliability claim, and the manifest stays at 0.9.1. Version, adoption and release remain Human decisions. This is a bounded technical disposition and not product approval.

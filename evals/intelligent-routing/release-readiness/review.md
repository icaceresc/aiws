# JP-AIWS-092-RELEASE-READINESS: independent technical review

Reviewer: Claude Sonnet 5.5, A0, read-only except this file. No Orca helpers, no network, no installation.
Disposition: **CONDITIONAL**. The stated recommendation is supported. No critical or material blockers found. This review has no authority to adopt or publish.

## Checks performed (all local, read-only)

| Check | Result |
|---|---|
| `git status` | Only `distribution/plugin.json` (modified) and `release-readiness/` (untracked) differ from HEAD `2eb8f4f`. |
| `git diff 2eb8f4f` | One line: `version` 0.9.1 → 0.9.2. |
| `git diff --check` | exit 0. |
| `verify_readiness.py` | PASS for base integrity, four canonical packages, native trace bindings and two-attempt recovery. It ends with CONDITIONAL. |
| `verify_final.py` | PASS: 36 decision shapes replayed, live policy/Git/package bytes checked. |
| `verify.py --historical` | PASS: 24 decision shapes. |
| Package bytes | The four `dist/0.9.2/*.zip` SHA-256 values equal `artifacts.json`. |
| ZIP structure | No duplicate members, `testzip` clean. Member counts are 33 (OpenAI), 34 (Claude), 31 (Antigravity) and 31 (OpenCode). |
| Package versions | OpenAI and Claude embedded manifests read 0.9.2. Antigravity and OpenCode have no manifest. |
| Routing file | `worker-routing.md` hashes to `514f6d8f…` in all four ZIPs and in the source tree. |
| `check-results.json` | 21 commands, all exit 0. |
| Escalation evidence | Read `escalation-evidence.json` and the attempt1/attempt2 check files. |
| Rollback and stable inventories | Read `rollback-result.json` and `stable-inventories.json`. |
| `environment-limits.json` | Read. |

## Assessment against the review priorities

- **False claims.** None found. Every claim I checked against the artifacts holds. The README states its caveats plainly: n=1, post-hoc rubric, coordinator-assessed decisions, and "no savings claim".
- **Authorization and security regression.** None. The only product delta is a version string. No Worker, A0–A3, Git, adapter or provider security files changed. The tests inherited the Human's configuration, and no flags were altered.
- **Canonical method and Git contracts.** Unchanged. The diff is one line, and `verify_readiness.py` checks the packaged files against the base source bytes.
- **Requested vs actual models.**
  - Recovery: the Orca receipts show requested and effective agent, model and effort as identical for both attempts. Attempt 1 was `gpt-6-luna/low`. Attempt 2 was `gpt-6.1-sol/medium`.
  - Native runs: the README correctly treats these as requests only. Codex effective model and all native-run effort values stay UNKNOWN. Claude and Antigravity models are confirmed by initialization.
- **Native discovery, load and application.**
  - Codex uses project Skills via `.agents/skills`, not a full plugin install. The README says so and leaves the OpenAI plugin clean-profile install UNKNOWN.
  - Claude loads the inline plugin 0.9.2 natively.
  - Antigravity uses workspace Skills, and the stable plugin coexists.
  - These are workspace-isolated tests, not clean profiles. The README is honest about that.
  - I did not re-run the provider CLIs. I reviewed the preserved traces and the verifier's binding of them, which is evidence binding, not proof of every model decision.
- **Package bytes, version and uniqueness.** Verified independently, as in the table above. Each package holds 10 unique Skill IDs.
- **Two-attempt recovery.**
  - Attempt 1 passed 114 small cases and failed both depth cases (2000 and 2001) with `RecursionError`.
  - Attempt 2 passes all 116 checks.
  - The post-inspection qualification is explicit in the README and in both check files. It is not presented as a benchmark. Classification as implementation insufficiency on valid input is reasonable.
  - Both Workers are recorded as released and exited. There was no third attempt.
- **Rollback scope and reproducibility.**
  - Rollback was exercised with the real `Backup` engine and restored four isolated package files from true tag `v0.9.1`.
  - Native registration was not exercised (`agents={}`), and the README says so.
  - Reproduction needs `dist/` outputs rebuilt from the builders. Those are ignored files, so the ZIPs are not in Git. Reproducibility is by hash, with the digests recorded.

## UNKNOWN items (must remain UNKNOWN)

- Linux Python suite. WSL Debian has no `python3`.
- Windows actual symlink behavior. Creation was denied with winerror 1314, and the test was skipped rather than passed.
- PowerShell 7.
- Codex effective model and native-run efforts.
- Clean-profile OpenAI plugin install and Antigravity duplicate-free discovery.
- The Antigravity stable-plugin before-snapshot, so exact before/after equivalence is unproved.
- Quota, subscription spend, and Orca recovery telemetry.

## Minor observations (not blockers)

1. `verify_readiness.py` ends with "See README.md and review.md", and `review.md` did not exist until now. This is cosmetic.
2. The first Worker's transport state is `succeeded` while the functional check is `fail`. The README explains this, but a reader of the raw JSON could be misled. Consider referencing the check file next to that field.
3. The ZIPs are untracked, ignored artifacts. Anyone verifying later depends on the recorded SHA-256 values and a faithful rebuild.
4. The verifiers confirm consistency of the preserved evidence. They do not independently re-sample providers. This is stated in the README.

## Limits of this review

- I did not re-run provider CLIs, Linux tests or symlink tests. I did not independently grade the native decisions or run any install or rollback.
- The assessment rests on preserved evidence and local verifiers.

## Disposition

**CONDITIONAL**, agreeing with the README. Bounded local adoption is reasonable after the Human accepts the UNKNOWN items. General publication stays gated on clean-profile OpenAI and Antigravity loading, a Linux suite, and actual symlink behavior in a capable environment.

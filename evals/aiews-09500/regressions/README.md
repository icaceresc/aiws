# Regression set of AIEWS 0.9.500

The failures that motivated 0.9.500, kept as deterministic offline tests. Every case is a test of an existing owner
suite (`deployment/setup/test_aiews_setup.py`, `deployment/continuity/test_aiews_guard.py`,
`deployment/continuity/test_aiews_report.py`), which CI already runs in full on every push and PR
(`.github/workflows/aiews-checks.yml`); `run.py` adds no second copy of any check. It only names the cases and runs
them against a target, so the same tests can judge the published version.

```powershell
python -B evals/aiews-09500/regressions/run.py                    # the candidate (this checkout)
python -B evals/aiews-09500/regressions/run.py --target v0.9.400  # the published version, judged by these tests
```

For `--target`, the ref is extracted with `git archive` into a new `scratch/tmp-regress-*` folder (no worktree) and
the candidate's three test files and `report-check-fixtures/` are copied over it. Disposable repositories and isolated
homes only; no network (the report tests use a local bare remote).

## Baseline / candidate (2026-11-28 UTC, Windows 11, Python 3.13)

Candidate: `feat/09500-regressions` on top of `feat/09500-report-prose` (`f7c050d`), base `release/0.9.500`
(`9bcd99d`). Baseline: `v0.9.400` (`2a34a14`). Run time: 23 s candidate, 18 s baseline.

| # | Failure met (kind) | Test | v0.9.400 | candidate |
|---|---|---|---|---|
| 1 | Codex approval with stale plugin content reads as trusted (regression, C1) | `LegacyMigrationTest.test_codex_trust_checks_bundle_approval_and_legacy_baseline` | FAIL | PASS |
| 2 | Codex trust needs every recorded hash to match (control) | `LegacyMigrationTest.test_codex_trust_is_manual_until_the_recorded_hashes_match` | PASS | PASS |
| 3 | Branch only on the remote: report check exits 2 (regression, C2) | `Report.test_remote_only_branch_passes` | FAIL | PASS |
| 4 | Remote-only branch moved after the fetch: stale push (regression, C2) | `Report.test_remote_only_branch_moved_after_fetch_fails_pushed` | FAIL | PASS |
| 5 | Local branch behind its remote: stale push (control) | `Report.test_stale_push_fails` | PASS | PASS |
| 6 | Decoy remote ref passes `--pushed` (regression, C2 review) | `Report.test_pushed_compares_only_the_exact_remote_ref` | FAIL | PASS |
| 7 | Non-ASCII branch name (control on a local branch) | `Report.test_non_ascii_branch_names_are_pushed` | PASS | PASS |
| 8 | Canary answered in each runtime's deny shape and logged (regression, C3) | `CommandGuard.test_canary_has_the_runtime_deny_shape_and_its_own_log_kind` | FAIL | PASS |
| 9 | Canary in Codex shell argv (regression, C3) | `CommandGuard.test_canary_in_codex_shell_argv_with_and_without_trailing_arguments` | FAIL | PASS |
| 10 | The canary word as data runs (control) | `CommandGuard.test_canary_as_data_runs` | PASS | PASS |
| 11 | Free-text hex token gives a false FAIL (regression, D2) | `Report.test_unknown_hex_in_free_text_never_fails_by_itself` | FAIL | PASS |
| 12 | Unknown id called a commit: REVIEW with explanation (regression, D2) | `Report.test_unknown_id_called_a_commit_needs_review` | FAIL | PASS |
| 13 | Explicit false claims keep FAIL (control of D2; fails on 0.9.400 only because the prose hash adds a false FAIL) | `Report.test_explicit_false_claims_keep_fail_beside_clean_prose` | FAIL | PASS |
| 14 | Pilot reports: no false FAIL (regression, D2) | `Report.test_pilot_reports_give_no_false_fail` | FAIL | PASS |

Summary: candidate 14 of 14; v0.9.400 4 of 14 (the four controls). "Control" cases guard behavior that was already
right and must stay right; "regression" cases fail on the published version.

## What stays manual or live

- **Codex runs the guard in a real session** (the canary's event with `runtime=codex` after `/hooks` trust): needs a
  Codex session in an isolated, authenticated home; see `../codex-live/README.md`. The offline cases 8 and 9 prove
  the hook's answer to Codex's payload shape, not that Codex calls the hook.
- **Codex accepts the approval** recorded after `/hooks`: cases 1 and 2 compare the hashes with a reimplementation of
  Codex's fingerprint (known-answer tests in the setup suite); only a live session shows Codex agrees.
- The report check's `--pr` claim needs `gh` and the network; it is exercised on every real delivery, not offline.

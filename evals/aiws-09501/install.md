# AIWS 0.9.501 — install, upgrade and home coexistence evidence

Personal PC, Windows 11, Python 3.13.11, Claude Code 2.1.332, Codex CLI 0.172.0; 2026-11-30. Paths under the rehearsal
root are written `<root>`. No real home was used by the tests or the rehearsal.

## Which state is active (precedence)

The data home is `AIEWS_HOME`, else `~/.aiews`; a home with setup's `state.json` is accepted; one without it only when
every top-level entry is one setup or the hooks write (`backups`, `reports`, `releases`, `channels`, `memory`, `events`,
`guard`, `live-loop`…). Otherwise `install` and `apply` stop before writing settings, reports or provider state, and
`verify` prints its structural results but saves no report in that home. `~/.aiws` (`AIWS_HOME`) is the AIWS 0.9.2 home: read for the
one-time memory copy and the retirement of its plugins, never written, also through links. What runs is read from the
agents' own configuration (`legacy:*` and `split-brain` rows), and the memory store records whether and when it copied
the 0.9.2 store. Dates are never used to choose. A 0.9.2 memory changed after the copy is `MANUAL` and neither store is
written; a 0.9.2 memory created after the copy is `UPDATE` and `apply` adds it, by id, to the `~/.aiews` store only.
Rollback: `aiews_setup.py rollback --backup <id>` per apply, in reverse order.

## Tests (synthetic homes, `deployment/setup/test_aiews_setup.py`, commit `cdbe67f`)

| Scenario | Test |
|---|---|
| Clean machine, install, then install again: one registration per agent and per Codex home, one marketplace, no new backups on the second run | `test_install_applies_each_home_in_order_and_ends_with_what_is_left` (extended) |
| Only `~/.aiews` at 0.9.500 (real 0.9.500 tree over mocked CLIs): Core, both plugin families and the SOUL block updated in place; user settings, memory, events, evidence and the bytes around the block kept | `test_install_upgrades_0_9_500_in_place_and_preserves_data` |
| 0.9.500 Worker Core, with and without the approved adapter suffix, is `UPDATE` | `test_0_9_500_core_is_update_with_or_without_the_approved_adapter` |
| Only an AIWS 0.9.2 install in `~/.aiws`: memory copied once and verified, legacy retired after its replacement, idempotent second pass, full rollback, legacy tree unchanged | `test_retire_migrate_verify_idempotent_and_roll_back_everything`, `test_same_story_when_orca_shares_the_codex_plugin_cache` (existing) |
| `~/.aiws` only as a frozen or backup home beside an active `~/.aiews`: `legacy:*` PASS, legacy tree hash unchanged; the same memory id edited in 0.9.2 after the copy → `MANUAL`, both stores byte-identical through `install` and `verify` | `test_frozen_legacy_home_and_diverged_memory_are_read_only` |
| Unmanaged data home: stops before settings, reports or provider calls | `test_unmanaged_home_stops_before_writing_settings_or_reports` |
| Duplicated hook registration, second marketplace or duplicated Codex `config.toml` table → `verify` FAIL with evidence | `test_verify_fails_duplicate_enabled_hook_registrations_and_marketplaces` |
| Upgrade from 0.9.500 failing after plugins and SOUL were replaced → rollback restores Core, registrations, 0.9.500 bytes and the SOUL block with its `AIEWS` markers; a later rollback reads a 0.9.500 `after_segment` | `test_failed_upgrade_rolls_back_0_9_500_plugins_core_and_both_soul_generations` |
| SOUL: the recorded `AIEWS` pair upgraded in place (BOM, CRLF, no added final newline); mixed pairs, two generations and an edited old block are `CONFLICT` and untouched | `test_old_markers_with_recorded_block_upgrade_in_place_without_adding_an_end_newline`, `test_mixed_marker_pairs_both_generations_and_edited_old_block_are_conflicts` |

`deployment/setup/test_aiews_setup.py`: 128 tests pass, 1 skipped (symbolic links need a privilege this PC does not
grant). The other suites of the CI job pass as listed in the PR.

## Rehearsal with the real Claude Code and Codex CLIs in an isolated root

`--root <root> --agents claude,codex --orca-bot none` (Antigravity is left out: `--root` does not redirect its CLI
state). Steps 2 to 5 ran twice; before the second run, the legacy home under the root, `<root>/home/.aiws`, got a
synthetic protected backup file and a synthetic `state.json` (the first run had them one folder too high, outside the
legacy home, which proved nothing about it).

| Step | Command (from a checkout of) | Result |
|---|---|---|
| 1 | `install` (`v0.9.500`) | exit 0; every row PASS except `trust:codex` MANUAL (no `/hooks` in a rehearsal home) and `orca-companion` UNAVAILABLE (`none`) |
| 2 | `install` (candidate `cdbe67f`) | plan: Core, plugins and continuity `UPDATE` for both agents; exit 0; verify: `aiews@aiews-local 0.9.501 from the AIWS channel`, continuity 0.9.501 hooks equal the package, legacy and split-brain PASS |
| 3 | `install` again (candidate) | nothing to apply; same verify |
| — | `claude plugin list`, `codex plugin list`, `config.toml` (rehearsal homes) | one `aiews` and one `aiews-continuity` per agent, both 0.9.501; one `aiews-local` marketplace; one `aiews-continuity` table |
| 4 | `rollback --backup <step 2 apply>` (candidate) | exit 0 |
| 5 | `verify` (`v0.9.500`) | every row PASS as in step 1; `aiews@aiews-local 0.9.500 from the AIEWS channel`; `claude plugin list` shows 0.9.500 |
| — | SHA-256 of both files under `<root>/home/.aiws`, before the second step 2 and after the second step 5 | identical |

The same rehearsal ran again on the final candidate `d1fe053` with the same results.

## From the published release (2026-12-01)

| Check | Result |
|---|---|
| Required checks on the reviewed head `25d6ab8` (run 46448366832, attempt 2) | `aiews-checks`, `windows-bootstrap`, `evidence-loop-windows` PASS |
| Squash `822b40b` | same tree as `25d6ab8`; tag `v0.9.501` → `822b40b`; `main` = `822b40b`; CI on the push to `main` PASS |
| Release `v0.9.501` | Latest; seven assets; a fresh download matches `SHA256SUMS` and `SOURCE.json` (commit `822b40b`); the zips rebuilt from the tag in a clean clone are byte-identical to the ones reviewed on the branch |
| Install on the personal PC | from a clean clone of `main` (= `v0.9.501`, version `0.9.501`): `python -B tools/retain_previous_plugins.py -- python -B deployment/setup/aiews_setup.py install --orca-bot <bot>`: exit 0, one apply per Codex home with its backup, the open Codex sessions kept their hooks through the wrapper |
| Codex trust | `/hooks` in the system Codex home and in Orca's managed Codex home, through the Codex interface: the three `aiews-continuity@aiews-local` hooks (guard, session start, turn end) reviewed one by one and trusted; no other hook changed |
| `verify` with each home's `CODEX_HOME` | 17 of 17 PASS in both: `plugin:claude` 0.9.501 from the AIWS channel, `trust:codex` "the 3 aiews-continuity hooks are trusted (recorded hashes match their content)" in both homes, `orca-companion:<bot>` "marked block 0.9.501 equals the official block", legacy and split-brain PASS |
| One hook installation per agent | `claude plugin list`, `codex plugin list` in both Codex homes and `agy plugin list`: one `aiews` and one `aiews-continuity` 0.9.501 each; one `aiews-continuity` table per Codex `config.toml` |
| The bot's `SOUL.md` | only the managed block changed (0.9.500 `AIEWS` markers → 0.9.501 `AIWS` markers); the text outside it is byte-identical |

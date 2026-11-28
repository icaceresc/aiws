# Step 4 — closure and start checks (JP-AIEWS-09500)

Acceptance (proposal, step 4): the closure fixture (tag present, "candidate" release note) fails the check (was
PASS) and a repository without those files still passes; the measured size for the stated fixture is under the cap;
`plan` on a state file with OpenCode entries lists them and changes nothing. Stop condition: the check must stay local
(no network or `gh` at session time).

Machine: Windows 11, Python 3.13, Git for Windows; 2026-11-28. Base `release/0.9.500` `642d061`.

## 1. Release-closure check (S2)

`aiews_continuity.py check` gained `release_closure()` (`deployment/continuity/aiews-continuity/hooks/`): when
`distribution/plugin.json` names a version with `distribution/RELEASE-<version>.md` and a **local** tag
`v<version>` (`git rev-parse -q --verify refs/tags/v<version>`, no network), the note must have exactly one `Status:`
line at any indentation (bold label allowed) whose first word, followed by a space, punctuation or the end, is
`released` or `published` (`released-candidate`, `**released**-candidate` and `~~released~~ candidate` are not), and the first line of
`project/context.md` that starts with an `Adopted version:` label must give exactly that version (no prerelease
suffix, no longer number; an empty or non-version first value fails; "Previous adopted version: ..." does not count). Without those files, or before the tag
exists, it is skipped; an invalid `plugin.json` is a finding only beside a release-note file. Only `check` runs it;
the session-start and turn-end hooks do not (no added process at session time).

**Real case that passed and now fails: the tree tagged `v0.9.400`**, whose note said `Status: **candidate**` and whose
context still named 0.9.303 as adopted. Reproduce (in a scratch folder):

```text
git archive v0.9.400 | tar -x -C <dir>     # then in <dir>: git init, add, commit, git tag v0.9.400
python -B <base>/aiews_continuity.py check <dir>        # release/0.9.500 before this step
PASS: project control in <dir> is consistent.            exit 0
python -B <candidate>/aiews_continuity.py check <dir>   # this step
FAIL: distribution/RELEASE-0.9.400.md has `Status: **candidate** (JP-AIEWS-09400). Integrat`, but tag v0.9.400 exists; the status must start with released or published.
FAIL: project/context.md does not name 0.9.400 as the adopted version (an `Adopted version: AIEWS 0.9.400` line), but tag v0.9.400 exists.
exit 1
```

**Valid case:** this repository (version 0.9.400, tag `v0.9.400` present locally, note `Status: **released**`,
context `Adopted version: AIEWS 0.9.400`): `PASS ... exit 0`.

**Without the files:** `ReleaseClosure.test_a_repository_without_the_release_files_still_passes` (no
`distribution/`, with and without a tag) passes; so does every earlier `check` test.

Tests (`deployment/continuity/test_aiews_continuity.py`, class `ReleaseClosure`, 7 tests): no files → PASS; candidate
before its tag → PASS; tagged candidate → FAIL with both findings, then the released note alone still FAILs on the
context, then both fixed → PASS; exact version matching (`1.2.30` and `11.2.3` do not count for `1.2.3`) and a note
without a `Status:` line is reported; the false PASS cases of review round 1 (a negated candidate status, an empty
status, two contradictory status lines, `release candidate`; `Adopted version: AIEWS 1.2.2. Candidate: AIEWS 1.2.3.`,
`1.2.3-rc.1`) and of round 2 (`~~released~~ candidate`, `released-candidate`, an indented second `Status:` line;
`Previous adopted version: AIEWS 1.2.3.`, `Not the adopted version: ...`, another version adopted first) and of round 3 (an empty or `pending` first `Adopted version:` line) now FAIL while `Status: **released**!` and `**Status:** published.` and `Adopted version: v1.2.3.` pass; an invalid manifest fails
only beside release notes; the session hooks do not emit it. The offline test now allows exactly two
read-only Git calls (`status`, `rev-parse` of a tag).

## 2. Session-start size (S3)

`SessionStartSize.test_sixty_steps_of_300_characters_stay_under_the_cap`: an active plan of 60 steps, each step text
exactly 300 characters, measured as the `additionalContext` characters Claude Code receives, through the continuity
core alone and through the merged entry `aiews_hook.py` (continuity plus Agent Memory with an empty store):

| Entry | 0 steps done | 30 done | 59 done |
|---|---|---|---|
| `aiews_continuity.py session-start` | 2,456 | 2,457 | 8,489 |
| `aiews_hook.py session-start` | 3,494 | 3,495 | 9,527 |

The merged entry's figures depend on the machine (its memory block names the local CLI path and scope): the reviewer
measured 3,461 / 3,462 / 9,494 on another checkout, with the same core figures. All under 10,000 (`AIEWS_SIZE_REPORT=1` prints the figures). With many open steps the open-step list is capped at
1,500 units and the plan is given by reference; with one open step the plan is shortened (completed steps cut to 100
characters) and included whole, which is the largest case. Limit of the measurement: an empty memory store; with
memories, `aiews_hook.py` drops memory before exceeding its 9,800-unit cap (tested since 0.9.302).

## 3. OpenCode leftovers in `plan` (I3)

`aiews_setup.py plan` ends with `## Optional cleanup: removed channel OpenCode` when there are leftovers
(`--json`: `optional_cleanup`, always present, `[]` when none): `state-entry` rows for paths under
`~/.config/opencode` that `state.json` still records (with whether each exists), `channel-folder` rows for an
`opencode/` folder in the active channel (`channels/`, replaced by the next install) and `release-folder` rows for one
under `releases/` (install re-prepares only the current version's folder; an earlier release's stays). It never writes, moves or deletes them, and
the exit code is unchanged. No retired channel is restored: setup still neither reads nor writes `~/.config/opencode`
beyond these existence checks.

Test `test_plan_lists_opencode_leftovers_as_optional_cleanup_and_changes_nothing`
(`deployment/setup/test_aiews_setup.py`): after an install in an isolated root, `plan` lists nothing; with two stale
`state.json` entries (one file still on disk), one channel and one earlier-release `opencode/` folder, `plan --json`
lists exactly those four, the Markdown shows the section, and a snapshot of the whole root (paths, mtimes, SHA-256) is identical before
and after, with no agent-CLI add or remove call.

## Checks

| Command | Result |
|---|---|
| `python -B deployment/continuity/test_aiews_continuity.py` | 60 OK (4 skipped: link cases needing privilege) |
| `python -B deployment/setup/test_aiews_setup.py` | 120 OK (1 skipped), 212 s |
| `python -B deployment/continuity/aiews-continuity/hooks/aiews_continuity.py check .` | PASS |

Not run here: a `plan` on the real homes of this PC (installing or touching the usual profiles is a Human gate; `plan`
is read-only, but the fixture is the acceptance).

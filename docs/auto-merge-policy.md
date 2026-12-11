# Auto-merge policy for low-risk changes

Decided by the Human on 2026-12-11 (strict version); step 5(2) of [jp-aiws-half.md](../project/plans/jp-aiws-half.md).
Applies to `icaceresc/aiws`. `icaceresc/aiws-skills` takes the same repository settings; its own gate and path table are
a follow-up (see section 5). **The gate and its workflow are in the tree; no repository setting or ruleset is changed
until the Human has seen the exact before/after (section 4) and said yes.**

## 1. The rule

A pull request may merge by itself only when all of this holds on its head SHA:

1. `aiws-checks` and `merge-class` are green (required checks, branch up to date).
2. Every changed path is **safe** (section 2) and none is Human-only.
3. An agent of **another family** than the author approved that exact SHA (section 3).
4. No agent merges a change to its own CI: `.github/**` is Human-only.

Everything else the Human merges (admin bypass of the ruleset stays). A path no rule lists is Human-only.

## 2. Which paths are safe

Only documentation and material no check reads, and only of an allowed file type (`.md`, `.txt`, `.json`, `.jsonl`,
`.svg`, `.png`). Code, configuration, tests, Skills and what a CI validator reads are Human-only wherever they are
(`**/*.py`, `**/*.ps1`, `**/*.sh`, `**/*.yml`, `**/*.yaml`, `**/*.toml`). Human-only rules match case-insensitively; a
symlink, a submodule or an executable file is Human-only even under a safe folder; a path a file system could read as
another file (backslash, control character, a space or a dot at the end of a name) is Human-only.

| Safe | Human-only |
|---|---|
| `README.md`, `README.*.md`, `CHANGELOG.md` | `.github/**`, this file, `AGENTS.md`, `CLAUDE.md`, `INSTALL.md`, `LICENSE`, `.gitignore`, `.gitattributes`, `local.example/**` |
| `docs/**` (except this file), `assets/**` | `deployment/**` (installer, bootstrap, guard, hooks, verifier), `tools/**` (builders, checks, their tests) |
| `evals/**` except the three folders at right | `worker/**`, `skills/**`, `distribution/**` |
| `integrations/**/*.md` (not `integrations/orca/companion/**`, which the installer writes into a bot's instructions) | `evals/aiws-orchestration/**`, `evals/aiws-09501/**`, `evals/four-pillars/**` (inputs of validators CI runs), `integrations/**/*.json` |
| `project/**` | any file of any other path |

`tools/check_merge_class.py --audit` (and a test) fail when a tracked file matches no rule; a test also fails if a script
that `tools/check_all.py` runs is ever classified safe.

## 3. How the gate knows

`tools/check_merge_class.py` reads text and git only and never runs code of the PR.

- The PR body carries one line `AIWS-AUTHOR family=<claude|codex|gemini>`.
- The reviewing agent comments on the PR `AIWS-APPROVE family=<family> sha=<the 40-hex head SHA>` on a line of its own
  (not in a code block, an HTML comment or a quote); the family must differ from the author's, and a new push changes the
  SHA, so an old approval stops counting. Only comments by the owner, a member or a collaborator count.
- `.github/workflows/merge-class.yml` runs on `pull_request_target`: the workflow and the script come from the base
  branch, so a PR cannot weaken its own gate; the PR head is fetched as data for `git diff` only. It runs the newest gate
  of `main`, reads the live PR (body, comments) when it runs, fails when the PR no longer targets `main` or its head moved
  since the run started, diffs against the tip of `main`, and does not trust the event payload; after the approval comment re-run the job (`gh run rerun <id>`); then auto-merge proceeds. Permissions:
  `contents: read`, `pull-requests: read`; no secret except the automatic read-only token.

**Accepted limit.** Author and reviewer agents share one GitHub account (no accounts per agent), so a marker proves
what an agent claimed, not who it is. The control is procedural plus the path table, not identity.
**Not tested before the first PR:** how `pull_request_target` re-runs and the `merge-class` check name behave on a real
PR; the first PR after this one is the test, and a mistake there blocks (fails closed), it does not merge.

## 4. Repository settings: exact change, not applied

Read on 2026-12-11 (`gh api`): both repositories have `allow_auto_merge: false`, `delete_branch_on_merge: false`, all three
merge methods on, `allow_update_branch: false`; ruleset `Protect main` (`aiws`: 29278581, `aiws-skills`: 29293135) has
`deletion`, `non_fast_forward`, `pull_request` with 0 required approvals and merge methods `merge, squash, rebase`, no
required status checks, admin bypass (`RepositoryRole` 5, mode `pull_request`).

| Setting | Before | After |
|---|---|---|
| Repo `allow_auto_merge` | false | true |
| Repo `delete_branch_on_merge` | false | true |
| Repo `allow_merge_commit`, `allow_rebase_merge` | true | false (squash only) |
| Ruleset `pull_request.allowed_merge_methods` | merge, squash, rebase | squash |
| Ruleset `required_status_checks` | none | `aiws-checks`, `merge-class`; `strict_required_status_checks_policy: true` |
| Ruleset bypass (admin, `pull_request`) | kept | kept |
| Required approvals, CODEOWNERS | 0, none | unchanged (the approval is the marker of section 3) |

`aiws-skills`: the same settings; its only CI check is `validators`, so it requires that one until its own `merge-class` exists.
Commands (not run): `gh api -X PATCH repos/<repo> -F allow_auto_merge=true -F delete_branch_on_merge=true -F allow_merge_commit=false -F allow_rebase_merge=false`, then `gh api -X PUT repos/<repo>/rulesets/<id> --input ruleset.json` with the ruleset above plus the two changes in the table.

## 5. Left open

- `aiws-skills` needs its own copy of the gate and a path table (its content is Skills, all Human-only under this rule).
- Order of rollout: merge the workflow first, confirm `merge-class` appears on a PR, only then make it required (a required
  check that never reports blocks every merge).

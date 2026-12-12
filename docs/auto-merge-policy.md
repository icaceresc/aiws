# Auto-merge policy for low-risk changes

Decided by the Human on 2026-12-11 (strict version); step 5(2) of [jp-aiws-half.md](../project/plans/jp-aiws-half.md).
Applies to `icaceresc/aiws`. `icaceresc/aiws-skills` takes the same repository settings; its own gate and path table are
a follow-up (section 5). The gate, its workflow and the settings of section 4 are in force.

## 1. The rule

A pull request may merge by itself only when all of this holds on its head SHA:

1. `aiws-checks` passes and `merge-class` is `success` (required checks, branch up to date).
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
  branch, so a PR cannot weaken its own gate; the PR head is fetched as data for `git diff` only. It reads the live PR,
  diffs against the tip of `main` and publishes the commit status `merge-class` on the head; its job is
  `merge-class-gate`. Permissions: `contents: read`, `pull-requests: read`, `statuses: write`; only the automatic token.
  After the approval comment re-run the job (`gh run rerun <id>`).

| Status | When | Merge |
|---|---|---|
| `success` | every path safe and approved | may merge |
| `pending` | a Human-only path, or the approval is missing | blocked: waiting |
| `failure` | bad or missing author line, no changed files, PR not open, stale head, wrong base, git or script error | blocked: error |

No status (the job never ran) blocks too. A head's earlier `success` stands until a new run marks it `pending`.

**Accepted limit.** Author and reviewer agents share one GitHub account, so a marker proves what an agent claimed, not
who it is. The control is procedural plus the path table, not identity.
**Limit of the status.** A workflow on any branch of this repository can still publish `merge-class` on any head, even
with the source bound (section 4), and the last one wins. The job's own check run could not be rewritten that way.
`pull_request_target` runs the workflow of `main`, so a change to it is first tested by the next PR.

## 4. Repository settings

On 2026-12-12 (`gh api`) both repositories had auto-merge and branch deletion on merge, squash only, and a ruleset
`Protect main` requiring a PR, an up-to-date branch and `aiws-checks` and `merge-class` (`aiws-skills`: `validators`)
from any source; no required approvals or CODEOWNERS; admin bypass in `pull_request` mode.

**Precondition of merging the status gate** (the Human's change; not applied when written): in `aiws` ruleset 29278581
the required check `{"context": "merge-class"}` becomes `{"context": "merge-class", "integration_id": 15368}` (GitHub
Actions), so a status set with a user token cannot pass it. Undo: set that check's source back to any source.

## 5. Left open

- `aiws-skills` needs its own copy of the gate and a path table (its content is Skills, all Human-only under this rule).
  Publish its `merge-class` status on a PR before requiring it: a required check that never reports blocks every merge.

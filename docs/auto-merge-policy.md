# Auto-merge policy for low-risk changes

Applies to `icaceresc/aiws`. The Human decided the strict version on 2026-12-11 (step 5(2) of
[jp-aiws-half.md](../project/plans/jp-aiws-half.md)) and on 2026-12-16 approved merging by stages, with the approval
given by a separate identity (a GitHub App). AIWS is public and installs from the tip of `main`: what merges reaches
whoever installs next.

## 1. Stages

| Stage | What may merge by itself | State |
|---|---|---|
| 1 | Documentation, plans and history | **On** |
| 2 | Also code fixes that bring their test | **Off** (section 7) |

## 2. The rule

A pull request may merge by itself only when all of this holds:

1. Every required check passes on its head SHA and the branch is up to date with `main`.
2. **`main` is green:** every push run of the tip of `main` passed, `aiws-checks` among them.
3. Every changed path is **safe** (section 3) and the branch is in this repository, not a fork.
4. It deletes little: the whole pull request removes at most 200 lines and deletes at most 3 files. Changing or removing an existing binary
   file is never little, because what it removes cannot be measured.
5. The approver App approved **that exact SHA** for a model family **other than the author's**.

Everything else the Human merges (the ruleset's admin bypass stays). Any error blocks. A path no rule lists is
Human-only. No approval is required by the ruleset, so a pull request the Human merges by hand needs none.

## 3. Which paths are safe

Only documentation, plans and history, and only of an allowed file type (`.md`, `.txt`, `.json`, `.jsonl`, `.svg`,
`.png`). Human-only rules win and match case-insensitively; a symlink, a submodule or an executable file is Human-only
even under a safe folder; so is a path a file system could read as another file (backslash, control character, a space
or a dot at the end of a name).

| Safe | Human-only, among others |
|---|---|
| `README.md`, `README.*.md`, `CHANGELOG.md` | **Agent instructions wherever they are:** `AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `SKILL.md`, any hidden folder |
| `docs/**` (except the two at right), `assets/**` | **These rules:** this file, `tools/**`, `.github/**` (CI, permissions) |
| `evals/**` (except the three folders at right) | **Code and configuration anywhere:** `*.py`, `*.ps1`, `*.sh`, `*.yml`, `*.yaml`, `*.toml` |
| `project/**` | **Guard, hooks, installer:** `deployment/**`, `INSTALL.md`, `docs/upgrade-from-0.9.md` |
| | **Instructions and versions:** `worker/**`, `skills/**`, `integrations/**`, `distribution/**` |
| | `evals/aiws-orchestration/**`, `evals/aiws-09501/**`, `evals/four-pillars/**` (CI reads them) |
| | `LICENSE`, `.gitignore`, `.gitattributes`, `local.example/**` |

The exact lists are in `tools/check_merge_class.py`. A test fails when a tracked file matches no rule, and another if a
script that `tools/check_all.py` runs is ever classified safe.

## 4. How a pull request merges

1. The author opens it with one line `AIWS-AUTHOR family=<claude|codex|gemini>` in the body and turns on auto-merge
   (`gh pr merge <n> --auto --squash`).
2. An agent of another family reviews the head SHA. If it approves, it runs:

   ```text
   gh workflow run merge-class.yml -f pr=<n> -f sha=<40-hex head SHA> -f family=<its family>
   ```

3. The `merge-class-approve` job submits a native review as the App on that SHA, with the body
   `AIWS-APPROVE family=<family>`. The `merge-class-gate` job then decides and publishes the status `merge-class`.
4. With every required check green, GitHub merges.

A new push changes the SHA, so an older approval stops counting. The App's latest verdict on the head decides, so a
dismissed or withdrawn approval counts as none. To decide again without approving (for example after `main` turns
green), run the same command without `-f family=`. Comments and reviews by people never approve.

`.github/workflows/merge-class.yml` runs from `main` (`pull_request_target`, or a dispatch), so a pull request cannot
weaken its own gate; its head is fetched as data for `git diff` and none of its code runs. The App key is a secret of
the environment `aiws-approver`, which only runs of `main` can use, and the token made from it can only write pull
request reviews.

| Status | When | Merge |
|---|---|---|
| `success` | all of section 2 | may merge |
| `pending` | reserved path, large deletion, `main` not green, or no valid approval (also while the App is not set up) | blocked: waiting |
| `failure` | bad or missing author line, fork, no changed files, PR not open, stale head, wrong base, git, API or script error | blocked: error |

No status (the job never ran) blocks too.

## 5. Stop and undo

- **One pull request:** *Disable auto-merge* on it, or turn it into a draft.
- **Everything:** *Settings → General → Allow auto-merge*, off. Or delete the repository variable `AIWS_APPROVER_BOT`:
  from the next run on, nothing is approved (statuses already published stay).
- **A merge:** the *Revert* button opens the inverse pull request. It does not uninstall what someone already installed.

## 6. Accepted limits

- **The App separates the record, not the agents.** All agents act through one GitHub account, so any of them can start
  the approval, and the family is what that agent claims. The App gives a native review bound to the SHA that only the
  workflow of `main` can write; it does not prove who asked for it.
- That account is an administrator: it can bypass the ruleset or change these settings. Closing this needs agents that
  work with an account without admin rights.
- A workflow on any branch of this repository can still publish `merge-class` on any head (source bound to GitHub
  Actions, not to one workflow), and the last one wins. It cannot read the App key.
- `main` is judged when the gate runs. A run of `main` that turns red afterwards (a re-run, a scheduled scan) does not
  withdraw a `success`; after a merge the up-to-date rule forces a new SHA and a new decision.
- A change to the workflow is first exercised by the pull request after it, because it runs from `main`.

## 7. Stage 2 (off)

After **10 pull requests in a row that merged by themselves with none reverted**, the Human may also let code fixes merge,
when each one brings a test that fails without the fix and stays outside everything section 3 reserves: guard, hooks,
installer, agent instructions, Skills, CI, these rules, permissions, dependencies, versions and large deletions.

Nothing turns it on by itself. It takes a pull request, merged by the Human, that names the code paths that qualify and
changes the gate and its tests. A revert starts the count again.

## 8. Repository settings

In force (`gh api`, 2026-12-16): auto-merge, branch deletion on merge, squash only; ruleset `Protect main` (29278581)
requires a pull request, an up-to-date branch, `aiws-checks` and `merge-class` (source: GitHub Actions); 0 required
approvals; admin bypass in `pull_request` mode. Actions may not approve pull requests.

Still to do by the Human, after this version of the gate reaches `main`: create the App (only *Pull requests: read and
write*, installed only on this repository), the environment `aiws-approver` restricted to `main` with the secret
`AIWS_APPROVER_KEY`, the variables `AIWS_APPROVER_CLIENT_ID` and `AIWS_APPROVER_BOT` (`<app slug>[bot]`), and add the
other pull request checks (`windows-bootstrap`, `evidence-loop-windows`, `gitleaks`, `Analyze (python)`,
`Analyze (actions)`) to the ruleset's required checks. Until then nothing merges by itself.

## 9. Left open

- `aiws-skills` needs its own copy of the gate and a path table (its content is Skills, all Human-only under this rule).
  Publish its `merge-class` status on a PR before requiring it: a required check that never reports blocks every merge.

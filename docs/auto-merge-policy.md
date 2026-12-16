# Auto-merge policy for low-risk changes

Applies to `icaceresc/aiws`. The Human decided the strict version on 2026-12-11 (step 5(2) of
[jp-aiws-half.md](../project/plans/jp-aiws-half.md)) and on 2026-12-16 approved merging by stages, with the approval
published by a separate identity (a GitHub App). AIWS is public and installs from the tip of `main`: what merges reaches
whoever installs next.

## 1. Stages

| Stage | What may merge by itself | State |
|---|---|---|
| 1 | Documentation and history | **On** (merges only once section 8 is done) |
| 2 | Also code fixes that bring their test | **Off** (section 7) |

Stage 1 was **narrowed on 2026-12-16**: `project/**` is reserved, plans included. Agents receive the context and the
active plan when a session starts and carry the plan's steps out, so editing them is instructing the agents.

## 2. The rule

A pull request may merge by itself only when all of this holds:

1. Every required check passes on its head SHA and the branch is up to date with `main`.
2. **`main` is green:** every push run of the tip of `main` passed, `aiws-checks` among them.
3. Every changed path is **safe** (section 3) and the branch is in this repository, not a fork.
4. It deletes little: the whole pull request removes at most 200 lines and deletes at most 3 files.
5. An agent of **another family** than the author approved **that exact SHA**, and the approver App published it.

Everything else the Human merges (the ruleset's admin bypass stays). Any error blocks. A path no rule lists is
Human-only. No approval is required by the ruleset, so a pull request the Human merges by hand needs none.

## 3. Which paths are safe

Only documentation and history, and only of an allowed file type (`.md`, `.txt`, `.json`, `.jsonl`, `.svg`, `.png`).
Human-only rules win and match case-insensitively.

| Safe | Human-only, among others |
|---|---|
| `README.md`, `README.*.md`, `CHANGELOG.md` | **Agent instructions wherever they are:** `AGENTS.md`, `CLAUDE.md`, `GEMINI.md` and their variants (`AGENTS.override.md`, `CLAUDE.local.md`), `SKILL.md` |
| `docs/**` (except the two at right) | **Agent configuration wherever it is:** hidden files and folders, `_agents/`, `_agent/`, `hooks.json`, `mcp_config.json`, `skills.json`, `plugins.json`, `rules.json` |
| `evals/**` (except the three folders at right) | **Context and plans:** `project/**` |
| `assets/**` | **These rules:** this file, `tools/**`, `.github/**` (CI, permissions) |
| | **Code and configuration anywhere:** `*.py`, `*.ps1`, `*.sh`, `*.yml`, `*.yaml`, `*.toml` |
| | **Guard, hooks, installer:** `deployment/**`, `INSTALL.md`, `docs/upgrade-from-0.9.md` |
| | **Instructions and versions:** `worker/**`, `skills/**`, `integrations/**`, `distribution/**` |
| | `evals/aiws-orchestration/**`, `evals/aiws-09501/**`, `evals/four-pillars/**` (CI reads them) |
| | `LICENSE`, `.gitignore`, `.gitattributes`, `local.example/**` |

Also Human-only, wherever they are: a symlink, a submodule or an executable file; a binary that is not a new `.png`; a
name Windows cannot hold or with control or invisible characters; and a name that differs from another only in case or
Unicode form.

The exact lists are in `tools/check_merge_class.py`. A test fails when a tracked file matches no rule, and another if a
script that `tools/check_all.py` runs is ever classified safe.

## 4. How a pull request merges

1. The author opens it with one line `AIWS-AUTHOR family=<claude|codex|gemini>` in the body and turns on auto-merge
   (`gh pr merge <n> --auto --squash`).
2. An agent of another family reviews the head SHA. If it approves, it runs:

   ```text
   gh workflow run merge-class.yml -f pr=<n> -f sha=<40-hex head SHA> -f family=<its family>
   ```

3. The `merge-class-gate` job checks section 2 and the App publishes the status `merge-class` on that SHA.
4. With every required check green, GitHub merges.

That status is the whole approval: there is no review to submit, read or dismiss. A pull request event never approves,
so a new push needs a new approval, and so does a change of title, body or base, or reopening. To withdraw an approval,
run the same command with `-f family=none`. If `main` was not green, run it again once it is. Comments and reviews
never approve.

`.github/workflows/merge-class.yml` runs from `main` (`pull_request_target`, or a dispatch), so a pull request cannot
weaken its own gate; its head is fetched as data for `git diff` and none of its code runs. The App key is a secret of
the environment `aiws-approver`, which only runs of `main` can use, and the token made from it can only write commit
statuses. A workflow on another branch can publish a `merge-class` status only as GitHub Actions, which the ruleset
does not accept (section 8, step 5).

| Status | When | Merge |
|---|---|---|
| `success` | all of section 2 | may merge |
| `pending` | reserved path, large deletion, `main` not green, or not approved | blocked: waiting |
| `failure` | bad or missing author line with no reserved path, no changed files, PR not open, stale head, wrong base, git, API or script error | blocked: error |

No status (fork, App not set up, or the job never ran) blocks too.

## 5. Stop and undo

- **One pull request:** *Disable auto-merge* on it, turn it into a draft, or withdraw the approval.
- **Everything:** *Settings → General → Allow auto-merge*, off. This is the switch: deleting the App or its key stops
  new approvals but leaves published ones standing.
- **A merge:** the *Revert* button opens the inverse pull request. It does not uninstall what someone already installed.

## 6. Accepted limits

- **The App separates the machine's verdict, not the agents.** All agents act through one GitHub account, so any of them
  can start the approval, and the family is what that agent claims.
- That account is an administrator: it can bypass the ruleset or change these settings. Closing this needs agents that
  work with an account without admin rights.
- Any workflow that reaches `main` can use the App key. Only the Human merges `.github/**`.
- `main` is judged when the gate runs. A run of `main` that turns red afterwards (a re-run, a scheduled scan) does not
  withdraw a `success`; after a merge the up-to-date rule forces a new SHA and a new approval.
- A change to the workflow is first exercised by the pull request after it, because it runs from `main`.
- Every run of the gate shows as a deployment to `aiws-approver` on the pull request.

## 7. Stage 2 (off)

After **10 pull requests in a row that merged by themselves with none reverted**, the Human may also let code fixes merge,
when each one brings a test that fails without the fix and stays outside everything section 3 reserves: guard, hooks,
installer, agent instructions, Skills, context and plans, CI, these rules, permissions, dependencies, versions and large
deletions.

Nothing turns it on by itself. It takes a pull request, merged by the Human, that names the code paths that qualify and
changes the gate and its tests. A revert starts the count again.

## 8. Turning it on

In force (`gh api`, 2026-12-16): auto-merge, branch deletion on merge, squash only; ruleset `Protect main` (29278581)
requires a pull request, an up-to-date branch, `aiws-checks` (any source) and `merge-class` (source: GitHub Actions);
0 required approvals; admin bypass in `pull_request` mode. Actions may not approve pull requests.

The Human does the rest, in this order. Nothing merges by itself until step 6, and the admin bypass keeps working at
every step, so `main` is never stuck.

1. Turn *Allow auto-merge* off.
2. Require every check, each with source **GitHub Actions**: `aiws-checks`, `windows-bootstrap`,
   `evidence-loop-windows`, `gitleaks`, `Analyze (python)`, `Analyze (actions)`.
3. Create the App (only *Commit statuses: read and write*, installed only on this repository), the environment
   `aiws-approver` restricted to `main`, then in it the secret `AIWS_APPROVER_KEY`, and the repository variable
   `AIWS_APPROVER_CLIENT_ID`.
4. Merge this version of the gate. From here `merge-class` shows as expected until step 5: merge with the bypass.
5. Once the App has published a status on a pull request, make that App the source of `merge-class`.
6. Turn *Allow auto-merge* on and try it with a one-line documentation pull request.

To go back past step 5, first make GitHub Actions the source of `merge-class` again, then revert the gate.

## 9. Left open

- `aiws-skills` needs its own copy of the gate and a path table (its content is Skills, all Human-only under this rule).
  Publish its `merge-class` status on a PR before requiring it: a required check that never reports blocks every merge.

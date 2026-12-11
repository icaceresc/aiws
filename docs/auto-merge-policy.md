# Low-Risk Auto-Merge Policy (DRAFT)

> **Status: DRAFT for Human decision.** Implements [jp-aiws-half.md](../project/plans/jp-aiws-half.md) step 5(2). No workflow, ruleset, or repository setting is changed by this draft.

## 1. Policy Rule

Applies to `icaceresc/aiws` and `icaceresc/aiws-skills` (path table below is built from `git ls-files` of `icaceresc/aiws`; `aiws-skills` applies the same rule to its own paths).

A pull request may auto-merge **only** when all four hold on the PR head SHA:
1. All required CI checks are green.
2. An agent of **another family** (e.g., Claude vs Codex vs Gemini) — or the Human — approves that SHA.
3. Every changed file matches a `safe` path glob below and **none** matches a `Human-only` glob.
4. No agent merges a change to its own CI.

**Human approval is mandatory** for the installer, guard, hooks, `.github/`, anything touching secrets or permissions, and any unlisted path (**fail-closed**).

## 2. Path Classification (`icaceresc/aiws`)

`Human-only` rules are evaluated first; any path not matching either list defaults to `Human-only`.

| Path glob | Class | Reason |
|---|---|---|
| `.github/**` | Human-only | CI workflows and permissions; no agent merges changes to its own CI. |
| `deployment/**` | Human-only | Installer (`setup/`), Windows bootstrap, guard & hooks (`continuity/`), verifier (`evidence-loop/`), and channel install guide. |
| `tools/check_*.py` | Human-only | CI checks (`check_all`, `check_private_terms`, `check_plans`, `check_links`, proposed `check_merge_class`). |
| `tools/build_*.py`, `tools/retain_previous_plugins.py`, `tools/verify_plugin_packages.py` | Human-only | Plugin/distribution builders, install retention wrapper, and package verifier. |
| `worker/**`, `AGENTS.md`, `CLAUDE.md`, `INSTALL.md` | Human-only | Canonical Worker rules, security boundaries, core fingerprints, and install runbook. |
| `distribution/**` | Human-only | Release manifests (`plugin.json`) and closure-checked release notes. |
| `.gitignore`, `.gitattributes`, `LICENSE`, `local.example/**`, `docs/auto-merge-policy.md` | Human-only | Repo-wide ignore/git rules, license, private-term template, and this policy itself. |
| `README.md`, `README.*.md`, `CHANGELOG.md` | safe | Top-level documentation and changelog; no executable code or permissions. |
| `docs/**` (except `docs/auto-merge-policy.md`), `assets/**` | safe | Static documentation, diagrams, flags, and logo media. |
| `evals/**` | safe | Evaluation fixtures, benchmarks, and routing/trace/continuity suites (see decision #2). |
| `tools/measure_overhead.py`, `tools/token_meter.py`, `tools/test_*.py` | safe | Read-only measurement helpers and tool unit tests (see decision #2). |
| `skills/**`, `integrations/**` | safe | Skill Markdown instructions/references and Orca integration docs/templates (see decision #2). |
| `project/context.md`, `project/plans/**` | safe | Project continuity context and mission plans (see decision #2). |
| *(any unlisted path)* | Human-only | Fail-closed default so new top-level files or folders require explicit classification. |

## 3. Technical Enforcement (Proposal Only — No Workflow Added)

- **Gate script:** [tools/check_merge_class.py](../tools/check_merge_class.py) (tested by [tools/test_check_merge_class.py](../tools/test_check_merge_class.py)) diffs `base...HEAD`, classifies every path with the table above, and exits `1` if any `Human-only` path lacks `--human-approved` or if `safe` paths lack `--cross-family-approved` (or `--human-approved`). `--audit` verifies every tracked file matches an explicit rule.
- **Proposed workflow (`.github/workflows/merge-class.yml`, not added here):**
  ```yaml
  name: merge-class
  on:
    pull_request: { types: [opened, synchronize, reopened] }
    pull_request_review: { types: [submitted, dismissed] }
  permissions: { contents: read, pull-requests: read }
  jobs:
    merge-class:
      runs-on: ubuntu-24.04
      steps:
        - uses: actions/checkout@<pinned-sha> # fetch-depth: 0, persist-credentials: false
        - name: Check merge class and head-SHA approvals
          run: python -B tools/check_merge_class.py --base "$BASE_SHA" $APPROVAL_FLAGS
  ```
- **Tamper resistance:** A `pull_request` workflow runs the PR branch's YAML, so a PR touching `.github/**` could weaken `merge-class`. Prevent that by pairing `merge-class` with `.github/CODEOWNERS` (`/.github/ @icaceresc`, plus Human-only paths) and `require_code_owner_review: true`, or running the gate from an out-of-branch GitHub App.

## 4. Required GitHub Settings and Rulesets (Do Not Run Before Approval)

Verified current state: `allow_auto_merge` is `false`; ruleset `Protect main` (ID `29278581` on `icaceresc/aiws`; `29293135` on `icaceresc/aiws-skills`) enforces `deletion`, `non_fast_forward`, and `pull_request` (`required_approving_review_count: 0`, `dismiss_stale_reviews_on_push: false`, `require_code_owner_review: false`) with no `required_status_checks`.

| Policy requirement | GitHub setting / ruleset rule |
|---|---|
| Auto-merge enabled | Repo setting `allow_auto_merge: true` (optional: `delete_branch_on_merge: true`). |
| Green required CI + gate | `Protect main` -> `required_status_checks` (`strict_required_status_checks_policy: true`): `aiews-checks`, `windows-bootstrap`, `evidence-loop-windows`, `merge-class`. |
| Independent review on head SHA | `Protect main` -> `pull_request`: `required_approving_review_count: 1`, `dismiss_stale_reviews_on_push: true`, `require_last_push_approval: true`. |
| No self-merged CI changes | `.github/CODEOWNERS` + `pull_request.require_code_owner_review: true` (Human `@icaceresc` owns `.github/**` and Human-only paths). |

Proposed commands (not executed; mirror on `icaceresc/aiws-skills` ruleset `29293135` with its CI check names):

```sh
gh api -X PATCH repos/icaceresc/aiws -f allow_auto_merge=true

gh api -X PUT repos/icaceresc/aiws/rulesets/29278581 --input - <<'JSON'
{
  "name": "Protect main", "target": "branch", "enforcement": "active",
  "conditions": { "ref_name": { "include": ["~DEFAULT_BRANCH"], "exclude": [] } },
  "bypass_actors": [{ "actor_id": 5, "actor_type": "RepositoryRole", "bypass_mode": "pull_request" }],
  "rules": [
    { "type": "deletion" },
    { "type": "non_fast_forward" },
    { "type": "pull_request", "parameters": {
        "required_approving_review_count": 1, "dismiss_stale_reviews_on_push": true,
        "require_code_owner_review": true, "require_last_push_approval": true,
        "required_review_thread_resolution": false, "require_extra_approval_for_unattributed_changes": true,
        "allowed_merge_methods": ["merge", "squash", "rebase"] } },
    { "type": "required_status_checks", "parameters": {
        "strict_required_status_checks_policy": true,
        "required_status_checks": [
          { "context": "aiews-checks" }, { "context": "windows-bootstrap" },
          { "context": "evidence-loop-windows" }, { "context": "merge-class" } ] } }
  ]
}
JSON
```

## 5. Open Decisions for the Human

1. **Agent GitHub identities:** GitHub blocks self-approval; if agents share `@icaceresc`, `required_approving_review_count: 1` prevents agent auto-merge. Create separate GitHub Apps / bot accounts per family, or keep count `0` and verify cross-family approval inside `merge-class`?
2. **Borderline paths:** Keep `skills/**`, `integrations/**`, `project/**` (`commits: authorized`), `tools/test_*.py`, and CI-invoked `evals/` validators (`validate.py`, `check_routing.py`) `safe`, or move any of them to `Human-only`?
3. **Workflow tamper protection:** Enforce `.github/**` protection with `.github/CODEOWNERS` + `require_code_owner_review: true`, or move `merge-class` to an out-of-branch GitHub App?
4. **Merge mechanics:** Restrict `allowed_merge_methods` (e.g., `["squash"]`) and enable `delete_branch_on_merge: true`?
5. **Admin bypass & rollout:** Keep admin `pull_request` bypass (role `5`), require up-to-date branches (`strict_required_status_checks_policy: true`), and apply the same changes to `icaceresc/aiws-skills` (ruleset `29293135`)?

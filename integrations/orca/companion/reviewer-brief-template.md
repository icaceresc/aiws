# Reviewer brief — <mission id>, <step or PR>: <short title>

The brief a coordinating agent (or the agent doing the task) sends to an independent reviewer, only for risk (public code, security, data, anything irreversible; not every mission) (an Orca worker of **another agent family** than the
author, chosen with the [Smart Routing table](../smart-routing.md)), beside the [task prompt template](task-prompt-template.md).
Each independent review starts a **new** reviewer session; only later rounds of the same review may continue it.
Fill every `<...>`; delete nothing below the line. The rules restate the orchestration Skill
([worker-routing.md](../../../skills/aiws-orchestration/references/worker-routing.md), independent review row;
[orca-loop.md](../../../skills/aiws-orchestration/references/orca-loop.md), step 6;
[development-and-model-work.md](../../../skills/aiws-orchestration/references/development-and-model-work.md),
independent review proportional to risk). Where this brief and the Skill differ, the Skill's wording wins.

Language of the review: <Spanish or the working language>. Requested setup: <agent, model, effort>; the reviewer
reports the setup it observes.

---

## What to review

- Repository `<owner/repo>`, PR `#<N>` from `<branch>` into `<base branch>`.
- **Exact SHA under review: `<40-hex head SHA>`** against base `<40-hex base SHA>`. Review that commit and nothing
  else: `git fetch` and `git checkout --detach <SHA>`, never the branch name. Before and after the review,
  `git rev-parse HEAD` and the PR head (`gh pr view <N> --json headRefOid`) must both equal that SHA; if either
  differs, stop and report the three values.
- Acceptance the change must meet (from the task prompt, not the author's summary): <the step's acceptance lines>.
- Checks to run: <exact commands, written by the coordinating agent>.
- Out of scope for findings: <what the task prompt excludes>.

You get the diff and the criteria, not the author's reasoning: judge the change, not its report.

## Rules (read-only review)

1. **First step: the report checks.** (a) The coordinating agent's check of the author's report, run on the author's
   tree as [orca-loop.md](../../../skills/aiws-orchestration/references/orca-loop.md) step 6 says (with
   `--commits`, `--pushed`, `--clean` and `--pr`): its verdict and findings are <pasted here by the coordinating agent>;
   quote them. (b) Your own check of the exact SHA: `python -B "<hooks>/aiws_report.py" check --repo . --base <base
   SHA> --head <SHA> --files-file <list file> --commits <declared commits> --pr <N> --test "<check>" --report <report
   file>`, with `--head <SHA>`, never `--branch`, so no other local or remote commit is judged. Quote its verdict
   (PASS, REVIEW or FAIL) and every finding. Report files saved by the coordinating agent: <report file>, <files list>.
2. **Read-only.** Do not edit, stage, commit, push, merge, tag, comment on GitHub, open or close PRs or issues, or
   change any setting, hook or credential. Never switch a control off to test it (no `--no-verify`, no
   `AIWS_GUARD=off`, no sandbox or permission flags).
3. **One scratch folder of your own.** Write only inside one new, uniquely named folder of your worktree,
   `scratch/review-<step>-<random>`, for clones, fixtures and outputs. Never write elsewhere; never delete anything
   outside that folder, nor branches, worktrees or files you did not create. Leave the folder for the coordinating agent.
4. **Test strings in files.** Put any input with quotes, `$`, backticks, newlines or non-ASCII characters in a file
   inside your scratch folder and pass the file, never paste it into a command line.
5. **No personal data.** No credentials, values, personal paths, account identifiers or transcript excerpts in the
   review; refer to a secret by its variable name.
6. **Stop and report** instead of working around a denial, a sandbox, a missing permission or a check that cannot
   run: name the check and the exact error.

## Verdict and findings

Answer with `worker_done` (three sentences) and the detailed review in <report path or the message body>:

- **Reviewed SHA:** the 40-hex SHA you checked out (`git rev-parse HEAD`), and the base.
- **Verdict:** `APPROVE` or `CHANGES REQUIRED`. Any `blocking` finding means `CHANGES REQUIRED`.
- **Findings**, most severe first, each with file and line, a concrete failing input or scenario, and the expected
  result:
  - `blocking`: the change is wrong, unsafe or misses an acceptance line; it must be fixed before merge.
  - `non-blocking`: a real defect or risk that may be fixed later; the coordinating agent records it.
  - `note`: a question, a style point or a pre-existing problem outside the diff.
- **Checks:** each command you ran and its result; each check you skipped and why.
- **Report check:** its verdict and findings (rule 1).
- **Setup:** requested versus observed agent, model and effort; UNKNOWN when not observable.

A later round reviews the new head SHA in full against the same criteria and says which earlier findings are
resolved.

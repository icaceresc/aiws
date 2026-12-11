# Job Packet — <mission id>: <short title>

Language of the report: <Spanish or the working language>. Authored by the Head of Engineering; approved by the Human (GO: <date or item>).

## Objective
<The outcome the Human wants, in one or two sentences, and why it matters.>

## Context and source owners
<Repository, branch and baseline. Files, documents or decisions that own the facts. Read these first. Facts verified vs. assumptions.>

## Scope
- **In:** <what this mission changes>
- **Out:** <what it must not touch>
- **Allowed changes / prohibited changes:** <paths, systems, data>

## Authority
- **Autonomy:** A0–A3 for the Orchestrator. A1 local reversible work needs no gate.
- **A2 (material changes):** the Head of Engineering approves through `ask`, within: <limits>.
- **A3 (architecture, ownership, scope, business, methodology, release):** the Human, through the Head of Engineering.
- **Authorized:** <branches, commits, push of change branches, PRs, local installs, tools, Workers, models/effort or "Orchestrator's own routing">.
- **Not authorized without a new GO:** <release, tag, merge to the stable branch, deploy, deletion, repository or remote changes>.

## Expected result and acceptance
<Observable conditions that define DONE. Checks that must pass, with exact commands. Evidence the report must contain.>

## Plan and gates
<Steps or phases and the gates where the Orchestrator must `ask` the Head of Engineering (for example Gate 1: design before code).>

## Stop conditions
Stop and `ask` on: missing material information; contradicting sources of truth; scope excess; an unauthorized dependency; risk to data or irreversible state; an unauthorized A2/A3 decision; evidence that contradicts a premise; a failed critical check; usage or quota limit (then write the plan `status: active`).

## Report
One `worker_done` with a three-sentence body (what was done, what was found, what is left) and `--outcome`. Detailed report in <language>: changes by file, checks and results, failed or skipped checks, verified vs. expected, open issues, repository state.

## Notes
The Orchestrator never handles bot items; it reports to the Head of Engineering. No personal data, credentials or private transcripts in any text.

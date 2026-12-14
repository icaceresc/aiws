# Task prompt — <mission id>: <short title>

Authored by the Head of Engineering; approved by the Human (GO: <date or item>). Keep it to 3 to 5 lines by default.

Fast lane: one agent does the task directly; a coordinating agent only for hours of work or parallel parts; independent cross-family review only for risk (public code, security, data, anything irreversible); the guard, checks, CI and the Human's decisions stay in every lane.

Add a part only when the task needs it (context and source owners, authorized branches or tools, stop conditions).

- **Goal:** <the outcome the Human wants, in one or two sentences, and why it matters.>
- **Done when:** <observable conditions, the checks to pass with exact commands, the evidence the report must contain.>
- **Do not touch:** <paths, systems, data, and anything not authorized without a new GO: release, tag, merge to the stable branch, deploy, deletion, remote changes.>
- **Report:** one `worker_done` with a three-sentence body (what was done, what was found, what is left) and `--outcome`; detailed report in <language>: changes by file, checks and results, failed or skipped checks, open issues, repository state.

Permissions: local reversible work inside the task needs no approval; a material change beyond it is approved by the Head of Engineering through `ask`, within <limits>; architecture, ownership, scope, business, methodology or release is the Human's, through the Head of Engineering. Stop and `ask` on missing material information, contradicting sources, scope excess, risk to data or irreversible state, a failed critical check or a usage or quota limit (then write the plan `status: active`). A delegate responsible for orchestration never handles bot items; it reports to the Head of Engineering. No personal data, credentials or private transcripts in any text.

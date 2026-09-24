# Development and Model Work

## Repository development

For maintained repositories, first understand the real objective and affected context. Before non-trivial implementation, make the expected result, invariants, constraints, acceptance criteria, and verification method clear. Establish the repository baseline, current branch, revision, and working-tree state; isolate approved change work before editing. An unexpected dirty tree is a stop condition, not an invitation to mix changes.

Implement the minimum change that satisfies the agreed behavior. Use a proportional failing test or other reproducible evidence when it materially reduces risk, then run relevant checks and inspect the diff and minimal dependency closure. Do not create test frameworks, wrappers, documentation, or abstractions ritualistically. A branch protects versioned files only; external effects still need their own authorization and reversible path where possible. Merge, publication, deployment, and similar external actions require their applicable approval.

## Model development overlay

For predictive models, experiments, data work, or notebooks, add this overlay to repository discipline. Define the decision, population, observation unit, target, time horizon, feature availability, error cost, and usefulness criteria before selecting a model. These are consequential methodological choices; where evidence does not settle them, gather read-only evidence first and use a Human gate before implementation that assumes them.

Choose validation to represent real use, inspect leakage explicitly, and report relevant data size and time range. Define a defensible baseline before complexity; choose metrics from the decision and error cost before seeing results. Advance through one interpretable material change at a time, compare it reproducibly, and stop when evidence is sufficient for the decision instead of accumulating analysis.

In exploratory work, stop each bounded technical unit before the next unadopted methodological gate. A human-facing notebook should communicate question, bounded work, useful output, and short interpretation; it is not a debugging log. Preserve enough provenance to reconstruct source, transformation, data, result, and claim, but do not add tracking infrastructure unless it solves an observed need.

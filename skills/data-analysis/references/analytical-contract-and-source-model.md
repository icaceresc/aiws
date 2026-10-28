# Analytical contract and source model

Detail for workflow steps 3–6 of the Data Analysis Skill.

## Metric contract

For each metric declare entity and row grain, time/as-of rule, eligible population, numerator, denominator, missing/censored/unknown treatment, deduplication, weighting, and whether repeated observations are independent. Establish join keys and cardinalities before combining grains. Keep retrospective outcomes separate from fields available at decision time.

## Source model

Prefer an existing reusable curated fact/dimension model or a validated detailed analytical view at the required grain. A single source of truth is a governed **meaning and lineage**, not a mandate for one physical table or one workbook data source. Multiple tables related within one semantic model can be correct; independent sources are justified by distinct grains, confidentiality, frozen reproducibility, performance, or source constraints. Do not create one extract per chart by habit; do not flatten unrelated grains merely to achieve one-table purity.

When auditing or proposing sources, record one decision per source:

| Decision | Requires |
|---|---|
| Reuse | Grain, owner/lineage, and the consumers it already serves |
| Keep | One named reason: correctness, performance, reproducibility, privacy, or technical constraint, with its evidence |
| Eliminable | The replacement source and calculation, plus a reconciliation showing equal outputs and filter behavior |

Without that reconciliation, the decision is keep, not eliminable.

## Computation placement

Use BI calculations for simple ratios, sums, counts, minima, segmentation, and exploratory slicing when their filter behavior is correct. Put stable entity logic, join-safe transformations, event windows, complex ranking/statistical metrics, and reusable business definitions in the governed upstream layer or verified semantic model when warranted. Preaggregate/materialize only for a documented correctness, cost, latency, scale, privacy, or snapshot requirement. Compare a simpler candidate before adding complexity.

## Filter semantics

| Policy | Meaning | Must be visible |
|---|---|---|
| Dynamic | Recomputed from detail under the current filters | Units and population |
| Fixed reference | Computed once on a declared population | That it is fixed, and on which population |
| Precomputed domain | Valid only for the filter values it was computed for | The valid domain; other selections restricted or flagged |

Specify whether a selection changes the population or merely selects an existing group; state whether ranking/deciles are recomputed or inherited from the full portfolio. When a scored-population ranking and an observed-label ranking both exist, define each, state which metrics each validly supports, and label which one every view uses. Never present a fixed AUC/average-precision/top-K figure as dynamically filtered, or treat unknown outcome rows as negatives. Check evaluation population versus production scoring population.

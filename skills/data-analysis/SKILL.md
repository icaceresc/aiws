---
name: data-analysis
description: Design, build, audit, and communicate reproducible descriptive analytics and BI products from evidence-backed data, with explicit grain, metric definitions, filter semantics, source reuse, and real-use visual QA. Use for analytical questions, dashboards, metric contracts, and analytical source models; not for predictive-model development, source-system dictionary reconstruction, or slide decks.
---

# Data Analysis

Create useful, trustworthy analytical answers and reusable BI products. The outcome is a decision or understanding, not the number of charts, data extracts, or data sources.

## Ownership and routing

This is a specialist methodology overlay. Inherit Human gates, mission control, bounded delegation, autonomy, general repository engineering, and global acceptance from the canonical **AI Work System Orchestrator**. Use **Model Development** for target design, training, predictive validation, and leakage methodology; use **Semantic Data Dictionary** for reconstructing unknown source systems; use **Data Engineering** for pipeline reliability and dimensional history; use **Presentation Design** for slide decks. Do not duplicate any of those owners. This Skill owns analysis questions, analytical data contracts, metric and filter semantics, information design, and analyst-facing acceptance.

Remain tool-, renderer-, provider-, and file-format-neutral. Existing project conventions, data access controls, and approved definitions take precedence. Do not turn a BI request into a framework, data platform, or new semantic service without demonstrated need.

## Workflow

1. **Question before visualization.** Identify the audience, decision, analytical question, unit of observation, period, comparison, and what conclusion the evidence can support. Distinguish exploration, retrospective evaluation, and operational consumption. For distributions, composition, uncertainty or dashboard design, consult [analysis and visual decisions](references/analysis-and-visual-decisions.md).
2. **Inspect existing assets first.** Inventory credible datasets, curated views, established semantic models, workbook measures, existing charts, documentation, and approved transformations. Do not recompute or duplicate validated information without a reason.
3. **Contract the analytical population.** Declare grain, time/as-of rule, population, numerator, denominator, and unknown-outcome treatment for every metric before combining grains. Follow [analytical contract and source model](references/analytical-contract-and-source-model.md).
4. **Choose the smallest adequate source model.** A single source of truth is a governed meaning and lineage, not one physical table. Reuse a validated detailed source and record a named reason for every independent or materialized source.
5. **Put computation where it belongs.** Keep simple, filter-correct calculations in the BI layer and stable entity logic, complex ranking, and statistical metrics in a governed upstream layer when warranted.
6. **Define filter semantics explicitly.** Classify each metric as dynamic, fixed reference, or valid only for a precomputed filter domain, and make the difference visible.
7. **Design the explanation.** Match visual encodings to the question and audience, including non-color cues and access without hover. Use concise titles, clear axes, units, and accessible tooltips. Put necessary methodological limitations where users can find them; avoid redundant on-chart paragraphs. Support exploration without presenting exploratory patterns as confirmed or making a number seem more precise or causal than it is.
8. **Verify against independent evidence.** Reconcile row counts, keys, nulls, numerator and denominator, summary-to-detail totals, controls, filtered subsets, empty and single-class selections, temporal windows, and cross-tool outputs. Inspect the actual rendered dashboard, test interactions and usability with the target screen size, and measure performance before optimizing. Static or schema checks alone do not establish analytical correctness or runtime functionality.
9. **Handoff and adoption.** Provide source/measure lineage, a compact metric contract, tested filters, reproducible transformation instructions, known limits, and a clear separation of machine-generated and manually polished assets. Publishing, changing source-of-truth definitions, or exposing client-level records requires the applicable Human/security approval; a technically working dashboard is not automatically safe for server publication.

## Minimal decision rules

- **One question → one traceable definition; many charts may reuse it.** Do not confuse a reusable source with a single giant dataset.
- **Grain before join; population before percentage; denominator before interpretation; time before causality.**
- **Dynamic if correct; fixed if honest.** Different filter behavior must be visible.
- **Observed vs scored ≠ interchangeable.** Null/unknown outcomes are never silently relabeled.
- **Reuse before regenerate.** Require an evidence-backed reason before adding a new source or semantic layer.
- **Performance is measured.** Do not optimize based solely on file size or intuition.
- **Human-readable output, reproducible provenance.** Presentation polish must not erase methodological cautions.

## Acceptance evidence

A suitable result contains: the analytical question and supported decision; grain/time/population; source ownership and justified derived sources; metric formulae and filter policies; a reconciliation against independent detail or authoritative baseline; tested dashboard behavior on the real application; and explicit unresolved limits. Do not declare DONE from successful file generation or an agent's unsupported claim.

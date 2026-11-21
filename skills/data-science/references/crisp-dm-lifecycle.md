# CRISP-DM Lifecycle

Use these phases iteratively. Evidence can send work back to an earlier phase; contradictory evidence reopens the affected methodological gate. The phase labels organize specialist reasoning and do not dictate project-plan phases.

## 1. Business Understanding

Define the problem through the decision or use the result must support, not through a preferred model. Establish, as applicable:

- the population and what one observation or row represents;
- the target or label;
- the prediction horizon and the moment a prediction is made;
- which features truly exist at that prediction moment;
- the types and relative costs of errors; and
- the criterion that would make the result useful.

For event-based targets, distinguish the prediction horizon, measured from the scoring moment, from any outcome-resolution rule measured from a later event (for example, a window that closes some time after a relationship or process ends). They are not automatically the same, and the resolution rule may delay when the outcome is known or the action is possible. When that changes what the decision-maker can do or wait for, do not silently redefine the target: raise it as a problem-definition gate.

Connect prediction to decision and value: what the output is meant to inform, whether that decision can actually be taken with the information and capacity available at scoring time, and what the resulting decisions gain or cost, in terms the Human adopts. Do not assume money, ROI, or any particular action as the universal measure; the definition of value is a Human-owned business choice.

Problem definition, target, population, observation unit, horizon, and prediction moment are material methodological choices. If evidence cannot settle them, they require Human/Orchestrator adoption; technical convenience is not a valid substitute. Do not begin material cleaning, splitting, features, baseline implementation, training, or tuning while those choices remain unresolved. A bounded read-only inspection may instead establish what existing code, documentation, and data prove, identify ambiguities, and flag post-event or leakage candidates without deciding.

## 2. Data Understanding

Understand the real data before designing validation or modeling. Report the dataset size and any relevant observed time range. Investigate only what can change a decision, including:

- population coverage and representativeness;
- target quality and observability;
- material missingness and anomalies;
- temporal, group, and entity structure;
- historical relationships between candidate variables and the target when relevant;
- redundancy or dependence among candidate variables when it can affect a decision;
- drift or change over time when relevant;
- duplicate and near-duplicate risks; and
- evidence needed to decide the target, population, split, features, or evaluation.

EDA reduces uncertainty that matters; it is not an exhaustive ritual. Each material analysis should state the question it answers and the possible decision it informs. Use figures when they communicate the pattern better and retain exact-value tables when exact values are the evidence. Prefer explicit denominators, consistent time cuts, and frozen rules for historical comparisons. Do not retain giant outputs merely because they helped debugging.

When outcomes resolve with delay or rows repeat per entity, also audit label availability, censoring, and maturation, and the row, entity, and outcome structure, before designing validation; see [historical supervision validity and repeated observations](validation-and-leakage.md).

Investigate target, temporal, entity/group, preprocessing, and duplicate/near-duplicate leakage explicitly. An implausibly excellent metric is a leakage signal to investigate, not automatically a success. Apply [the validation and leakage rules](validation-and-leakage.md).

## 3. Data Preparation

Let the adopted validation design govern what transformations may learn. Where applicable, split before fitting learned preprocessing; fit imputers, scalers, encoders, selectors, and comparable learned transformations only on information the design permits, then apply them to held-out data. Prefer pipelines or equivalent mechanisms that enforce the boundary by construction without prescribing a library.

Confirm feature availability at prediction time. Review preprocessing and feature engineering for leakage, and do not let data preparation silently choose an unresolved target, population, observation unit, horizon, prediction moment, or split. Follow repository-owned tooling, data access rules, and data conventions.

## 4. Modeling

Start with a defensible comparator: a heuristic, naive or constant prediction, simple model, current operational solution, or another appropriate baseline. The baseline asks whether added complexity buys material value; if it is sufficient for the intended decision, that is a valid outcome.

Experiment incrementally:

```text
baseline → one material change → execute → compare → interpret → decide
```

A material change might affect the feature set, preprocessing, algorithm, hyperparameter strategy, sampling, or target definition. Target, population, and split changes are not ordinary tuning dimensions: they reopen methodological gates and can invalidate comparisons. Preserve a negative result when it prevents repetition, but do not create tracking bureaucracy by default. Do not add complexity because a library makes it easy; require material value and do not prescribe an algorithm or framework.

## 5. Evaluation

Validation must represent expected use. Do not default blindly to random splitting: consider temporal or out-of-time, group/entity, random, or another evidence-supported design. A material design requires Human/Orchestrator adoption before implementation.

Choose primary metrics from the decision, use, target distribution, and error costs—preferably before viewing model results. Predictive metrics show how well the output separates or estimates, not that the supported decision improves; where the claim is about decision utility, also assess it in the decision and value terms adopted in Business Understanding, against the baseline or current practice. Add only diagnostic views that can inform a decision. Exploratory metrics do not become acceptance criteria by convenience; threshold strategy is decision-dependent; and no single metric automatically governs when several views matter.

Keep the final test for estimating performance, not selecting features, thresholds, or hyperparameters. Repeated decisions based on test results contaminate its role as an honest final estimate. Perform decision-relevant error analysis and robustness checks, and report measured fact, inference, and adoption decision separately. See [validation and leakage](validation-and-leakage.md) for the full evaluation boundary.

## 6. Deployment

CRISP-DM Deployment places the result into useful, reproducible operational or decision use. It is not AIEWS packaging or environment deployment.

Stabilize repeated experimental steps into a controlled pipeline only after the process is understood; premature abstraction hides what still needs inspection. A stable pipeline should make reruns and component comparisons controlled rather than manual.

Preserve enough evidence to identify, where possible:

- code version;
- data snapshot or version and how and when external data was obtained;
- parameters and configuration;
- split and validation design;
- metrics and results;
- material methodological decisions; and
- the difference from baseline.

Git versions code, not the state of an external dataset or system. Experiment tracking is optional infrastructure whose adoption requires demonstrated value. The final result must remain operationally useful, explainable, and defensible, with the chain `source → transformation → dataset → figure/output → claim` reconstructible even when the Human-facing interface is compact.

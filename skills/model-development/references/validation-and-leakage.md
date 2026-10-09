# Validation and Leakage

## Validation is a methodological design

Choose validation from expected use and the real temporal, group, entity, and duplication structure. Random splitting is one possible design, not a default. A Worker may gather evidence, quantify relevant structures, and compare alternatives before the gate; material validation or split design requires Human/Orchestrator adoption before code assumes it.

Changing an adopted split can invalidate prior comparisons. Treat it as a reopened methodological decision, not routine tuning.

## Learning boundary

Where applicable, create train, validation, and test boundaries before any learned transformation can access prohibited information. Fit imputers, scalers, encoders, feature selectors, learned feature construction, sampling logic, and analogous preprocessing only with information permitted by the adopted design. Apply the learned transformation to held-out data afterward. Prefer pipelines or equivalent enforcement by construction.

Review feature availability relative to the prediction moment. Preparation must not encode an unadopted problem definition.

## Leakage investigation

Investigate explicitly before trusting performance:

- **target leakage** — a feature contains or derives from the outcome;
- **temporal leakage** — information occurs after the prediction moment;
- **entity/group leakage** — entities cross boundaries in a way unavailable in real use;
- **preprocessing leakage** — reserved data contributes learned statistics or choices; and
- **duplicate/near-duplicate leakage** — materially equivalent records cross evaluation boundaries.

Treat implausibly excellent performance as a reason to search for leakage or design mismatch before treating it as success.

## Historical supervision validity

When the outcome resolves after the prediction, keep these times distinct, as applicable: the prediction time, the event or outcome time, the first time the label could have been known, and the observation ceiling (the latest point the data covers). A point-in-time feature does not make the label, the eligibility filter, or the cohort point-in-time.

- **Label availability.** A label known only through later data was not historically available. To simulate training at a past cutoff, use only labels first knowable at or before it. When that time cannot be reconstructed, report the validity limitation and escalate instead of approximating silently.
- **Censoring and maturation.** A record whose outcome cannot yet be resolved is not a negative. Outcomes may resolve at different speeds by class, segment, or cohort, so keeping only currently resolved labels can distort class balance and the evaluation population, and recent cohorts can look better or worse purely from immaturity. State the denominator (resolved, unresolved, excluded) with every rate.
- **As-of eligibility.** A cohort or maturity rule derived with information later than the simulated cutoff is a methodological choice, not a rule that could have been applied then. Justify it explicitly and do not reuse it silently for earlier dates.

## Repeated observations

When an entity appears in several rows, or several rows share one outcome or episode, distinguish the observation (row), the entity, and the outcome or episode. Their counts can differ greatly and answer different questions about coverage, dependence, and effective sample size; the row count is not the number of independent units.

Before adopting a validation design, measure entity and outcome overlap across the candidate boundaries and what remains after the proposed controls. Shared entities across the boundary are legitimate when future scoring involves known entities and a leak when it must generalize to new ones; shared outcomes across the boundary are a separate risk. Choose the design from expected use, label availability, and measured dependence; none of entity-disjoint, outcome-disjoint, time-only, random, or purged splitting is universal. A clean overlap check does not by itself make a validation set representative. State the evaluation unit and the unit of action, and account for within-group dependence when interpreting uncertainty.

## Metrics and test integrity

Select metrics from the supported decision, use, target distribution, and error costs. Prefer to choose primary metrics before viewing model results. There is no universal metric checklist. Calculate exploratory metrics when they help decide, but do not promote them to acceptance criteria merely because they are available.

Threshold choice belongs to the decision policy. When global and segment-level or other views all matter, no single metric governs automatically. Report separately:

- **fact** — the measured result;
- **inference** — the evidence-backed explanation; and
- **decision** — whether the result warrants adoption.

The final test estimates performance. It is not a feedback loop for features, preprocessing, thresholds, or hyperparameters; repeated use for those choices contaminates the estimate. Include error analysis and robustness checks only to the extent they can change the decision or qualify validity.

## Deterministic software versus statistical validity

Use proportional deterministic tests where useful for ingestion, transformations, features, schemas and contracts, preprocessing code, serialization, scoring interfaces, helpers, integration, and reproducible bugs.

Statistical model quality is not classical test-driven development. Support it with representative evaluation design, valid splits, baseline comparison, justified metrics, pre-agreed criteria or thresholds when appropriate, decision-relevant error analysis, robustness checks, and reproducible comparisons. A unit test that asserts an arbitrary accuracy threshold can detect a numeric regression; it does not prove the model is useful.

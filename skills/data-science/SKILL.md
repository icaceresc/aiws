---
name: data-science
description: Design and assess statistical inference, experiments, and predictive models with defensible evidence. Use for causal or statistical inference, experimental design, predictive learning and analytical notebooks; not for descriptive BI, pipeline operation or source-system dictionary reconstruction.
---

# Data Science

Use decision-first statistical reasoning to reach a useful, reproducible, and defensible inferential or predictive result. For predictive work, use CRISP-DM as a flexible lifecycle. The model is not the problem: the decision or real-world use it supports is.

## Ownership and scope

This Skill is a specialist methodology overlay. It does not own finite mission planning, project-control structure, Worker delegation, general repository development, Human gates, or global verification. In AIEWS, inherit those from the canonical Orchestrator and use this Skill for the model-development decisions inside that coordination.

Do not prescribe an algorithm, framework, metric bundle, split strategy, or experiment-tracking system by default. Repository-owned tooling and data conventions remain authoritative.

## Statistical and experimental decisions

For a descriptive metric, route to Data Analysis; for reconstructing unfamiliar source meaning, route to Data Dictionary. A statistical interval, hypothesis test or causal claim belongs here even when no predictive model is built. Share population and measure definitions with Data Analysis without taking ownership of its BI product.

Before inference, state the target population, estimand, observation and assignment units, comparison, time window and decision threshold or precision needed. Choose a design consistent with the question and available evidence; distinguish randomized allocation from observational comparisons. For randomized experiments, check allocation integrity, interference, cluster or repeated-measure dependence and follow-up; match uncertainty to the assignment design. For observational causal claims, state temporal ordering, plausible confounding, selection and assumptions, and test sensitivity where feasible. If identification is not credible, report association and its limitations, not a causal effect. Specify missingness and exclusions, uncertainty intervals, multiplicity and practical significance before interpreting results. A small sample or failed assumptions can make a directional claim inconclusive.

Use [study design and inference](references/study-design-and-inference.md) for the detailed decisions. Material methodology remains subject to the established Human/Orchestrator gates.

## CRISP-DM lifecycle

Treat the six phases as an iterative reasoning structure, not a rigid waterfall and not automatically six project-plan phases. A concrete mission may combine, revisit, or omit work when evidence and scope justify it; the canonical planning owner defines the finite plan.

1. **Business Understanding** — define the supported decision or use, population, observation unit, target when applicable, prediction horizon and moment when applicable, feature availability, error costs, and usefulness criteria before selecting a model.
2. **Data Understanding** — inspect the real data structure, coverage, target observability, time/entity structure, decision-relevant quality, drift, duplicates, and evidence needed for later methodological choices.
3. **Data Preparation** — prepare data within the adopted validation boundary; do not let transformations learn from held-out information or silently encode an unadopted problem definition.
4. **Modeling** — establish a defensible baseline, then test one interpretable material change at a time and require complexity to buy material value.
5. **Evaluation** — use a validation design that represents expected use, metrics tied to the decision and error costs, an honest final test, and decision-relevant error and robustness analysis.
6. **Deployment** — put the analytical result into useful, reproducible operational or decision use with sufficient provenance, traceability, stability, and explanation.

Read [the CRISP-DM lifecycle](references/crisp-dm-lifecycle.md) when defining or executing phase-specific work. Read [validation and leakage](references/validation-and-leakage.md) before adopting a split, learning preprocessing, trusting metrics, using a final test, or deciding how to test model-adjacent software. Read [experimentation and evidence](references/experimentation-and-evidence.md) for guided work, incremental experiments, notebooks, reproducibility, proportional verification, and defensibility.

## Always-on methodological gates

- **Problem before model.** When evidence cannot resolve the problem definition, target, population, observation unit, prediction horizon, or prediction moment, obtain Human/Orchestrator adoption. A Worker must not choose them for technical convenience. Before that gate, the first bounded task may gather read-only evidence, but must not perform material cleaning, splitting, feature engineering, baseline implementation, training, or tuning that assumes an answer.
- **Validation before learning.** A material split or validation design requires Human/Orchestrator methodological adoption before implementation. A Worker may inspect and compare alternatives first, but must not make a provisional choice that becomes adopted by inertia.
- **Bound work at unresolved gates.** During exploration, advance through the smallest logical unit useful to Human understanding and end a Job Packet before the next known unresolved methodological gate. Stop conditions do not repair an over-broad packet. Human adoption is not replaced by Worker confidence; autonomy may grow as the methodology stabilizes.
- **Baseline before complexity.** Define a defensible comparator before adding unnecessary complexity. When baseline definition materially shapes the claim, treat it as a gate. A sufficiently useful baseline is a valid result.
- **Explain before adoption.** Preserve enough evidence for every material methodological decision to distinguish measured fact, inference, and decision, and to explain alternatives, assumptions, validity effects, and provenance. A result that cannot be explained cannot be adopted.

## Two meanings of Deployment

**CRISP-DM Deployment** means placing an analytical or model result into useful, reproducible operational or decision use. **AIEWS Deployment** means adapting or packaging AIEWS for an environment, runtime, interface, or distribution. They are unrelated concepts that share a word; never use one as authority for the other.

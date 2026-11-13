# Study design and inference

Use this reference for an inferential or causal decision; descriptive summaries and metric contracts remain Data Analysis responsibilities. Unknown source semantics belong to Data Dictionary.

1. Define the estimand: population, treatment or exposure and comparator, outcome, time horizon, and summary contrast. Separate association, prediction and causal effect. Agree the minimum decision-relevant effect and uncertainty or precision before looking at results when feasible.
2. Record sampling and assignment units. In a randomized intervention, assess the randomization, balance, adherence, interference, attrition and measurement; analyze uncertainty in a way that respects clustered assignment and repeated measurements. Randomization does not cure missing outcomes or implementation failures. Document deviations and their likely direction of bias.
3. For an observational comparison, map the timeline and plausible confounders, selection and measurement errors. State assumptions needed to identify an effect, availability of relevant pre-exposure covariates and overlap; consider a suitable design and sensitivity checks. Adjustment cannot establish absence of unmeasured confounding. If assumptions are unsupported, narrow the claim to an association.
4. Specify how missing outcomes, exclusions, multiple comparisons, sequential looks and subgroup analyses are handled before interpreting estimates; distinguish planned and exploratory work. Quantify missingness by relevant group and discuss plausible bias. Do not silently drop missing outcomes or call a nonsignificant result proof of no effect.
5. Report the estimate in meaningful units, an uncertainty interval, sample and assignment-unit counts, practical relevance, limitations and a reproducible route to the result. A mathematically computed interval is conditional on its design and assumptions, not a guarantee those assumptions hold.

## Evidence

- Institute of Education Sciences, [cluster randomized trials](https://ies.ed.gov/ncer/2025/01/20142000-pdf): assignment and clustering affect uncertainty; its education context is an example, not a universal prescription.
- Institute of Education Sciences, [group design standards](https://ies.ed.gov/ncee/wwc/Docs/referenceresources/wwc_standards_handbook_v4.pdf): attrition, assignment and missing data affect validity; standards are specific to that review program.
- NIST, [statistical verification and validation](https://www.nist.gov/publications/b-c-statistics-verification-and-validation-v-v-simulations-high-consequence-engineering): experimental design and uncertainty are distinct evidence needs in its engineering context.

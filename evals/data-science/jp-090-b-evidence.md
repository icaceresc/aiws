# JP-090-B admission and evidence

## Decision and ownership

Improve the existing data engineering, analysis and presentation owners; evolve Model Development into Data Science instead of creating a competing predictive skill. Direct unaided execution is adequate for one-off simple tasks but does not preserve recurring specialist decisions; building separate inference, chart-accessibility or stream-reliability Skills would duplicate these owners. Data Science owns inferential/causal design, experimentation and prediction; Data Analysis owns descriptive questions, metric contracts and BI; Data Engineering owns supply and pipeline reliability; Data Dictionary owns reconstruction of unfamiliar source semantics. Presentation Design owns decks, not the underlying analytical claim. The Human-approved mission authorizes this candidate, not stable adoption.

## Source and external-capability review

The Dataflow provider documentation cited in ingestion limits exactly-once to its boundary and warns about lateness and side effects; its implementation is an example, not a cross-platform guarantee. IES's cluster-trial and group-design sources, and NIST's engineering uncertainty source, support distinguishing assignment, missingness, design and uncertainty; their context-specific standards are not universal rules. W3C's complex-image guidance supports meaningful equivalent information on the web; target deck and BI application support requires separate verification. All source links are in the owning references.

External reuse considered: Anthropic's [analyze skill](https://github.com/anthropics/knowledge-work-plugins/blob/main/data/skills/analyze/SKILL.md) covers descriptive analysis and overlaps the existing owner; its [repository](https://github.com/anthropics/knowledge-work-plugins) identifies Apache-2.0 and targets Cowork. Its connector and runtime behavior, full dependencies, network destinations and effective permissions were not audited, nor was a pinned revision or runtime compatibility established. Defer external installation, execution and code reuse; this is a source inspection, not a safety certification. No new dependency was added.

## Practical demonstration and limits

The fixed protocol precedes candidate edits. Author walkthrough, not an independent behavioral run: a cluster-assigned intervention with incomplete follow-up now directs the reader to define assignment units and estimand, account for dependence, inspect attrition and report conditional uncertainty; 0.8.3's `model-development` entry point focuses on predictive/ML work and has no explicit inferential or cluster-experiment routing. This demonstrates the new guidance's intended decision coverage, not that an agent will follow it. The ingestion and accessibility additions clarify boundary conditions but are not claimed to establish measurable improvement. Existing 0.8.3 model gates and references were retained; file comparison and structural checks cannot prove semantic preservation.

Four local deterministic validators passed after migration; these check structure, links and fixtures, not real agent decisions or application rendering. No fresh independent matching agent sessions, held-out case, measured behavioral comparison, deck render or target runtime discovery was performed. The existing Data Engineering historical results remain in its eval README and cannot be treated as evidence for this candidate. Recommend conditional candidate review only; independent behavioral assessment and integration verification remain necessary.

## Integration handoff

`skills/model-development` and `evals/model-development` moved to `data-science`; update manifests, build and installer ownership, all other references, runtime routing and supported upgrade/compatibility paths in their assigned owners. The moved traceability document retains the historical legacy source path. No live installation or stable release was touched.

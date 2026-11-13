# Experimentation and Evidence

## Guided work and methodological gates

During exploration or high uncertainty, advance through the smallest logical unit useful to Human understanding, execution, review, interpretation, and defense. This is often one notebook cell or block, but coherence—not a fixed cell count—sets the size.

The next unresolved material methodological gate is the hard boundary. A Job Packet must end before a known unresolved gate; stop conditions guard unforeseen problems and do not substitute for proper bounding. Common gates include problem/target/population/observation unit/horizon, historical label-availability or cohort-eligibility rules when they shape the training population, validation/split, baseline definition when material, and later feature or model experiments as appropriate. These are examples, not mandatory plan phases.

Human adoption of a material methodological choice cannot be replaced by Worker confidence. As uncertainty falls and the pipeline becomes agreed or mechanical, increase Worker autonomy proportionally to risk, uncertainty, reversibility, and learning needs.

## Throughput and stopping

Use this decision loop:

```text
concrete question → minimum reliable evidence → useful representation
→ interpretation → decision/gate → next question
```

Make rigor proportional to the impact of being wrong, and spend time on an exception in proportion to its ability to change the decision. Once evidence is sufficient for the current gate, decide and move; do not add metrics, plots, features, infrastructure, or analysis because they might be interesting. New contradictory evidence reopens the relevant gate. Speed never justifies violating leakage controls, validation design, or data and software contracts.

For experiments, change one material dimension at a time, compare with the baseline, interpret, and decide. Preserve negative results when they prevent repetition, without introducing tracking bureaucracy.

## Human-first notebooks

A Human-facing notebook is an executable analytical interface, not agent memory, a debugging log, or an exhaustive audit journal. Prefer visible blocks shaped as:

```text
question → bounded code → useful figure/output → brief interpretation
```

Keep blocks coherent, tables and figures compact, and integrity checks silent or briefly summarized when they are not part of the analytical argument. Define technical terms when the reader needs them to interpret a result; when the Human is learning, prefer plain-language names, illustrate a new unit or denominator with one concrete example, and do not reuse a short identifier that already means something else. Do not expose giant intermediate outputs, lengthy Markdown defenses, closed-decision history, or debugging chronology. Do not silently generate a complete exploratory notebook and ask the Human to audit crossed gates afterward unless the task is explicitly mechanical or reconstructive. Reproducibility can live in code, configuration, manifests, tests, and provenance without dumping reconstruction history into the notebook.

An optional `*.analysis.md`-style companion may preserve reconstructive detail—such as methodological decisions, an evidence map, material data-quality findings, caveats, or code references—only when that detail has real value and would otherwise overload the notebook. Keep it beside the analytical artifact or in the repository-defined location; do not turn generic project control into storage. It is not a plan, backlog, context duplicate, chat history, or chronological diary. Reference authoritative owners rather than copying them. Do not create a companion by default.

## Reproducibility and traceability

Prefer existing repository or environment mechanisms. Preserve enough evidence to reconstruct code, data or snapshot/version when possible, parameters and configuration, validation design, results, material decisions, and differences from baseline. Record how and when material external data was obtained because version control does not capture remote data state.

Tracking systems are optional. Adopt one only when its demonstrated traceability value justifies its cost. Stabilize repeated work into a pipeline after experimentation is sufficiently understood; avoid premature abstraction, then make reruns controlled and comparisons reproducible.

Keep this chain reconstructible:

```text
source → transformation → dataset → figure/output → claim
```

## Proportional verification

Verify what changed plus the minimum dependency closure needed to support the claim. A full notebook or pipeline rerun is not automatic when frozen artifacts, fingerprints, manifests, or equivalent evidence already prove unaffected state. Expand verification when the narrower closure cannot substantiate the claim or when the acceptance criteria require a full rerun.

## Defensibility

For every material methodological decision, preserve enough evidence to answer:

- what was decided;
- which alternatives mattered;
- what evidence supported the choice;
- which assumptions remain; and
- how the choice affects validity.

Place each explanation with the appropriate owner instead of duplicating it across notebook, code, configuration, tracking, and project artifacts. A result that cannot be explained cannot be adopted.

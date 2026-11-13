# Semantic Contract

## Product shape and ownership

Start with a README index and one page per actual object. The README may also serve as the interpretive guide. A derived global map, separate guide, dedicated relationship views and richer formal profiles are optional when the size, evidence or consumers justify them. The object page owns its semantics and physical detail. Preserve existing consumer contracts and avoid duplicating curated knowledge. Do not reorganize physical paths merely to improve a taxonomy.

When a global map is justified, derive it from the canonical pages rather than making it a second source of truth. Group it by data role when that helps navigation, and show which objects exist, what they do, their time behavior and row grain, and where to navigate next. When interpretation guidance is justified, the README or a separate guide explains the applicable standard, uncertainty, identifiers and code meanings, relationship notation, and the distinction between source semantics and analytical candidates.

Keep one owner per piece of knowledge: the object page owns its semantic profile, its technical structure owns technical metadata and field descriptions, the relationship view owns published relations when one exists, and the guide owns interpretation rules. Avoid parallel legacy business-rule sections and redundant cheatsheets. Preserve unique existing knowledge before removing duplication.

Each page identifies purpose, fields and available technical metadata, grain, time and update pattern, owner, relationships, actual lineage, evidence and curation state. Record unavailable information as unknown; do not claim an absent relationship when it has not been investigated. Lineage describes existing inputs, transformations and outputs, with evidence and any known grain change. It is distinct from a row-level join. A source database is not automatically persisted Bronze. Label a source object as Bronze only if evidence establishes that it is an actual persisted Bronze object; do not create empty or unevidenced layers.

The following richer contract applies when a formal semantic profile is useful or an existing consumer requires it. Its controlled vocabularies are not mandatory for every small dictionary.

## Canonical object page

A formal object page identifies the object and relevant extraction context, then contains:

- a **Semantic Profile**;
- **Technical Structure (SSOT)**: at least field name, data type, primary-key indicator, and description; and
- a **Relationship View**.

The semantic profile has separate axes. Do not collapse them into one taxonomy.

### Functional description

In two or three sentences, explain the business reality represented, primary use, and a material limitation when one exists. It must be understandable without reading every physical field and must not become a miniature system manual.

### Data role

Use one of these values:

- `Entidad`: a persistent, identifiable business object.
- `Referencia`: a domain, code, classification, or lookup; a small row count alone is not proof.
- `Evento / Transacción`: an occurrence at a time or period.
- `Asociación`: an object whose principal purpose is to materialize a relation; several foreign keys alone are not proof.
- `Control / Configuración`: parameters, technical process control, or operational configuration.
- `Derivado / Resumen`: a calculated, consolidated, or aggregated representation with a new grain; a same-grain copy or snapshot is not automatically derived.
- `No determinado`: the evidence cannot support responsible classification.

### Temporal pattern

Use one of `Estado actual`, `Eventos acumulativos`, `Snapshot periódico`, `Snapshot acumulativo`, `Histórico versionado`, `Mixto`, or `No determinado`.

`Estado actual` represents the present condition. `Eventos acumulativos` appends each occurrence. `Snapshot periódico` records a state at each period. `Snapshot acumulativo` updates one row through lifecycle milestones. `Histórico versionado` retains explicit versions. Use `Mixto` only when more than one behavior is genuinely necessary, never as a substitute for investigation.

### Analytical candidate

This asks which analytical pattern the current source grain can map to directly, not what the final model must be. Use `Dimension Candidate`, `Transaction Fact Candidate`, `Periodic Snapshot Fact Candidate`, `Accumulating Snapshot Fact Candidate`, `Bridge Candidate`, `Aggregate Fact Candidate`, `Factless Fact Candidate`, `No Direct Analytic Mapping`, or `Unknown`.

Multiple candidate labels are permitted only when the same current grain supports them. `Unknown` and `No Direct Analytic Mapping` must each appear alone and never with a candidate. Do not choose a candidate requiring material grain changes, invented events, aggregation, reconstructed history, or substantial transformation. Temporal or role consistency is a review signal; return to evidence instead of mechanically correcting a mismatch.

### Row grain

State “Una fila representa …” when the evidence supports it. Derive it from unique constraints, documented identity, field names and use, relationships, observed reads or writes, and domain evidence. Otherwise state “No determinado con la evidencia disponible.” Grain is first class because it constrains joins, cardinality, and analytical candidates.

### Documentation state

Keep editorial confidence separate from semantics. A new page begins `Pendiente`; a pre-existing `Curado` value is preserved. Technical refreshes never promote `Pendiente` to `Curado`. Curated means editorially accepted at object level, not that the data is correct, complete, important, or assigned a particular role.

## Technical details and coded domains

Technical structure is the source for the physical facts and human-enriched field descriptions. Include extra metadata only when it adds value; do not emit an indiscriminate catalog dump.

For known coded values, present readable identifier-to-meaning pairs in the field description or an explicit reference. A formal reference object remains the semantic source; do not copy large catalogs repeatedly just for convenience.

# Evidence and Relationships

## Evidence discipline

Trace every classification and published relation to evidence. Useful sources include technical metadata, constraints, real queries, embedded data-access logic, read/write behavior, existing documentation, curated domain knowledge, and observed behavior.

Label a claim as a verified fact, inference, assumption, or recommendation. Internal confidence levels may help reconnaissance, but weak evidence must result in `No determinado` or `Unknown`, not coverage theater.

Names that match, a copied value, co-occurrence in a query, matching dates, or a transitive path do not by themselves establish identity or a join. Automated evidence must prove the property being published.

## Lineage evidence

Assess evidence for each input-to-output edge and transformation separately. A specific implemented transformation or ingestion configuration supported by an execution record is stronger evidence of an observed run than a design-only specification; each source supports only what it actually shows. Curated documentation can establish an intended flow but needs corroboration to assert execution. Conflicting, stale or incomplete evidence leaves the relevant claim unknown; do not assign a numeric confidence without a justified method. A declared layer name or convention is metadata about a label, not independent proof of the object's actual role or an ingestion edge. Preserve both declaration and uncertainty where they differ.

## Relationship taxonomy

Publish only useful, defensible connections:

- `ENTITY_KEY`: identifies instances of a concrete entity or process across objects.
- `REFERENCE`: points from an entity or event to a catalog or reference object.
- `CONTEXT`: demonstrates shared operating context without identifying a related row.
- `VALUE_PROPAGATION`: a copied, calculated, or propagated value. Do not render it as a relationship view by default.

For relationship evidence, use this canonical vocabulary:

- `CURATED`: a relation added by a human with valid domain knowledge.
- `SQL_JOIN`: an explicit, correctly reconstructed join predicate.
- `READ_THEN_INSERT`: a key read from one object and written into another.
- `SHARED_GENERATION`: the same generated identifier assigned to both objects without reassignment.
- a real declared constraint, when one exists.

Do not invent additional relationship evidence-source categories beyond this list unless the source protocol requires one. This vocabulary governs relationship evidence, not lineage evidence. For lineage, cite the actual supporting source and location, such as an ingestion specification, transformation SQL, execution record or curated documentation; assess whether it establishes the specific input, output and transformation. A lineage edge does not establish a row-level join.

Apply these hard rules:

1. Never combine predicates from separate evidence instances to manufacture a composite join.
2. Never publish transitivity as a direct relation.
3. Never convert value propagation into `ENTITY_KEY`.
4. Never state cardinality without evidence.
5. Never remove valid curated relations merely because automated evidence is absent.
6. If curated content references a mechanically nonexistent field, report `INVALID_CURATED`, omit it from rendering, and request correction; do not preserve it silently.

## Relationship view

Use a readable visual distinction between identity, reference, and shared context. A Mermaid flowchart is a suitable rendering when supported: use a solid identity edge, a directed `ref` edge for references, and a dotted `contexto` edge for context. Display cardinality only when demonstrated; its absence means it has not been demonstrated, not that the dictionary is defective.

```mermaid
flowchart LR
    OP["OPERACION"]
    CUO["CUOTA"]
    GAR["GARANTIA"]
    SOL["SOLICITUD"]

    OP ---|"operation_id = operation_id"| CUO
    OP -->|"N:1 · ref · guarantee_id = guarantee_id"| GAR
    OP -.->|"contexto · branch_id = branch_id"| SOL
```

An automated renderer may use an invisible deterministic provenance marker for generated edges. If the marker no longer matches an edited edge, treat the edge as curated; a manually edited automatic edge therefore takes human ownership. Do not expose implementation provenance in reader-facing labels. A weaker automatic context edge may be hidden when a stronger edge already makes it unhelpful, but never silently suppress curated content.

## Ownership precedence

Valid human curation has highest ownership priority. Demonstrated automatic evidence may complete or corroborate it; permitted automatic inference requires sufficient evidence; no evidence produces explicit uncertainty. Human ownership does not make a mechanically impossible claim valid—surface the contradiction for correction.

## Common failures to prevent

Do not mix semantic axes, preserve obsolete duplicate content after its unique knowledge has been audited, assign a semantic classification merely because a downstream consumer treats it as a convenient label, use lineage as a join, invent cardinality, treat uncertainty as failure, confuse source semantics with the target analytical model, create needless ownership sidecars, reorganize paths without comprehension value, or publish before understanding affected consumers.

---
name: data-dictionary
description: Create, reconstruct, audit, or evolve an evidence-backed data dictionary of source and existing transformed data objects, explaining grain, time, relationships, lineage, and uncertainty; not for designing pipelines, metrics, or target models.
---

# Data Dictionary

Use for an unfamiliar or evolving data source or its existing ingested and transformed objects when people need a navigable, evidence-backed explanation. It owns documentation of existing data, not pipeline design, final analytical modeling, metric definitions, or governance of the whole enterprise.

## Activation

Use for a new or existing dictionary, from one object to a multi-layer estate. For a one-off explanation without a durable dictionary, respond directly at the requested scope.

## Inputs and boundaries

Agree the object universe, evidence and permitted inspection, consumers, restricted information and output boundaries. Inspect the existing documentation before altering it. Distinguish facts, inferences, assumptions and recommendations; cite evidence at claim level, with source and enough location or extraction context to revisit it. Record missing evidence as unknown. Names alone do not establish semantics, grain, ownership, layer classification, lineage, joins or cardinality. Preserve valid human curation; surface mechanically invalid curation for correction rather than silently rendering or deleting it.

## Workflow

1. Inventory the actual in-scope objects and technical metadata. Record coverage gaps and evidence dates or versions when relevant.
2. Build a Markdown `README.md` index linking to one page per object. The README can also own interpretation guidance. Use existing paths and contracts when consumers depend on them; add files or diagrams only when they serve a real need.
3. On each page describe its purpose and fields, grain, time behavior and update pattern, owner, evidence, uncertainty, curation state, and relationships, or explicitly mark each unavailable item unknown. Link related pages when justified. Use the [semantic contract](references/semantic-contract.md) for richer profiles and vocabulary when useful, without requiring an analytical taxonomy for a small dictionary.
4. Describe existing source, ingestion and transformations and their actual input/output objects, evidence and known grain changes. Label Bronze, Silver or Gold only when the layer exists and independent evidence establishes its role; a schema or object name alone is insufficient. A source database is not automatically persisted Bronze. Never create empty layers. Publish a lineage edge only when evidence establishes its actual input and output; otherwise record it as unknown. Lineage is not proof of a row join; apply [evidence and relationship rules](references/evidence-and-relationships.md).
5. Check scope, facts and uncertainty, navigation, human curation, and applicable consumers. When automation, publication or distribution is in scope apply [automation and validation](references/automation-and-validation.md), including its preservation and downstream safeguards. Human review is necessary for domain acceptance; automated checks alone do not establish comprehension.

## Salidas

The default durable product is a README index and one Markdown page per in-scope object. Each page owns its object's meaning and technical detail; the index is navigation and may serve as the guide. Add a global map, formal semantic profiles, separate guide, relationship views, or layer-specific structure only when scale, evidence or consumers warrant them. Preserve existing consumer contracts and unique curated knowledge.

## Gates y Definition of Done

The agreed universe and evidence gaps are explicit; object pages and links work; supported facts, uncertainty, grain, time, relations and actual lineage are clear; curation is preserved; applicable automation and consumers are verified; and a domain-informed human reviews representative objects before domain acceptance. Use the DEV/PUBLIC topology when publication needs it or it already exists; do not impose separate stages on every simple dictionary. When applicable, retain its distinct human review, downstream compatibility and sanitization gates. Report missing evidence or unavailable human review as limitations rather than claiming completion.

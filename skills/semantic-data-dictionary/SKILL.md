---
name: semantic-data-dictionary
description: Create, reconstruct, audit, or evolve a semantic data dictionary for an unfamiliar or legacy data source when people or agents need an evidence-backed, navigable explanation of objects, row grain, time behavior, relationships, and uncertainty before analysis, migration, or modeling.
---

# Semantic Data Dictionary

Build a defensible map of a source data system. A useful dictionary explains the source; it is not merely a column catalog, a target analytical design, or a complete enterprise ontology.

## Cuándo se activa

Use this Skill when knowledge of a relevant data source is dispersed, when current documentation lists technical fields without explaining the objects, or when a shared semantic layer is needed before analysis, migration, or modeling. It also applies to audits and incremental evolution of an existing semantic dictionary.

Do not use it to design a final analytical model, select processing layers, replace enterprise data governance, or document processes unrelated to the source data.

## Entradas y límites

Establish the boundary before interpreting anything: included data sources and objects, available read-only evidence, permitted inspection methods, existing documentation and curated knowledge, known consumers, and any information that must remain restricted.

Treat technical metadata, queries, code, documentation, observed behavior, and expert curation as possible evidence, not interchangeable proof. Record facts, inferences, assumptions, and recommendations distinctly. Do not invent semantics, grain, joins, cardinality, or a target analytical design to fill gaps.

Preserve valid human curation and detect mechanically invalid curation for review. When evidence is insufficient, publish `No determinado` or `Unknown` as appropriate rather than a fabricated answer.

## Workflow

1. Define boundaries and inventory the exact universe: objects, types, technical metadata, constraints, descriptions, and extraction context.
2. Inspect the documentary baseline before changing it. Identify existing pages, descriptions, relationships, embedded code meanings, duplicated guidance, and downstream consumers.
3. Profile every in-scope object using the distinct semantic axes: functional description, data role, temporal pattern, analytical candidate, row grain, and documentation state. Use the canonical vocabulary and rules in [the semantic contract](references/semantic-contract.md).
4. Reconstruct only evidence-backed relationships. Classify their strength and keep value propagation separate from a usable join; apply [the evidence and relationship rules](references/evidence-and-relationships.md).
5. Produce a candidate with a navigable global map, canonical object pages, one interpretive guide, and explicit relationship views. Keep each item of durable knowledge with one owner.
6. Run semantic coherence, preservation, navigation, automation, consumer-compatibility, and human-comprehension gates. Apply [the automation and validation reference](references/automation-and-validation.md) when generation or regeneration is in scope.
7. Move the candidate through this Skill's own DEV → human review → downstream compatibility/sanitization → PUBLIC gate (see [automation and validation](references/automation-and-validation.md)), then hand it to the applicable project change-control and deployment owners for generic version-control and release mechanics. This Skill owns the domain-specific publication gates; it does not replace those cross-cutting mechanics.

## Salidas

Produce, at a minimum:

- a derived global map that helps a reader choose the next object to inspect;
- one canonical page per in-scope object, with semantic profile, technical structure, and relationship view;
- one authoritative guide for interpreting the dictionary; and
- evidence-backed relationships, explicit uncertainty, and preserved curated knowledge.

The global map is a regenerable navigation view. Object pages are the source for object semantics and technical detail; the guide is the source for interpretation rules. Avoid redundant parallel explanations.

## Gates y Definition of Done

Do not declare the dictionary complete until the agreed universe is covered; every object has the required profile, technical structure, and relationship treatment; uncertainty is honest; links are usable; curation survives relevant automation; and relevant consumers and restricted-output boundaries have been checked.

A domain-informed reviewer must be able to understand representative objects, their row grain, temporal behavior, possible analytical mapping, and defensible connections. A passing automated check is evidence, not a substitute for that review. Detailed criteria and anti-patterns are in [automation and validation](references/automation-and-validation.md).

# Automation and Validation

## Safe automation boundaries

Keep editable dictionary knowledge distinct from derived navigation. A page generator refreshes only technical material it owns and preserves the semantic profile, documentation state, manual descriptions, coded-domain meanings, and relationship view. For a new page, create the canonical structure with `Pendiente` status and unknown semantics; never invent a functional description.

A global-map generator must be deterministic, idempotent, and safe for internal links. A relationship generator needs a no-write preview, repeatable apply behavior, durable curated content, invalid-curated detection, and invisible provenance when it creates edges.

## Cosmetic metadata as a downstream contract

Metadata, headings, or structure that looks cosmetic to a human reviewer may be a functional contract for a downstream consumer that parses it. Do not rename, remove, or restructure such elements casually. When a change to structure or metadata is material, inspect the actual consumers before making it, and confirm that semantic cleanup does not silently break downstream compatibility. This is distinct from editorial cleanup of genuinely redundant content once its unique knowledge has been audited away.

## Publication lifecycle ownership (DEV and PUBLIC)

This Skill owns the domain-specific publication lifecycle of a semantic data dictionary. DEV and PUBLIC are distinct semantic and publication gates, not the same state under two names.

The specialist topology, where it exists:

```text
DEV candidate
  → Human review
    → downstream compatibility and sanitization gate
      → PUBLIC
```

Apply the following rules within that topology:

- a PUBLIC artifact must be intentionally sanitized before distribution; internal-only references, project state, secrets, and scratch content must not reach it;
- downstream consumers must be checked against the real candidate before publication, not assumed compatible;
- a passing automated or structural check is evidence for the DEV gate; it does not by itself authorize crossing the downstream compatibility/sanitization gate into PUBLIC;
- apparently cosmetic metadata, headings, or structure may be a functional contract for a downstream consumer (see above); changing it before publication is a downstream-compatibility concern, not a purely editorial one.

This lifecycle is a specialist methodology constraint, not a mandatory phase sequence imposed on every mission. Generic version-control mechanics, environment-promotion mechanics, and deployment/change-control authorization remain owned by the applicable development and change-control owners; this Skill does not duplicate or replace them.

## Durability after finalization

Do not consider preservation proven merely because it works while the candidate still points to its earlier baseline. Test explicitly in a temporary copy, after finalizing the candidate, in this order:

1. Run the generators.
2. Add a manual curation.
3. Run the generators again.
4. Confirm that the manual curation survives.
5. Edit an `AUTO` edge.
6. Confirm that the edited edge takes human ownership.
7. Run the generators a second time after that edit.
8. Confirm that this final run produces `0 diff`.

PASS requires every preservation and ownership check above to succeed and the final regeneration to have `0 diff`. FAIL if any manual curation is lost, an edited automatic edge remains automatic, or the final regeneration changes the result. This proves that the generators do not accidentally depend on the earlier baseline.

## Domain workflow and gates

1. Define scope, readable evidence, permitted inspection, consumers, restricted information, and output boundaries.
2. Inventory the exact object universe and technical facts.
3. Audit existing documentation before removing or transforming anything.
4. Reconstruct semantic profiles and relationships from evidence, preserving uncertainty.
5. Build the candidate: README index and object pages; add a global map, separate guide or dedicated relationship views when warranted by the scope or a consumer contract.
6. Check vocabulary validity, exclusivity of analytical unknowns, plausible role/temporal/profile/grain coherence, and representative contradictions.
7. Prove automation durability when automation is used.
8. Have a domain-informed reviewer inspect representative objects and the index, including applicable roles, temporal patterns and unknowns. The question is whether each can be understood quickly and defensibly.
9. Before adoption or distribution, check relevant consumers, the real target output, restricted-output sanitization when distributing, and recoverability. Use the DEV/PUBLIC topology when publication needs it or it already exists; apply its distinct human review, downstream compatibility and sanitization gates then. It is not mandatory for every simple dictionary. Follow the applicable project owners for generic version-control and distribution mechanics.

## Validation matrix

Verify all applicable items:

- **Coverage:** defined universe; all object pages; valid vocabularies where formal profiles are used; explicit unknowns.
- **Preservation:** manual descriptions, identifier meanings, documentation state, and valid curated relations survive; invalid curation is detected.
- **Relationships:** no lineage-as-join, transitive edges, invented composite joins, or invented cardinality; context is distinct; automatic provenance stays reader-invisible.
- **Automation:** deterministic build; idempotent global map; no-write relationship preview; repeat apply has no changes; post-finalization durability proved.
- **Navigation:** index works as a map; internal links work; interpretation guidance is available when needed; pages remain readable without external context.
- **Distribution boundary:** scope isolation, sanitized external output, consumer compatibility, and recoverability are demonstrated where distribution is in scope.
- **Human review:** a domain-informed person approves comprehension rather than relying only on tests.

## Definition of Done

The dictionary is done when the agreed universe is covered; every object has appropriate semantic and technical detail and relationship treatment; uncertainty is honest; the map supports navigation; the README or a separate guide explains interpretation as needed; automation preserves curation and is repeatable when present; relevant consumers remain compatible; prior state is recoverable; any real target output has been verified; a human reviewer approves it; and the mission closes. Future ideas do not block completion.

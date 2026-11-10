# Dimensional modeling and history

Consult when designing or changing fact and dimension tables, choosing keys, or deciding how attribute history is stored and joined.

## Scope and governing rule

This reference owns the structure that supplies data (grain, keys, history); defining business metrics, filter semantics and interpretation belongs to the Data Analysis Skill, and reconstructing the meaning of unknown source columns belongs to the Semantic Data Dictionary Skill.

Business history requirements determine the strategy. Overwrite (Type 1) for current values or error correction; version (Type 2) when reports need the attribute as of the fact. Establish the requirement per attribute; do not default to either type. Without evidence, state the assumption and reversal cost: overwritten history cannot be rebuilt unless retained upstream.

A dimensional model is itself optional; a small pipeline may need only one clean table at a declared grain.

## Grain, facts and dimensions

Declare what one row represents ("one row per order line", "one row per account per day") before choosing dimensions or facts. Every dimension and measure must fit that grain. Keep one grain per fact table: mixing header and line amounts, or daily and monthly rows, causes double-counting. Prefer atomic grain; derive summaries from detail.

Facts are the measurements of a process event; dimensions are the context used to filter and group them. Verify the grain with a uniqueness check on its defining columns, and reconcile row counts before and after every join.

## Keys and conformed dimensions

- **Natural (business) key:** assigned by the source; it can be reused, reformatted, or collide across sources. Verify uniqueness and stability per source.
- **Durable key:** one warehouse-assigned identifier per real-world entity, unchanged when source keys or attributes change.
- **Surrogate key:** meaningless warehouse-assigned primary key of a dimension row, one per version when history is kept.

Add surrogate and durable keys when the dimension keeps versions, integrates several sources, or has an unstable natural key; a stable single-source natural key can serve a small current-only dimension.

A conformed dimension is defined once and shared by several fact tables with the same column names and value domains, so results from different processes line up. Conform when two processes must be compared on one attribute; verify value domains, not column names.

## Date dimension and calendars

Use a date dimension when consumers group by attributes that are looked up, not computed: fiscal periods, business days, holidays. Obtain fiscal and holiday calendars from their owner; when several coexist, key them by calendar and date. When a fact has several dates (ordered, shipped, paid), reference the same dimension once per role through separately named views. For multiple time zones, carry both the universal and the local date on the fact, and state which one defines "day" in the grain.

## Fact table types

| Type | Selecting question | Rows and failure mode |
|---|---|---|
| Transaction | What happened, event by event? | One per event; periods without events are absent, not zero |
| Periodic snapshot | What was the level or status each period? | One per entity per period, even without activity; skipped periods need backfill |
| Accumulating snapshot | How far has each instance of a milestone process advanced? | One per instance, updated as milestones occur; unsuitable for unpredictable steps |
| Factless | Did this combination occur, or what was eligible but did not happen? | Keys only; coverage minus activity gives non-events, so coverage must be complete |

## Additivity and aggregates

- **Additive** measures sum across every dimension (quantity, amount).
- **Semi-additive** measures sum across some dimensions only: balances add across accounts, not across time.
- **Non-additive** measures (ratios, percentages) never sum; store their additive components and compute the ratio after aggregating.

Aggregates trade detail for speed. Build one only for a measured need (see [storage and performance](storage-and-performance.md)), derive it from the atomic table, keep that table, and reconcile totals after each load. The loss is real: dropped dimensions can no longer filter, distinct counts and ratios cannot be re-aggregated, and overwriting a grouping attribute forces a recompute.

## Slowly changing dimension types

Conventions diverge. This file uses the Kimball Group numbering, where Type 4 is a mini-dimension. Many other sources use "Type 4" for a current table plus a separate history table. When communicating, describe the behavior ("new row per change with a validity interval") and name the convention; never rely on the bare number.

| Type | Behavior | Choose when |
|---|---|---|
| 0 | Keep the original value | The attribute means "original" (first signup channel) |
| 1 | Overwrite; no history | Only current values matter, or an error is fixed |
| 2 | New row per change, with validity interval | Facts must show the value in effect at the time |
| 3 | Extra column holding the prior value | One alternate view is needed (old and new territory) |
| 4 | Fast-changing attributes split into a mini-dimension; facts carry both keys | Versioning them in place would bloat a large dimension |
| 5 | Type 4 plus an overwritten pointer from base row to current mini-dimension row | The current profile is needed without going through facts |
| 6 | Type 2 rows that also carry overwritten current-value columns | As-was and as-is values of one attribute are both needed |
| 7 | Facts carry surrogate and durable keys; history and current views of one dimension | Whole-row as-was and as-is reporting are both required |

Types 3 to 7 add load logic and consumer confusion; adopt one only for a stated requirement.

## Type 2 mechanics

- **Keys.** A new surrogate key per version; the durable key stays constant. Facts store the surrogate key of the version in effect at the event.
- **Interval.** State one convention and apply it everywhere. This file uses half-open `[valid_from, valid_to)`: each version's `valid_to` equals its successor's `valid_from`, so adjacent versions meet without gap or overlap at any time precision; closed intervals ("ends the day before") break when dates become timestamps. Implementations differ on the open end (null or a far-future sentinel); pick one and make every comparison handle it. Prefer the source's effective time; if only load time exists, label the history "as observed".
- **Current marker.** At most one current version per durable key; set the flag and the open end in the same statement.
- **Deletes.** Decide what a source delete does: close the last version with no successor, so the entity has no current row and a later reinstatement opens a new version after a legitimate gap, or keep a current row flagged inactive.
- **Out-of-order changes.** A change effective inside an existing version must split it: close that version at the change time and end the new one at the next version's start. Appending it as the newest version corrupts history. Re-point facts in the affected window.
- **Corrections versus changes.** A wrong value is fixed by overwriting the affected versions; a genuine change adds a version. When an overwrite-only attribute must show its corrected value in all history, update every version of the durable key. Sources rarely distinguish them; get the rule from the business. Keeping what was reported before a fix needs a second, recorded-at time axis; add it only when audit requires it.
- **Checks after every load.** Per durable key: at most one current row, and exactly one while the entity exists; `valid_from < valid_to` on closed versions; no two intervals overlap; each closed `valid_to` equals the next `valid_from`, except across a recorded delete. Every fact key resolves, with its event time inside that version's interval.

dbt snapshots are one implementation example: each run compares the source's current state with the stored one and maintains validity columns. So values overwritten between runs are never captured, validity may reflect run time rather than change time, and the history cannot be rebuilt from the source later. When every change matters, capture change events instead (see [ingestion and change](ingestion-and-change.md)).

## Temporal joins and late arrivals

An as-of join matches the durable key and the interval containing the event time. Verify that it preserves the fact row count: more rows mean overlapping versions, fewer mean a gap or missing member.

- **Late-arriving fact.** Look up the version in effect at the event time, not the current one.
- **Late-arriving dimension member.** When the fact arrives first, insert a placeholder row carrying the natural key with "unknown" attributes, point the fact at it, and overwrite it when the context arrives. Monitor placeholders that never resolve.

## Sources

- Kimball Group, Dimensional Modeling Techniques: https://www.kimballgroup.com/data-warehouse-business-intelligence-resources/kimball-techniques/dimensional-modeling-techniques/
- Kimball Group, Grain: https://www.kimballgroup.com/data-warehouse-business-intelligence-resources/kimball-techniques/dimensional-modeling-techniques/grain/
- Kimball Group, Type 2: Add New Row: https://www.kimballgroup.com/data-warehouse-business-intelligence-resources/kimball-techniques/dimensional-modeling-techniques/type-2/
- Kimball Group, Type 4: Add Mini-Dimension: https://www.kimballgroup.com/data-warehouse-business-intelligence-resources/kimball-techniques/dimensional-modeling-techniques/type-4-mini-dimension/
- Kimball Group, Late Arriving Dimensions: https://www.kimballgroup.com/data-warehouse-business-intelligence-resources/kimball-techniques/dimensional-modeling-techniques/late-arriving-dimension/
- Kimball Group, Late Arriving Facts: https://www.kimballgroup.com/data-warehouse-business-intelligence-resources/kimball-techniques/dimensional-modeling-techniques/late-arriving-fact/
- dbt Labs, Add snapshots to your DAG: https://docs.getdbt.com/docs/build/snapshots

---
name: data-engineering
description: Design, build, maintain, and verify reliable data pipelines and supply structures, covering ingestion and change capture, incremental and replay-safe loads, dimensional models and history, storage and performance, orchestration, data quality, and recovery. Use for moving, transforming, modeling, or operating data and for diagnosing pipeline failures; not for metric definitions and dashboards, predictive-model development, or reconstructing the meaning of an unknown source system.
---

# Data Engineering

Deliver correct, timely, recoverable data with the required history at a reasonable cost. Choose the simplest reliable data architecture that meets the requirements; make it correct, recoverable, and observable before making it complex.

## Ownership and routing

This is a specialist methodology overlay. Inherit Human gates, mission control, bounded delegation, autonomy, general repository engineering, and global acceptance from the canonical **AI Work System Orchestrator**. This Skill owns ingestion, movement, and transformation of data; logical and physical supply structures; incrementality, change capture, streaming, and re-execution; dimensional modeling and history; orchestration, quality, reliability, and operation of pipelines; schema evolution, observability, and recovery.

When another specialist applies, hand off; do not become a second owner:

- **Data Analysis** owns metric definitions, filter semantics, interpretation, and visual products. Supply the grain, keys, and history its metrics need; do not define the metric.
- **Model Development** owns targets, validation design, leakage, and experiments. Build feature or scoring pipelines to its point-in-time requirements.
- **Semantic Data Dictionary** owns reconstructing what an unfamiliar source means. When source meaning is unknown and material, route there before modeling on a guess.

Remain stack-neutral: every engine, orchestrator, or format named in this Skill is an example, never a requirement. The existing platform, project conventions, access controls, and approved definitions take precedence.

## Workflow

Scale work to risk. Resolve a trivial, reversible change directly and verify it. Apply these steps when a choice can materially change data, history, integrity, or availability; skip steps that cannot change the outcome.

1. **Requirement before architecture.** Establish the consumer and use, required freshness, volume and growth, history requirement, tolerance for loss or duplication, and recovery expectation. A named technology is not a requirement.
2. **Inspect what exists.** Check what the source really exposes (keys, change timestamps, deletes, logs), the pipelines, scheduler, storage, and conventions already in use, and the access actually granted.
3. **Declare the data contract.** State grain, identity keys, time semantics, schema and nullability, ownership, and how a change, delete, or correction appears. Combine or publish nothing whose grain or identity is undeclared.
4. **Choose the simplest sufficient design.** Select the load pattern, model, and storage that meet the requirement. For each added component, layer, or technique, name the requirement the simpler option fails.
5. **Make it re-runnable and safely published.** A run for a given input and logical interval produces the same result when repeated, and consumers never see a partial result.
6. **Verify the data, not the exit code.** Reconcile against the source or an independent control: volume, keys, uniqueness, completeness, freshness. Exercise re-run, late or duplicate input, and failure paths when they are material.
7. **Operate and hand off.** Leave a proportional failure signal, the way to re-run, backfill, and recover, the lineage of what was built, and known limits. Changes to production data, schedules, or access follow the applicable gate.

## Minimal decision rules

- **Reuse before rebuild.** Check whether existing data meets the need before proposing an aggregate, supply table, or materialization; build only for a demonstrated gap. Reuse adequate pipelines and tools.
- **Complexity by demonstrated need.** Prefer scheduled batch, full refresh, and a single stage while they meet the requirement. Move to incremental, change capture, streaming, or more layers when a named requirement fails without them; then adopt them fully instead of refusing.
- **Verify the risks that can materially change data, history, integrity, or availability**, not everything.
- **Grain before tables; identity before merge; time semantics before incrementality.**
- **The business's history requirement selects the history strategy**, not technical preference.
- **Every load answers three questions:** what happens when it runs twice, when it fails halfway, and when records arrive late, duplicated, changed, or deleted.
- **Measure before optimizing.** No index, partition, or layer by reflex.
- **A clean exit is not correctness; a hash is not identity.** Matching hashes do not prove identical bytes or correct data; reconcile business keys and relevant amounts independently.
- **External effects need receiver cooperation.** A checkpoint or successful publication alone cannot prevent repeated HTTP calls; require receiver deduplication or disclose the limitation and reconcile or compensate.
- **Authorized access, minimum data.** Use the granted path and only the data the purpose needs; an access limit is escalated, never bypassed.

## References

Load a reference only when the task needs its decision:

- [Ingestion and change](references/ingestion-and-change.md): choosing among full, incremental, change-capture, and streaming loads; cursors, checkpoints, and watermarks; late, out-of-order, duplicate, or deleted records; backfill and replay; delivery guarantees; schema evolution and producer–consumer contracts.
- [Dimensional modeling and history](references/dimensional-modeling-and-history.md): declaring grain; designing or changing facts, dimensions, keys, calendars, or aggregates; choosing a fact-table type; deciding how history is kept and joined as of a point in time.
- [Storage and performance](references/storage-and-performance.md): choosing storage, format, or layout; indexes, partitions, clustering, and sharding; a slow, contended, or costly workload; whether a layer or materialization earns its place.
- [Pipeline reliability](references/pipeline-reliability.md): idempotence and determinism; orchestration, retries, and timeouts; safe publication; partial failure and recovery; quality, reconciliation, and freshness checks; lineage, observability, and access.

## Acceptance evidence

A suitable result states the requirement it serves and why the chosen design is the simplest sufficient one; the declared grain, keys, time semantics, and history behavior; evidence that a repeated run and a failed run leave published data consistent; a reconciliation against the source or an independent control; how the pipeline is observed, re-run, and recovered; and unresolved limits. For a trivial change, the change and its verified result are enough. Do not declare DONE because a task finished without error or because an agent reports success without evidence about the data.

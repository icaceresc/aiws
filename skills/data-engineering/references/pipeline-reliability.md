# Pipeline reliability

Consult when making pipelines re-runnable, safely published, observable, and recoverable, and when deciding what evidence makes a run or recovery DONE.

## Determinism and idempotence

A reliable pipeline produces the same published state for the same logical input. That requires deterministic logic and idempotent effects.

**Determinism.** Treat the transformation as a pure function: its output depends only on declared inputs and a logical time or partition, not on wall-clock time, hidden mutable state, or whatever data is "latest". Using `now()` or unbounded "latest" queries makes re-runs and backfills unreliable. Airflow, for example, gives scheduled runs a `logical date` and a `data interval`; use them to bound source queries and name partitions when the schedule supplies suitable values, and pass the interval as an explicit parameter otherwise (manual or event-triggered runs). Bind computation to a logical interval, not to the moment it executes.

**Idempotence of processing.** A re-run must not double-count. Prefer `MERGE`/`UPSERT` on a business key, partition overwrite, or idempotent insert-overwrite over append. A keyed table can merge; an object-store partition can be replaced; a stream sink needs a keyed, idempotent write. Verify by re-running a completed interval and confirming that counts, totals, and key sets do not change.

**Idempotence of external effects.** Notifications, API calls, file drops, and downstream triggers are part of the run. A retried task must not mislead operators or duplicate charges. Give each effect an idempotency key (run and interval, or a business key) that the receiver deduplicates. An outbox recorded atomically with the data makes intended delivery recoverable, but its delivery can still repeat and needs receiver deduplication. Placing the effect after publication narrows the window but does not close it: a crash after the call and before the task records success repeats the call on retry. Where the receiver cannot deduplicate, say so and keep a reconciliation or compensation path.

## Orchestration versus transformation logic

Scheduling, dependency control, retries, and timeouts are infrastructure concerns, not business logic. The orchestrator decides *when* and *in what order* things run; the task code decides *what* the data becomes. Keep them separable, so the transformation can run and be tested without the scheduler: branching on task state inside SQL or embedding business rules in trigger logic makes failures harder to reason about.

## Dependencies, retries, timeouts and checkpoints

Declare dependencies explicitly; implicit ordering and hard-coded sleeps are failure modes. Set retries for transient failures and timeouts for tasks that can hang. A retry is safe only when the task is idempotent; otherwise it amplifies the damage.

Checkpoints record durable progress so a failure does not restart from the beginning. In batch that may be a cursor or saved high-water mark; in streaming it is a checkpoint that captures source offsets and operator state. Advance the checkpoint only after the sink commit succeeds. For cursors, checkpoints, and delivery guarantees see [ingestion and change](ingestion-and-change.md).

## Atomic writes and safe publication

Consumers must never see a partial result. Choose the simplest safe-publication strategy the platform supports:

| Strategy | Choose when | Verify |
|---|---|---|
| Staging table then swap/rename | Tables or views; readers use one name | The swap is one atomic operation; readers see the old or the new table, never a mix |
| Partition overwrite | Partitioned tables or object stores | The overwritten partition is complete before it is visible |
| Transactional commit / snapshot publish | Engines with multi-statement or snapshot semantics | The commit is durable before downstream tasks start |
| Write-audit-publish (WAP) | Validation must pass before data goes live | Audit workspace is isolated; publish step is atomic |

WAP writes to an isolated branch or staging copy, runs checks, then publishes only if they pass. Apache Iceberg documents this with an audit branch: writes go to a separate branch, validation runs against it, and the main branch is fast-forwarded only after validation succeeds. A small job can achieve the same with a staging table and a rename; adopt branching only when the platform supports it and the risk justifies the complexity.

## Partial failures, resumption, compensation and rollback

When a run fails after writing, first establish from evidence what was actually written and what consumers can currently see; do not act on what the task was expected to do. A retry is the recovery only if the write is idempotent: retrying an append from the start duplicates whatever the failed attempt already wrote. Otherwise withhold or flag the incomplete interval, then replace it as a unit: delete-and-insert in one transaction, partition overwrite, or rebuild in staging and swap. To resume midway, rely on a durable checkpoint and writes that are safe to repeat from it.

When a wrong state was already published, recompute and replace it; issue a compensating record where the sink is append-only or the effect has already left the system (a sent notification, a posted transaction); or roll back to a retained prior version where the platform keeps one. Keep prior snapshots or partitions for the recovery window and test that a restore returns the expected data.

## Quality, reconciliation, freshness and contract validations

A clean exit code is not correctness. Validate the data before and after publication.

- **Quality checks.** Assert non-null keys, uniqueness, referential integrity, accepted values, and business invariants. dbt data tests are one mechanism; any check that returns failing rows is sufficient. Run them in the pipeline, not only in development.
- **Reconciliation.** Compare the result against the source or an independent control: counts, totals by partition, key sets, distributions. A large unexplained variance is a failure even if tests passed.
- **Freshness.** Know the maximum tolerated age and check it. dbt source freshness measures how recently a source was loaded; define the SLA and alert when it is missed.
- **Contracts.** Declare schema, types, keys, and constraints. dbt model contracts enforce names and types at build time and can include platform-supported constraints. The Open Data Contract Standard expresses quality rules and SLA properties such as latency, frequency, and availability in a portable contract.

## Data lineage and traceability

Lineage answers what code produced a dataset, from what inputs, when, and with what result. Capture at least: job identity, run identifier, source and output datasets, run state, and schema. OpenLineage models this as jobs, runs, and datasets with facets for schema, source code location, quality assertions, and output statistics. A small pipeline can record the same facts in run metadata, logs, or a simple table.

## Logging, monitoring, alerting and proportional observability

Observability must match the risk. A small scheduled job needs a clear failure signal, a way to re-run, and enough logs to reproduce the error.

Log at least: run identifier, logical interval, inputs read, outputs written, counts and totals, check results, and errors with context. Alert on failure, timeout, freshness breach, and quality-check failure. Silence alerts that do not require action; noisy alerting teaches operators to ignore real failures.

## Security, authorized access and data minimization

Use only the access paths and credentials granted for the purpose. An access limit is escalated, never bypassed by copying restricted data elsewhere or widening permissions. Read and write with least privilege; do not grant broad permissions "just in case".

Secrets must never be in code, logs, or version-controlled configuration. Retrieve credentials from an approved secrets store at runtime, log only non-sensitive identifiers, and sanitize error messages before writing them to shared logs.

Select only the columns and rows the consumer needs; drop sensitive fields that are not required and avoid extra copies of restricted data.

## Operational recovery and DONE criteria

Recovery is not finished when the task succeeds. DONE means the published state is verified consistent.

Before declaring DONE, confirm the logical interval produced the expected volume, keys, and totals; quality checks and reconciliation passed; freshness meets the SLA; downstream consumers see the new state atomically; and a re-run of the same interval would produce the same result.

Two rules are explicit:

- **A hash is not identity and not proof of correctness.** Different hashes show different hashed inputs; matching hashes provide limited evidence of agreement, not proof of identical bytes. A hash does not define a business entity, is sensitive to normalization, column order, and null handling, can collide, and does not prove the source was right. Reconcile business keys and relevant amounts independently.
- **A clean exit is not success.** A task finishing without error proves only that it finished. Success requires evidence about the data.

## Sources

- Apache Airflow, Best Practices: https://airflow.apache.org/docs/apache-airflow/stable/best-practices.html
- Apache Airflow, Core Concepts: DAGs: https://airflow.apache.org/docs/apache-airflow/stable/core-concepts/dags.html
- Apache Iceberg, Branching and Tagging: https://iceberg.apache.org/docs/latest/branching/
- Bitol (Linux Foundation), Open Data Contract Standard: Data Quality: https://bitol-io.github.io/open-data-contract-standard/latest/data-quality/
- Bitol (Linux Foundation), Open Data Contract Standard: Service-Level Agreement: https://bitol-io.github.io/open-data-contract-standard/latest/service-level-agreement/
- dbt Labs, Add data tests to your DAG: https://docs.getdbt.com/docs/build/data-tests
- dbt Labs, Model contracts: https://docs.getdbt.com/docs/collaborate/govern/model-contracts
- dbt Labs, Source freshness: https://docs.getdbt.com/docs/deploy/source-freshness
- OpenLineage, Object Model: https://openlineage.io/docs/spec/object-model

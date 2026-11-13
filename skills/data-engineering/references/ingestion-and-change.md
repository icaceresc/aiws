# Ingestion and Change Capture

Consult when choosing how data moves from a source into a pipeline and how changes, time, replay, and schema drift are handled.

## Requirement before mechanism

Establish before naming a technique:

- **Latency consumed**: how stale data may be when the consumer acts.
- **Consistency**: one coherent point in time, or tables landing at different moments.
- **Source exposure**: stable key, trustworthy modification timestamp or sequence, delete markers, change-log access, volume, extraction window; verify in metadata and samples.
- **Recovery**: how far back the source can be re-read; how a failed load repeats.
- **Consumer need**: current state, intermediate states, deletes, or history.

A scheduled full or incremental batch is a legitimate final answer whenever it satisfies these. Streaming and change data capture (CDC) add always-on processes, state, log retention, and ordering concerns; adopt them only for a named requirement that batch demonstrably cannot meet.

## Cadence

| Cadence | Choose when | Verify |
|---|---|---|
| Batch | Consumers act on hourly, daily, or slower data | The run fits its window; reruns are safe |
| Micro-batch | Minutes of latency are required | No interval skipped or repeated when runs lag or overlap |
| Streaming | Seconds matter, or each event needs a reaction | Checkpoint recovery; late and duplicate events |

## Full versus incremental

Choose a **full load** when a complete, authoritative snapshot is available and extraction satisfies the window, source-load and freshness requirements; replacing the target or reconciling it against that snapshot carries deletes and corrections without a cursor. Choose **incremental** when a named requirement makes a full refresh insufficient (cost, freshness, extraction window, source load, or growth) *and* a reliable change signal exists. If neither approach meets the requirements with the available source, state the limitation and escalate. Keep a full-refresh path where feasible, and publish atomically (see [pipeline reliability](pipeline-reliability.md)).

## Change-capture mechanisms

| Mechanism | Sees | Cannot see | Verify |
|---|---|---|---|
| Snapshot diff of full extracts | Net inserts, updates, deletes | Intermediate states; when a change happened | Key stability; cost of full reads |
| Timestamp or sequence cursor query | Rows whose cursor column advanced | Hard deletes; states between polls; updates that skip the column | Who sets the column, on every write path |
| Triggers writing a change table | Every captured write, deletes included | Writes that bypass triggers on that engine | Load added to source transactions; authority to alter the source |
| Log-based CDC | Committed row changes, deletes and intermediate states included | State older than log retention (needs an initial snapshot); whatever the logging level omits | Log access and retention; before-image settings; restart behavior |

Details are source-specific: Debezium's PostgreSQL connector begins with a consistent snapshot, carries as much of the previous row as the table's replica identity allows, and notes that logical decoding does not report DDL changes.

## Cursor incrementals: silent loss

A filter such as `updated_at > :last_value` can lose data without any error:

- **Late commits behind the cursor.** A row stamped at write time but committed after the extraction ran stays below the saved cursor forever.
- **Non-monotonic or in-place timestamps.** Application clocks, skew, bulk loads with old values, or updates that skip the column.
- **Ties at the boundary.** A strict `>` skips rows sharing the last value; `>=` re-reads them.
- **Hard deletes.** A deleted row returns nothing.

Mitigate with: an overlap (lookback) window sized from measured lateness, applied through an idempotent merge on a verified key; `>=` over `>`; an upper bound the source has certainly committed; periodic reconciliation against the source (counts, key sets, partition totals) or a scheduled full refresh; soft-delete flags or key-set comparison for deletes. dbt's incremental documentation shows the same shape: a `>=` filter, a multi-day lookback, and a `unique_key` without which most adapters append regardless of duplicates. Advance the stored cursor only after the sink commit succeeds.

## Two different things called "watermark"

| Term | Is | Answers |
|---|---|---|
| Incremental high-water mark (cursor, bookmark) | Pipeline state: the last source position already loaded (timestamp, sequence, log offset) | "Where does the next extraction resume?" |
| Event-time watermark (stream processing) | A declaration flowing in the stream that event time has reached `t`, so earlier events are no longer expected | "When may this window be computed?" |
| Checkpoint | A durable, consistent snapshot of processing state and source positions | "What is restored after a failure?" |

These are not interchangeable. A high-water mark records load progress and says nothing about event-time completeness. An event-time watermark estimates completeness, can be violated by later events, and records nothing about what was loaded. Say which one is meant.

## Time semantics, lateness, duplicates

**Event time** is when something happened at its origin; **processing time** is the clock of the machine running an operation; **ingestion time** (a general term here) is when the pipeline first received the record. Choose event time when results must be reproducible on replay and correct under out-of-order arrival, at the cost of waiting; processing time is fastest but not deterministic. Land both event time and load time: one for business partitioning, the other for downstream cursors and freshness.

Late and out-of-order records are normal: set tolerated lateness from an observed distribution and decide what happens beyond it. In Flink, an element is dropped by default once the watermark has passed the end of its window plus the allowed lateness (zero by default), unless it is routed to a side output; a late element inside the allowance can fire the window again, depending on the trigger, so consumers must upsert or deduplicate. The batch equivalent is reprocessing recent partitions. Count what is dropped. Deduplicate on a business or event key plus a version or sequence, never on arrival order.

## Deletes, tombstones, corrections

Decide what a source delete means in the sink: physical removal, a soft-delete flag, or a closed history row (see [dimensional modeling and history](dimensional-modeling-and-history.md)). In Debezium, a delete event carries the prior row, as far as the table's replica identity provides it, and a null after-state; by default a tombstone (same key, null value) follows so that Kafka log compaction can remove the key; a primary-key change arrives as a delete plus a create. Handle these deliberately, not as malformed records. When a source restates old records, require change events or re-read the affected range; an append-only sink needs a compensating record or a partition rewrite.

## Backfill, replay, historical reconstruction

A **backfill** runs the same logic over an explicit past range: parameterize by interval and write by replacement, not append. A **replay** re-consumes retained input from an earlier position, bounded by source or log retention. **Historical reconstruction** is limited to states the capture preserved: polling and snapshot diff never held intermediate states, and a current-state table cannot become history afterwards. Verify that retention covers the recovery window, that a repeated range does not double-count, and that changed logic triggers a rebuild, the case dbt documents for a full refresh.

## Delivery guarantees versus sink effects

| Guarantee | Arises when | Effect on failure |
|---|---|---|
| At-most-once | Position saved before processing | Loss |
| At-least-once | Position saved after processing | Duplicates |
| Exactly-once | Position and output commit together, or writes are idempotent | Neither, inside the enforcing boundary |

Exactly-once does not ensure late-window completeness or external effects, as Dataflow illustrates. Kafka's design documentation says exactly-once toward external systems needs their cooperation: storing the position with the output, or keyed idempotent updates. Flink requires a rewindable source and a sink that joins checkpointing, transactionally or idempotently. Debezium says consumers see each event once in normal operation and at least once after failures. So assume at-least-once, make the sink write idempotent, and verify by repeating a batch: counts and totals must not move.

## Schema evolution and contracts

Classify each change as additive (a new optional column) or breaking (removal, rename, type, key, grain, or meaning change), and choose the reaction on purpose: ignore, fail, add columns, or synchronize. dbt exposes these as `on_schema_change`, ignores by default, and does not backfill new columns in old rows. A producer-consumer contract states schema, keys, quality rules, and service levels in a versioned document; the Open Data Contract Standard defines such a YAML contract. Keep it proportional: one consumer may need only a declared schema and a check that fails loudly. Enforcement is in [pipeline reliability](pipeline-reliability.md); reconstructing an unknown source's meaning belongs to the Data Dictionary Skill.

## Sources

- Apache Flink, Timely Stream Processing: https://nightlies.apache.org/flink/flink-docs-stable/docs/concepts/time/
- Apache Flink, Windows: https://nightlies.apache.org/flink/flink-docs-stable/docs/dev/datastream/operators/windows/
- Apache Flink, DataStream Connectors: https://nightlies.apache.org/flink/flink-docs-stable/docs/connectors/datastream/overview/
- Debezium, Debezium connector for PostgreSQL: https://debezium.io/documentation/reference/stable/connectors/postgresql.html
- Debezium, Frequently Asked Questions: https://debezium.io/documentation/faq/
- dbt, Configure incremental models: https://docs.getdbt.com/docs/build/incremental-models
- Apache Kafka, Design: https://kafka.apache.org/43/design/design/
- Bitol (Linux Foundation), Open Data Contract Standard: https://bitol-io.github.io/open-data-contract-standard/latest/

- Google Cloud, Dataflow exactly-once: https://docs.cloud.google.com/dataflow/docs/concepts/exactly-once

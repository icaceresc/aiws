# Storage and Performance

Consult when choosing storage, formats, layout, indexes, partitions, or materializations, and when diagnosing slow, contended, or costly workloads.

## Measure before optimizing

Never add an index, partition, sort order, materialization, or layer by reflex; every read optimization taxes writes, storage, and maintenance. Require four items first:

1. **Workload**: queries, filter/join predicates, read/write ratio, volume, growth, latency/cost target.
2. **Measurement**: plan (`EXPLAIN` / `EXPLAIN ANALYZE`), timings, rows/bytes scanned versus returned, file counts, lock waits.
3. **Cheapest fix**: query rewrite (projecting needed columns, keeping predicates sargable), statistics refresh, or compaction before schema/storage changes.
4. **Before/after and write cost**: verify the metric improves on representative load and state added write, storage, compaction, vacuum, or rebuild cost.

## Storage orientation and system class

| System or layout | Choose when | Failure mode | Verify |
|---|---|---|---|
| Row-oriented transactional (OLTP) | Contiguous row pages for point lookups, short range scans, single-row ACID writes | Wide scans read unused columns on every page and contend with live writes | Buffer hits, lock waits, selectivity, transaction time |
| Column-oriented analytical | Contiguous column values for aggregations/scans over a column subset | Single-row updates/deletes rewrite column chunks or add delete vectors | Projected columns, batch size, bytes scanned |
| File and object storage | Cheap durable objects decoupled from compute for archives, batch exchange, lakehouse tables | Treated as a database: raw files lack row updates, indexes, multi-file transactions | Object sizes, list/read costs, atomic publication |

## Stack layers: file formats, table formats, engines, databases

Keep these layers distinct; a file format is not a database and gives no transactions, indexes, or concurrency control by itself.

| Layer | Examples | Owns | Lacks by itself |
|---|---|---|---|
| File format | Parquet, ORC, Avro, CSV | Byte encoding, block layout, compression, file/page metadata | Multi-file commits, writer isolation, indexes, retention |
| Table format | Apache Iceberg, Delta Lake, Apache Hudi | Snapshot manifests, atomic commits, schema/partition evolution, time travel | Query execution; needs an engine and maintenance |
| Query engine | Trino, Apache Spark | Planning, pushdown, distributed joins, format I/O | Durable storage or isolation without a catalog/table format |
| Database | PostgreSQL, Db2 | Bundled storage, transaction log, lock manager, optimizer, engine | Independent scaling of storage and compute, unless the product provides it |

Choose **columnar binary** (Parquet, ORC) for analytical scans; **row-oriented binary** (Avro) for write-heavy streams and whole-record exchange (see [ingestion and change](ingestion-and-change.md)); and **delimited text** (CSV) only for external interchange, as it lacks types, pushdown, and statistics.

## File organization, compression, and small files

In Apache Parquet, a file splits into horizontal **row groups**, each with one contiguous **column chunk** per column, divided into **pages** (the indivisible encoding/compression unit). Footer metadata follows the data for single-pass writes; readers read the footer first to fetch only projected column chunks (**projection pushdown**).

Type-aware encodings (dictionary, run-length, bit-packing, delta) precede block compression; low-cardinality and sorted columns compress best. Parquet's `ColumnMetaData` and optional footer **Page Index** (`ColumnIndex`, `OffsetIndex`) store min/max bounds and null counts per chunk/page to skip non-matching row groups and pages (**predicate pushdown**); page indexes are not secondary indexes over unsorted data and work best on sorted columns.

**Small files.** Streaming appends or uncoalesced partitions emit thousands of tiny files. Apache Iceberg's maintenance documentation notes excess files inflate manifests and slow queries via file-open/planning overhead, while oversized files raise writer memory and limit parallelism. Check file counts/sizes; compact small files (`rewriteDataFiles`) and expire snapshots (`expireSnapshots`) to drop unreferenced files.

## Indexes, partitions, clustering, and sharding

| Mechanism | Choose when | Cost and failure mode | Verify |
|---|---|---|---|
| Secondary index (B-tree) | Selective filters/joins returning few rows | Taxes writes; uses disk/memory; default builds block writes | Plan uses index scan; unused indexes dropped |
| Partitioning (range, list, hash) | Pruning or drop/detach cuts scan volume or retention cost | Over-partitioning inflates planning, memory, or small files; missing filter scans all | Plan prunes partitions; count/size bounded |
| Clustering / sort order | Scans filter on 1–2 columns across large blocks | Sorting costs write/compaction compute; unsorted appends degrade skipping | Skipping ratio before/after sorting |
| Sharding / distribution key | Data/writes exceed one node and joins co-locate on a key | Skewed keys create hot shards; non-co-located joins shuffle data | Node row/CPU skew; shuffle bytes |

**Indexes and pruning.** PostgreSQL documents that indexes need fresh statistics (`ANALYZE`), block writes during default `CREATE INDEX` builds (concurrent builds avoid write locks with caveats), tax writes, and can prevent heap-only tuple (`HOT`) updates; drop unused indexes. Partition pruning skips non-matching partitions at plan/execution time (including parameterized queries/subqueries), and `DROP TABLE`/`DETACH PARTITION` removes expired data without `DELETE`/`VACUUM` overhead. Its rule of thumb is that partitioning starts to pay when a table exceeds the server's physical memory; below that, measure first.

- **Over-partitioning and high-cardinality keys.** List/range partitioning on `customer_id`, `order_id`, or fine timestamps creates thousands of partitions. PostgreSQL warns this slows planning and grows per-session metadata memory (hash partitioning bounds partition count); in file stores it scatters tiny files.
- **Explicit versus hidden partitioning.** Hive-style tables require filtering physical partition columns (`event_date`) alongside `event_time`; a missing filter scans everything and a mismatched value format returns silently wrong results. Apache Iceberg's **hidden partitioning** transforms source columns (`days`, `months`, `hours`, `bucket`, `truncate`) in metadata so queries filter `event_time` directly and layouts evolve without rewrites.

## Concurrency, parallelism, and contention

- **Locks and long transactions.** DDL, default index builds, and wide updates/deletes hold locks or pin old row versions, blocking writes and dead-tuple cleanup. Keep transactions short, batch mutations, or stage/swap partitions.
- **Writer conflicts.** Table formats publish each commit as a new metadata version. Under optimistic concurrency, concurrent jobs (streaming ingest and compaction on one partition) conflict, forcing retries or failing if input files vanish. Restrict compaction to quiescent partitions or coordinate schedules.
- **Parallelism.** More parallel readers or loaders raise throughput only until the shared resource saturates (one database, one partition, one disk); past that point they add lock and I/O contention. Raise parallelism from a measurement, and cap it against the source's serving load.
- **Serving isolation.** Heavy scans or loads on an operational database contend for cache, I/O, and locks. Extract in bounded chunks, use a replica when staleness allows, or stage into analytical storage and publish atomically (see [pipeline reliability](pipeline-reliability.md)).

## Normalization, dimensional models, and materializations

| Form | Optimizes | Taxes | Choose when |
|---|---|---|---|
| Normalized (3NF) | Write consistency, single-place updates, low redundancy | Multi-table joins on analytical reads | Operational transactions and entity integrity govern |
| Dimensional (facts/dimensions) | Analytical slicing, conformed reuse, history | Denormalized dimensions; surrogate-key/SCD logic | Consumers analyze processes across shared context (see [dimensional modeling and history](dimensional-modeling-and-history.md)) |
| Materialization / pre-aggregate | Low-latency repeated reads, lower scan cost | Write amplification, refresh jobs, staleness, lost detail | Measured latency/cost fails on atomic tables |

Keep atomic detail when materializing; metric definitions and filter semantics belong to the Data Analysis Skill, and point-in-time features belong to the Model Development Skill.

## Multi-layer (medallion) architecture is optional

The **medallion architecture** (bronze/silver/gold, a lakehouse vendor pattern popularized by Databricks; generically raw/cleaned/curated zones) is optional, not a requirement, as Databricks' documentation states. Each persisted layer adds storage, I/O, latency, and failure points, and must solve a named problem:

- **Raw (bronze)**: sources cannot be re-read on demand, emit transient events/files, or need an immutable replay/audit archive (see [ingestion and change](ingestion-and-change.md)).
- **Cleaned (silver)**: multiple consumers share deduplicated, validated, key-checked, or conformed atomic entities.
- **Curated (gold)**: consumers need a dimensional layout, restricted view, or measured pre-aggregation not served by the cleaned layer.

A small pipeline reading a replayable source for one consumer needs only one idempotently loaded table, or raw landing plus one curated table. Never copy tables unchanged across layers.

## Sources

- Apache Parquet, Concepts: https://parquet.apache.org/docs/concepts/
- Apache Parquet, File Format: https://parquet.apache.org/docs/file-format/
- Apache Parquet, Page Index: https://parquet.apache.org/docs/file-format/pageindex/
- PostgreSQL, Table Partitioning: https://www.postgresql.org/docs/current/ddl-partitioning.html
- PostgreSQL, Indexes Introduction: https://www.postgresql.org/docs/current/indexes-intro.html
- Apache Iceberg, Partitioning: https://iceberg.apache.org/docs/latest/partitioning/
- Apache Iceberg, Maintenance: https://iceberg.apache.org/docs/latest/maintenance/
- Databricks, What is the medallion lakehouse architecture?: https://docs.databricks.com/aws/en/lakehouse/medallion

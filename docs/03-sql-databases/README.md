# Part 3 — SQL and Databases

## About this part

The examples use PostgreSQL syntax. They describe an illustrative document application, not a claim about your projects. Read the sections in order: model the data, retrieve it correctly, inspect performance, then reason about concurrent access and scaling.

## Topics

- [Relational modeling, normalization, keys and constraints](01-relational-modeling-normalization-keys-and-constraints.md) — Model one authoritative home for each fact. Put critical invariants in the database, and denormalize with an explicit update and repair strategy. 🧩 Understand it
- [Joins, aggregation and null behavior](02-joins-aggregation-and-null-behavior.md) — State the intended row grain before writing SQL: one row per document, chunk, tenant or event. Most wrong aggregate answers are wrong-grain problems. 🧩 Understand it
- [Subqueries, CTEs and window functions](03-subqueries-ctes-and-window-functions.md) — CTEs organize reasoning; windows preserve detail. Always define tie behavior and frame semantics when order matters. 🧩 Understand it
- [Indexes: B-trees, composite keys, selectivity and covering](04-indexes-b-trees-composite-keys-selectivity-and-covering.md) — Design an index for an actual filter, order and result shape. Confirm that saved read work exceeds added write and storage cost. 🧩 Understand it
- [Execution plans, query optimization and N+1](05-execution-plans-query-optimization-and-n-plus-1.md) — Measure where time goes. Fix row volume, round trips and lock waits before adding speculative infrastructure. 🧩 Understand it
- [ACID, transactions, MVCC and isolation](06-acid-transactions-mvcc-and-isolation.md) — Choose protection for the business invariant, not just an isolation-level name. Retry database transactions safely and keep external effects outside their atomicity claim. 🧩 Understand it
- [Optimistic locking, pessimistic locking and deadlocks](07-optimistic-locking-pessimistic-locking-and-deadlocks.md) — Conflicts are expected outcomes. Design what the caller does after an optimistic conflict, a lock timeout, a deadlock or an expired lease. 🧩 Understand it
- [Connection pooling and pagination](08-connection-pooling-and-pagination.md) — Pool limits are a capacity control. Cursor pagination is a continuation rule, and it must match a deterministic order and the caller's authorized scope. 🧩 Understand it
- [Replication, lag and failover](09-replication-lag-and-failover.md) — Specify consistency and recovery objectives per operation. “We have a replica” does not answer how much data can be lost or how stale a read can be. 🧩 Understand it
- [Partitioning, sharding and PostgreSQL maintenance](10-partitioning-sharding-and-postgresql-maintenance.md) — Partition for pruning and data lifecycle. Shard for a proven distribution need, with an explicit routing, migration and cross-shard strategy. 🧩 Understand it

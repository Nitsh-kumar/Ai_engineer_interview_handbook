---
title: "Connection pooling and pagination"
original_id: "3.8"
part: "03-sql-databases"
priority: P0
status: todo
last_verified: ""
tags: []
---

# Connection pooling and pagination

## Interview question

“Should we increase the pool because requests wait for connections?”

## Key takeaway

Pool limits are a capacity control. Cursor pagination is a continuation rule, and it must match a deterministic order and the caller's authorized scope.

🧩 Understand it

## Concept

A pool reuses database connections and limits concurrent database work. Pagination limits the results returned per request. Offset pagination skips a number of ordered rows; cursor or keyset pagination continues after a known ordering key.

## How it works

Connection creation has handshake and authentication cost. A request borrows a connection, performs work, cleans up its transaction and returns it. A pool has a maximum size and wait timeout. The total across API workers, Celery workers and replicas must fit the database connection budget. An async driver avoids blocking an event loop while waiting; it does not create unlimited database capacity.

Offset requires the database to walk past skipped rows, and inserts can shift page boundaries. Keyset pagination applies a predicate on a stable, indexed order. A cursor should encode the required position and query scope; it should not grant authorization.

## Example

```sql
SELECT id, created_at, status
FROM documents
WHERE tenant_id = 17
  AND (created_at, id) < ('2026-10-15T08:00:00Z'::timestamptz, 900)
ORDER BY created_at DESC, id DESC
LIMIT 20;
```

Both ordering keys must be carried into the next cursor. Define null behavior explicitly or use non-null ordering columns. Add all tenant and filter constraints again for every page.

🗣️ Say it: your ~60-second answer

## Strong answer

“I would first check whether connections are leaked, transactions are long or queries are blocked. If the database is already saturated, more connections can worsen throughput. I would budget total connections across processes, set a bounded acquisition timeout, and expose pool-wait latency separately from query latency. Then I would tune pool size using load measurements.”

⚠️ Defend it: what breaks and what it costs

## Failure modes

A process forks with an already-open pool. A task holds a connection while waiting on a model call. Every worker gets a pool of twenty and the aggregate overwhelms PostgreSQL. A cursor omits a tie-breaker and skips records sharing a timestamp. Mutable sort fields move records across page boundaries. Connections returned without cleanup retain unexpected session state.

## Trade-offs

Small pools provide backpressure but can limit concurrency prematurely. Large pools increase contention and memory use. Transaction pooling improves multiplexing but restricts assumptions about session state and session-scoped features. Offset is convenient for small admin tables and page numbers; keyset fits large changing feeds. Neither offers a frozen multi-page snapshot without additional design.

🧪 Self-test: answer these aloud before moving on

## Follow-up questions

- What changes with transaction-mode PgBouncer?
- How do you support jumping to page 200?
- Can cursor pages still change while data is updated?

**🚧 Interview depth ends here.** You are done with this topic when you can answer the ❓ question above *aloud in about 60 seconds*: key takeaway + one example + one failure mode. Rate yourself on the recall card. Saw an unfamiliar term? Click the dotted term for a one-line definition, or press P to park it. Don't open a new tab.

**🔬 Visual cheat sheet (optional): diagram, traps and production rules**

VISUAL CHEAT SHEET **The Connection Multiplier & The Deep-Page Cliff — PgBouncer & Keyset Seek Pagination**

**💡 Mental Model:** Every physical PostgreSQL connection forks a dedicated OS backend process (~10MB RAM) and competes for CPU/shared-memory locks above ~200 active connections. When you scale horizontally (`15 K8s Pods × 4 Uvicorn Workers × (10 pool_size + 10 max_overflow) = 1,200 connections`), your app will crash Postgres on traffic spikes unless you multiplex through **PgBouncer in Transaction Mode**. Similarly, `OFFSET 100000 LIMIT 20` forces Postgres to fetch and discard 100,000 rows (`O(N)` cost)—whereas **Keyset Cursor Pagination** (`WHERE (created_at, id) < (:ts, :id)`) jumps directly to the next page in `O(log N)` via B-Tree seek!

1. **Step 1 (Pool Math):** Total App Connections = `(API Pods × Workers × App Pool) + (Celery Pods × Concurrency)`. Route all of them into PgBouncer, which funnels thousands of client sockets into `50–100` physical Postgres backends.
2. **Step 2 (Asyncpg Prepared Statement Trap):** In PgBouncer `transaction` mode, different statements in the same session hit different physical backends—set `statement_cache_size=0` in `asyncpg` to prevent `DuplicatePreparedStatementError`!
3. **Step 3 (Deterministic Tie-Breaker Cursor):** Timestamps alone aren't unique! Always sort and seek on a composite tuple `(created_at DESC, id DESC)` so no rows are skipped or duplicated across pages.

![Connection pool multiplication math through PgBouncer to PostgreSQL and Keyset versus Offset pagination performance](../../assets/diagrams/03-sql-databases-connection-pooling-and-pagination-1.svg)

Left: Horizontal pod scaling multiplies database connections (`Pods × Workers × Pool`); PgBouncer in transaction mode multiplexes 1,200 app connections onto 60 Postgres backends. Right: Keyset pagination seeks directly via composite B-Tree index in `O(log N)` time.

### ✅ When It Shines

- **Keyset Pagination:** Chat message history scrollback, audit logs, and vector chunk exports where latency stays `<1ms` regardless of table size.
- **SQLAlchemy Pool Tuning:** Setting `pool_pre_ping=True` and `pool_recycle=1800` automatically replaces stale connections dropped by cloud NAT gateways.

### ⚠️ When It Struggles / Traps

- **PgBouncer Transaction Mode + `asyncpg`:** `asyncpg` caches prepared statements per connection by default; when PgBouncer switches the underlying server connection between transactions, queries fail unless `connect_args={"statement_cache_size": 0}` is configured!
- Keyset pagination cannot jump directly to an arbitrary "Page 47" without an intermediate cursor token.

### 🎯 ~4-YoE Production Rule

- Size per-worker SQLAlchemy pools conservatively (`pool_size=5, max_overflow=5`), front PostgreSQL with PgBouncer in `transaction` mode (`statement_cache_size=0`), and always include a unique tie-breaker (`id`) in keyset cursors.

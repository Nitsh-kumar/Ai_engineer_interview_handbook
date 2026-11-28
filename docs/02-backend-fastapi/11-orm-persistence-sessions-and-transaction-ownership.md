---
title: "ORM persistence, sessions and transaction ownership"
original_id: "2.11"
part: "02-backend-fastapi"
priority: P0
status: todo
last_verified: ""
tags: []
---

# ORM persistence, sessions and transaction ownership

## Interview question

Your FastAPI service suddenly exhausts PostgreSQL connections after scaling from 5 to 30 replicas. Diagnose it.

## Key takeaway

An engine owns connection infrastructure; a session owns a unit of work; a transaction owns atomic database changes. Make each lifetime explicit and budget pools across the whole deployment.

🧩 Understand it

## Concept

An object-relational mapper (ORM) connects application objects to relational rows and tracks changes that must become SQL. It reduces repetitive persistence code; it does not replace database reasoning. An ORM query still has joins, row counts, locks and an execution plan. Raw SQL remains useful for complex reports, bulk operations or carefully tuned queries. Parameter binding and authorization still apply to both approaches.

SQLAlchemy-style architecture has several distinct objects:

| Object | Responsibility | Typical lifetime |
| --- | --- | --- |
| Engine / AsyncEngine | Database dialect, connection creation and pool configuration | One per database configuration per worker process |
| Pool | Bound and reuse database connections | Engine lifetime |
| Connection | A checked-out communication channel to the database | One bounded database operation or transaction |
| Session / AsyncSession | Identity map, object state and unit of work | One request/task, with explicit transaction scope |
| Transaction | A database change boundary with commit/rollback | Short business operation |

A session is not the same as a permanently checked-out connection. It usually obtains a connection when database work starts. However, once a transaction starts, an unfinished transaction can hold that connection until completion. A request-scoped session is a convenient ownership convention, not a requirement that the entire HTTP request run inside one transaction.

## How it works

A unit of work collects changes and sends the required statements together. A session's identity map normally represents a given row by one object within that session. It is not a shared application cache and does not automatically refresh other sessions after a write.

`add()` marks an object for persistence. `flush()` sends pending SQL inside the current transaction: generated identifiers or constraint errors can become available, but the transaction remains uncommitted. `commit()` first flushes pending changes and then commits the database transaction. `rollback()` abandons uncommitted database changes. A flushed insert can still be rolled back. Database-generated sequence values may have gaps even after rollback; never promise continuous IDs.

SQLAlchemy may autoflush before certain ORM queries, so SQL can execute before an explicit `commit()`. If flush fails, roll back the session before reusing it. Closing a session releases its resources, but closing is not a substitute for an explicit successful commit policy. Keep one clear owner for commit: the service unit of work or a transaction context. If every repository method commits independently, a two-write business operation can become half-complete.

Lazy loading means accessing an unloaded relationship triggers a query. Loading 50 documents followed by reading each document's author can produce one initial query plus 50 more. Eager loading plans the related data in advance: a join may load it in one query, while select-in loading may use a small additional query for a batch of parent IDs. Neither is universally better. Large collection joins multiply result rows, while select-in loading uses extra round trips and bounded parameter batches. See [query plans and N+1](../03-sql-databases/05-execution-plans-query-optimization-and-n-plus-1.md#execution-plans-query-optimization-and-n1) rather than counting ORM method calls.

Expiration means an object's attributes need reloading before they can be relied on. Detachment means it is no longer associated with a session. In SQLAlchemy 2.0, commit normally expires persistent objects when `expire_on_commit=True`. An expired or unloaded attribute on a detached object cannot fetch its missing state. Build explicit response data while required values are available; avoid accidental database I/O during response serialization.

Async database access requires an async-capable driver and engine. It frees the event loop during supported I/O; it does not make PostgreSQL execute a query faster. An `AsyncSession` is mutable transaction state and should not be shared across concurrent tasks. Use a separate session per independently executing task. Plan loads explicitly: implicit lazy I/O is especially problematic in async code. SQLAlchemy's async documentation discusses eager loading, explicit refresh and supported awaitable access patterns. Its common `expire_on_commit=False` pattern avoids post-commit implicit reloads, but does not guarantee fresh data indefinitely.

## Example

Illustrative SQLAlchemy 2.0-style service code, not a claim about the reader's project:

```python
from sqlalchemy.ext.asyncio import async_sessionmaker

# engine is configured once during application startup.
SessionFactory = async_sessionmaker(engine, expire_on_commit=False)

async def create_job(tenant_id, document_id):
    async with SessionFactory() as session:
        async with session.begin():
            job = Job(tenant_id=tenant_id, document_id=document_id,
                      status="pending")
            session.add(job)
            await session.flush()       # SQL sent; transaction not committed
            result = {"id": job.id, "status": job.status}
        # Successful exit committed; exceptions would roll back.
    return result
```

`Job` is an illustrative mapped model, and ownership checks belong before accepting `document_id`. This fragment shows transaction ownership, not a complete endpoint. Persist an outbox event in this transaction if job creation must coordinate with a durable queue; publishing directly to a broker is a separate side effect.

For a database-plus-LLM request, prefer this sequence: read authorized source data in a short transaction, release the connection, call the LLM, then open a short transaction to store the result. If the data may change during generation, store its version and check it before publishing the result. This is a business consistency decision. Holding a database transaction open for 40 seconds does not make a remote model call atomic with the database.

### Schema migrations and rolling compatibility

A migration changes the schema, while the ORM mapping describes what application code expects. Use reviewed migration scripts, such as Alembic migrations in a SQLAlchemy ecosystem; do not depend on runtime table creation to perform production upgrades. During a rolling release old and new application versions may coexist. An expand/backfill/contract sequence first adds compatible fields, then migrates data and readers/writers, and only later removes obsolete fields. Test both versions against the intermediate schema. A downgrade script cannot necessarily recover deleted data. Schema migration compatibility must include workers, scheduled jobs and stale queued payloads, not just the current API image.

🗣️ Say it: your ~60-second answer

## Strong answer

I would first calculate the configured connection ceiling across every process, rather than assuming the pool is global. For an illustrative deployment with two workers per replica, `pool_size=5` and `max_overflow=5`, the API can attempt up to `replicas × workers × (pool_size + max_overflow)` connections. Five replicas permit 100; thirty permit 600. These are potential simultaneous connections, not necessarily connections opened immediately. Rolling-deployment surge replicas and Celery pools add more.

I would compare that ceiling with the database's usable application budget after reserving capacity for administration and other services. Suppose the API is allocated 180 connections: 30 replicas with two workers give 60 pools, so a ceiling of three per pool fits 180 before rollout headroom. A configuration such as `pool_size=2`, `max_overflow=1` illustrates the arithmetic; the actual values require load and query-duration measurements. If ten surge replicas can coexist, the same ceiling becomes 240. Reserve for that surge or constrain it.

Then I would inspect pool checkout wait and timeout counts, actual open/active connections, idle-in-transaction sessions, query durations and locks. The regression may be multiplied capacity, leaked sessions, slow queries, retries or transactions held through LLM calls. I would fix cleanup and transaction duration, cap each process's pool and add backpressure. A managed connection proxy can help multiplex clients under compatible transaction semantics, but it does not create unlimited database capacity. Increasing PostgreSQL `max_connections` alone can worsen memory use and contention.

⚠️ Defend it: what breaks and what it costs

## Failure modes

A global shared session leaks state between requests. A long model call holds locks and a pool slot. A repository commits before the full business operation succeeds. A failed flush leaves a session unusable until rollback. A response accesses detached attributes. Eager loading creates a huge join, while lazy loading causes N+1. A worker forks with live database connections inherited from its parent; engines/connections need process-safe initialization. Pool wait has no bounded timeout, so overload turns into an unbounded request backlog. A destructive migration runs before old replicas stop using the removed column.

For investigation, separate pool waiting from query execution and application processing. A healthy database CPU graph does not rule out connection exhaustion: connections may be occupied while their owners wait on a remote service. Conversely, low pool waiting does not prove queries are efficient. Correlate request traces with transaction lifetimes and dependency spans.

## Trade-offs

ORMs provide consistent mapping and change tracking, while raw SQL provides direct control at the cost of more explicit persistence work. Keep the boundary narrow enough that either can serve a particular query. Smaller pools protect the database but require admission control and predictable timeout responses; larger pools can move queues into PostgreSQL. Request-scoped sessions simplify cleanup, while multiple short transactions require explicit handling of intervening data changes. Async access improves I/O concurrency but increases the importance of bounded dependency capacity and deliberate object loading.

Review [transactions and isolation](../03-sql-databases/06-acid-transactions-mvcc-and-isolation.md#acid-transactions-mvcc-and-isolation) and [connection pooling](../03-sql-databases/08-connection-pooling-and-pagination.md#connection-pooling-and-pagination) for the database mechanisms. The application decides which business actions belong in those boundaries.

🧪 Self-test: answer these aloud before moving on

## Follow-up questions

- Why is a pool limit multiplied by worker count? Each worker has its own engine/pool unless a separate proxy changes the topology.
- Does `flush()` make data visible to every client? It executes within the current transaction; visibility follows database isolation and commit behavior.
- Can a background task reuse the request's session? Give durable or independently running work its own session and transaction lifecycle.
- Why does serialization suddenly issue SQL? An accessed relationship may be lazy or an attribute expired.
- Where do indexes fit? Inspect actual generated SQL and [index behavior](../03-sql-databases/04-indexes-b-trees-composite-keys-selectivity-and-covering.md#indexes-b-trees-composite-keys-selectivity-and-covering); ORM mappings cannot rescue an unsuitable access path.

**🚧 Interview depth ends here.** You are done with this topic when you can answer the ❓ question above *aloud in about 60 seconds*: key takeaway + one example + one failure mode. Rate yourself on the recall card. Saw an unfamiliar term? Click the dotted term for a one-line definition, or press P to park it. Don't open a new tab.

**🔬 Visual cheat sheet (optional): diagram, traps and production rules**

VISUAL CHEAT SHEET **Never Hold a DB Transaction Across an LLM Call — Unit-of-Work & Pool Starvation**

**💡 Mental Model:** A SQLAlchemy `AsyncSession` is a stateful **Unit of Work** backed by an Identity Map (caching loaded rows by primary key in memory). The moment you execute your first `SELECT` or `INSERT`, the session checks out a physical PostgreSQL connection from the pool and opens an ACID transaction (`BEGIN`). If you then `await openai_client.chat.completions.create(...)` for 8 seconds while inside that transaction, **that Postgres connection sits completely idle, holding row locks and blocking `VACUUM`**. With `pool_size=20`, just 20 concurrent LLM requests will starve the entire database pool!

1. **Step 1 (Phase 1 — Short Read Tx):** Checkout connection, load user/conversation context in ~5ms, and exit/commit so the connection returns to the pool immediately.
2. **Step 2 (Phase 2 — Connectionless External I/O):** Call the LLM, reranker, or external API with **zero** database connection checked out.
3. **Step 3 (Phase 3 — Short Write Tx):** Checkout a connection for ~5ms to persist the assistant message and token usage, then commit and release.

![Timeline comparing anti-pattern of holding a database transaction across a slow LLM call versus split short transactions](../../assets/diagrams/02-backend-fastapi-orm-persistence-sessions-and-transaction-ownership-1.svg)

Holding a database session across an 8-second LLM call ties up a pooled connection for 8,010ms. Splitting into a 5ms read transaction and a 5ms write transaction increases connection pool capacity by ~800x.

### ✅ When It Shines

- Setting `expire_on_commit=False` on `async_sessionmaker` so attributes remain readable in memory after committing Tx 1.
- Explicit eager loading via `selectinload()` (for 1-to-many collections) and `joinedload()` (for many-to-1 foreign keys) to eliminate N+1 queries.

### ⚠️ When It Struggles / Traps

- **Async Lazy-Load Trap (`MissingGreenlet`):** Accessing an unloaded relationship attribute in `AsyncSession` raises `MissingGreenlet` because SQLAlchemy refuses to fire implicit blocking SQL on the event loop.
- **Sharing One `AsyncSession` in `TaskGroup`:** `AsyncSession` is mutable and NOT safe for concurrent coroutine use—each parallel task must open its own session if needed.

### 🎯 ~4-YoE Production Rule

- Use `lazy="raise"` on ORM relationships to catch N+1 queries in CI tests, and **never** keep a DB transaction open while awaiting an LLM, embedding API, or webhook.

Sources and version notes: Examples deliberately target the SQLAlchemy 2.0 API series, not an assertion that 2.0 is the newest available version. See [session basics](https://docs.sqlalchemy.org/en/20/orm/session_basics.html), [transaction management](https://docs.sqlalchemy.org/en/20/orm/session_transaction.html), [pooling](https://docs.sqlalchemy.org/en/20/core/pooling.html), [async ORM guidance](https://docs.sqlalchemy.org/en/20/orm/extensions/asyncio.html), [relationship loading](https://docs.sqlalchemy.org/en/20/orm/queryguide/relationships.html) and [Alembic migration tutorial](https://alembic.sqlalchemy.org/en/latest/tutorial.html). Pool defaults and dependency cleanup timing must be checked for the installed driver/framework versions.

<a id="backend-testing"></a>

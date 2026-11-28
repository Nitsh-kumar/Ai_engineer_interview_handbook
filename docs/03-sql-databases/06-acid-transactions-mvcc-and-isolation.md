---
title: "ACID, transactions, MVCC and isolation"
original_id: "3.6"
part: "03-sql-databases"
priority: P0
status: todo
last_verified: ""
tags: []
---

# ACID, transactions, MVCC and isolation

## Interview question

“Does Repeatable Read prevent every race condition?”

## Key takeaway

Choose protection for the business invariant, not just an isolation-level name. Retry database transactions safely and keep external effects outside their atomicity claim.

🧩 Understand it

## Concept

Atomicity means a transaction's database changes commit together or roll back. Consistency means declared invariants remain valid when transactions are written correctly. Isolation controls interactions between concurrent transactions. Durability means committed changes survive the failures covered by the database's configured persistence and replication guarantees. ACID does not make an HTTP call and a database commit one atomic action.

## How it works

PostgreSQL MVCC keeps row versions and uses snapshots to determine visibility. Readers and writers often proceed without blocking each other, but writes and explicit locks can conflict. Old versions require vacuum cleanup; long transactions can keep them needed. Read Committed is the default and obtains a fresh snapshot per statement. Repeatable Read uses a transaction snapshot and prevents PostgreSQL phantom reads, but still permits serialization anomalies such as write skew. Serializable can abort conflicting transactions; applications must retry the entire transaction.

## Example

```sql
BEGIN;
UPDATE tenant_credits
SET remaining = remaining - 10
WHERE tenant_id = 17 AND remaining >= 10
RETURNING remaining;
-- Proceed only if one row was returned.
INSERT INTO usage_events (tenant_id, credits) VALUES (17, 10);
COMMIT;
```

The conditional update makes checking and changing the balance one operation. A separate unlocked select followed by an absolute-value update can lose concurrent changes.

| Phenomenon | Meaning | PostgreSQL behavior |
| --- | --- | --- |
| Dirty read | Observe another transaction's uncommitted changes | Prevented even if Read Uncommitted is requested |
| Non-repeatable read | Reread a row and see a committed change | Possible under Read Committed |
| Phantom read | Repeat a predicate and see a changed matching set | Possible under Read Committed; prevented under PostgreSQL Repeatable Read |
| Serialization anomaly | Combined outcome has no equivalent serial order | Still possible under Repeatable Read; prevented for successful Serializable transactions |

🗣️ Say it: your ~60-second answer

## Strong answer

“No. A stable snapshot can still allow write skew when transactions inspect related rows but update different ones. For example, two workers can each observe another available worker and both mark themselves unavailable. I would enforce the invariant with a suitable constraint, a shared locked row, or Serializable transactions with bounded retry of the whole transaction.”

⚠️ Defend it: what breaks and what it costs

## Failure modes

An open transaction survives a failed application path and holds locks. Calling an LLM while holding locks turns variable model latency into database contention. Transaction retry repeats external side effects unless they are separately protected. A committed database change can be followed by a failed queue publication. Asynchronous failover can lose recently committed writes depending on configuration.

## Trade-offs

Stronger isolation reduces anomalies but can increase aborts and coordination. Explicitly constrained single-row updates are often simpler than raising isolation globally. Use UTC-aware timestamp values and distinguish transaction start time from wall-clock time when exact event timing matters. Keep transactions short and focused on database work.

🧪 Self-test: answer these aloud before moving on

## Follow-up questions

- Why does the database abort a Serializable transaction?
- What is a lost update versus write skew?
- Why can a sequence have gaps after rollback?

**🚧 Interview depth ends here.** You are done with this topic when you can answer the ❓ question above *aloud in about 60 seconds*: key takeaway + one example + one failure mode. Rate yourself on the recall card. Saw an unfamiliar term? Click the dotted term for a one-line definition, or press P to park it. Don't open a new tab.

**🔬 Visual cheat sheet (optional): diagram, traps and production rules**

VISUAL CHEAT SHEET **Time-Travel Snapshots — PostgreSQL MVCC Tuple Versioning (`xmin`/`xmax`) & Isolation Traps**

**💡 Mental Model:** In PostgreSQL, **Readers never block Writers, and Writers never block Readers**. How? When you `UPDATE` a row, Postgres does not overwrite the bytes in place—it marks the old tuple version as expired by stamping its hidden `xmax` header with your transaction ID (`txid`), and appends a brand-new tuple version stamped with `xmin = txid`. Concurrent readers simply check their transaction snapshot against `xmin` and `xmax` to see the version that was alive when their snapshot began!

1. **Step 1 (MVCC Visibility):** A tuple is visible to your snapshot if `xmin` is committed before your snapshot and `xmax` is either `0` (not deleted/updated) or committed after your snapshot.
2. **Step 2 (Read Committed vs. Repeatable Read):** Postgres default `READ COMMITTED` takes a fresh snapshot at *every SQL statement* inside a transaction; `REPEATABLE READ` freezes one snapshot at the *first statement* of the transaction.
3. **Step 3 (Preventing Lost Updates & Write Skew):** Standard `SELECT` under `READ COMMITTED` allows two workers to read `credits = 10` simultaneously and both deduct 8 (`Lost Update`). Fix with atomic `UPDATE ... WHERE credits >= 8` or `SELECT ... FOR UPDATE`.

![PostgreSQL MVCC xmin and xmax tuple versioning and lost update concurrency protection](../../assets/diagrams/03-sql-databases-acid-transactions-mvcc-and-isolation-1.svg)

Left: PostgreSQL MVCC creates a new tuple version (`xmin=105`) and stamps the old tuple (`xmax=105`) so readers never block writers. Right: Preventing lost updates on token quotas requires atomic `UPDATE ... WHERE` or `SELECT ... FOR UPDATE` row locking.

| Isolation Level (PostgreSQL) | Snapshot Scope | Dirty Read | Non-Repeatable Read / Lost Update | Phantom Read | Write Skew Anomaly |
| --- | --- | --- | --- | --- | --- |
| **READ COMMITTED** *(Default)* | New snapshot per **statement** | Impossible | ⚠️ **Possible** (Must use `FOR UPDATE` or atomic SQL) | ⚠️ Possible | ⚠️ Possible |
| **REPEATABLE READ** *(Snapshot Isolation)* | Single snapshot per **transaction** | Impossible | Prevented (Throws `40001` on concurrent update conflict) | Prevented in PG | ⚠️ **Possible** (Disjoint rows) |
| **SERIALIZABLE** *(SSI)* | Snapshot + `SIRead` dependency locks | Impossible | Prevented (Must retry on `40001`) | Prevented | **Prevented** (Throws `40001`) |

### ✅ When It Shines

- `SELECT ... FOR UPDATE SKIP LOCKED` turns PostgreSQL into a rock-solid concurrent job queue where workers grab unclaimed rows with zero lock contention.
- Atomic `INSERT ... ON CONFLICT (idempotency_key) DO NOTHING RETURNING *` guarantees race-free deduplication under `READ COMMITTED`.

### ⚠️ When It Struggles / Traps

- **Table Bloat & Autovacuum Starvation:** High-frequency `UPDATE`s (e.g., updating job progress percentage every 100ms) generate thousands of dead MVCC tuples and degrade index scans.
- Using `REPEATABLE READ` or `SERIALIZABLE` without a transaction retry loop for `SQLSTATE 40001` (`SerializationFailure`) causes unhandled 500 errors under concurrent load.

### 🎯 ~4-YoE Production Rule

- Keep PostgreSQL at default `READ COMMITTED`, use single-statement atomic `UPDATE ... WHERE` or `SELECT ... FOR UPDATE` for balance/state transitions, acquire locks in a consistent order across application paths That touch the same resources (e.g., `ORDER BY id`) to reduce cycle risk, keep transactions short, and wrap multi-row transactions in bounded whole-transaction retries on `SQLSTATE 40P01` (`deadlock_detected`).

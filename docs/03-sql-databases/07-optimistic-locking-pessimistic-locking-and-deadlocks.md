---
title: "Optimistic locking, pessimistic locking and deadlocks"
original_id: "3.7"
part: "03-sql-databases"
priority: P0
status: todo
last_verified: ""
tags: []
---

# Optimistic locking, pessimistic locking and deadlocks

## Interview question

“How do two workers avoid claiming the same pending job?”

## Key takeaway

Conflicts are expected outcomes. Design what the caller does after an optimistic conflict, a lock timeout, a deadlock or an expired lease.

🧩 Understand it

## Concept

Optimistic locking detects a concurrent change before accepting an update. Pessimistic locking reserves access while a transaction works. A deadlock occurs when transactions wait on one another in a cycle. Both approaches need a conflict response; neither removes concurrency problems automatically.

## How it works

A version column supports compare-and-set: update only if the version you read still matches. A zero-row result means the record changed or disappeared. `SELECT ... FOR UPDATE` locks matching rows against conflicting changes until transaction completion. PostgreSQL detects deadlocks and aborts a participant. Acquire shared resources in a consistent order and retry the complete aborted unit with a bound.

## Example

```sql
UPDATE documents
SET status = 'ready', version = version + 1
WHERE id = 42 AND tenant_id = 17 AND version = 8
RETURNING version;
```

This assumes a version column. Do not report success if no row returns.

```sql
BEGIN;
SELECT remaining FROM tenant_credits
WHERE tenant_id = 17 FOR UPDATE;
-- Validate and update promptly.
COMMIT;
```

For concurrent job claimers, `FOR UPDATE SKIP LOCKED` can avoid waiting on jobs another worker is claiming. It deliberately gives an incomplete view of locked rows and is a queue technique, not a general reporting consistency feature.

🗣️ Say it: your ~60-second answer

## Strong answer

“I would claim rows within a short transaction, using row locks and `SKIP LOCKED`, then persist ownership or a lease before releasing the lock. Long processing happens after commit. I would also have lease expiry and idempotent completion because a worker can die after claiming. A database lock cannot stay useful after the claiming transaction ends unless ownership is represented in data.”

⚠️ Defend it: what breaks and what it costs

## Failure modes

Two transactions lock accounts in opposite orders and deadlock. An optimistic update silently affects zero rows. A lock is held across an API request. A lease expires and two workers act concurrently. Releasing a database lock before storing claim state allows another worker to claim immediately. Catching an error without rolling back leaves the transaction unusable.

## Trade-offs

Optimistic locking fits low conflict and interactive editing. Pessimistic locking fits short operations with expected contention. Locks provide coordination within a transaction, while leases need clock and expiry reasoning. Use unique constraints for unique ownership wherever possible instead of inventing a distributed lock.

🧪 Self-test: answer these aloud before moving on

## Follow-up questions

- What happens if a worker pauses past its lease?
- Why can locking zero matching rows fail to protect an absence invariant?
- Should a conflict be retried or shown to the user?

**🚧 Interview depth ends here.** You are done with this topic when you can answer the ❓ question above *aloud in about 60 seconds*: key takeaway + one example + one failure mode. Rate yourself on the recall card. Saw an unfamiliar term? Click the dotted term for a one-line definition, or press P to park it. Don't open a new tab.

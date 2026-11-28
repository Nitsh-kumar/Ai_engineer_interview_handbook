---
title: "Idempotency, duplicate effects and the transactional outbox"
original_id: "5.4"
part: "05-queues-celery"
priority: P0
status: todo
last_verified: ""
tags: []
---

# Idempotency, duplicate effects and the transactional outbox

## Interview question

“Your worker completed the operation but crashed before acknowledging. What happens?”

## Key takeaway

Expect duplicate attempts. Make the effect safe at its own commit boundary, and use an outbox when a committed job must eventually be published.

🧩 Understand it

## Concept

An idempotent operation produces the intended effect once even if invoked repeatedly with the same business identity. A transactional outbox closes the gap between committing application state and publishing required work. It does not eliminate duplicate delivery; it makes publication recoverable.

## How it works

Commit the job and an outbox event in one database transaction. A relay publishes unsent events and marks them sent. If the relay crashes after publication but before marking, it publishes again. The consumer therefore uses a stable operation key. A unique database constraint can protect a database-local effect if the effect and deduplication record commit in the same transaction.

## Example

```sql
BEGIN;
INSERT INTO ingestion_jobs (id, document_id, status)
VALUES ('job-42', 42, 'pending');
INSERT INTO outbox (event_id, event_type, payload)
VALUES ('event-42', 'document.ingest', '{"job_id":"job-42"}');
COMMIT;
```

These are teaching fragments; choose UUID or text IDs and JSONB schema deliberately. A relay claims events safely, publishes and retries ambiguously completed publications. Downstream chunk writes can use `(document_id, revision, chunk_index)` uniqueness and deterministic replacement or upsert rules.

For an external payment, email or model call, storing “processed” before the effect risks losing it; storing it after the effect risks duplication after a crash. Prefer the external system's durable idempotency key where available, or a state machine with reconciliation. A model call may still cost money twice even if its final database result is deduplicated.

🗣️ Say it: your ~60-second answer

## Strong answer

“The task can be delivered again. I would use a business operation ID, not assume the Celery task ID prevents execution. If the effect is a database write, I would protect it with a unique constraint and commit the deduplication decision with the effect. For external calls, I would use provider idempotency or reconcile uncertain outcomes. The queue itself cannot atomically commit an external side effect.”

⚠️ Defend it: what breaks and what it costs

## Failure modes

A “processed” marker commits but the effect does not. The effect commits but the marker does not. An idempotency key changes on every retry. A check-then-insert races. A worker overwrites a newer document revision with stale output. Expiring a deduplication marker before possible redelivery allows old work to execute again.

## Trade-offs

Durable deduplication adds storage and transaction logic. Outbox relays add eventual publication latency and monitoring needs. Stage-level checkpoints avoid repeating expensive work but must be tied to input revision and model configuration. Exactly-once business effects can sometimes be achieved within one transactional boundary; do not generalize that claim to the entire distributed workflow.

🧪 Self-test: answer these aloud before moving on

## Follow-up questions

- Why is a Redis `SETNX` marker insufficient for a database update?
- Can outbox publication be duplicated?
- How would you rebuild partially written embeddings?

**🚧 Interview depth ends here.** You are done with this topic when you can answer the ❓ question above *aloud in about 60 seconds*: key takeaway + one example + one failure mode. Rate yourself on the recall card. Saw an unfamiliar term? Click the dotted term for a one-line definition, or press P to park it. Don't open a new tab.

**🔬 Visual cheat sheet (optional): diagram, traps and production rules**

VISUAL CHEAT SHEET **Closing the Dual-Write Gap — Transactional Outbox Pattern & Idempotent Consumer Guard**

**💡 Mental Model:** PostgreSQL and your message broker (Redis/RabbitMQ/Kafka) do **not** share an atomic transaction. If your API route runs `await db.commit()` and then `celery_app.send_task(...)`, there is a deadly **Dual-Write Gap**: (1) If the pod crashes or Redis blips *after* `db.commit()` but *before* `send_task()`, the DB shows `status='queued'` forever while **zero background task ever runs** (Zombie Job). (2) If you call `send_task()` *before* `db.commit()`, the fast Celery worker can wake up and query the DB `2ms` before Postgres finishes committing (`JobNotFound` race) or run on a transaction that rolls back! The **Transactional Outbox Pattern** eliminates both bugs by writing the `Document` row AND an `OutboxEvent` row inside the **exact same ACID database transaction**.

1. **Step 1 (Atomic Local Commit):** Inside one Postgres transaction (`BEGIN ... COMMIT`), insert the domain entity (`documents`) and the event payload (`outbox_events`). Either both exist or neither exists!
2. **Step 2 (Polling Relay with `SKIP LOCKED`):** A lightweight relay worker polls `SELECT ... FROM outbox_events WHERE published_at IS NULL FOR UPDATE SKIP LOCKED`, publishes to Celery/Kafka, and marks `published_at = NOW()`.
3. **Step 3 (Idempotent Consumer):** Because the relay can crash after publishing to the broker before marking `published_at`, the downstream consumer uses a deterministic idempotency key (`ON CONFLICT DO NOTHING` / deterministic vector point IDs) so duplicate deliveries are harmless no-ops.

![Transactional Outbox pattern architecture closing the dual-write gap between PostgreSQL commit and broker publish](../../assets/diagrams/05-queues-celery-idempotency-duplicate-effects-and-the-transactional-outbox-1.svg)

Transactional Outbox Architecture: (1) Domain state and outbox event commit atomically in Postgres, (2) a `SKIP LOCKED` relay publishes events to the broker, and (3) the worker deduplicates via `ON CONFLICT DO NOTHING` and deterministic IDs.

### ✅ When It Shines

- Couples local PostgreSQL state changes and outbox event creation in one atomic database transaction, ensuring at-least-once broker publication when paired with a relay and idempotent consumer deduplication.
- Deterministic vector IDs (`uuid5(NAMESPACE_DNS, f"{tenant_id}:{doc_id}:{model_v}:{chunk_idx}")`) make vector DB upserts naturally idempotent on retry.

### ⚠️ When It Struggles / Traps

- **Random UUIDs in Retryable Tasks:** Using `uuid4()` as the vector point ID or database primary key inside a retryable Celery task inserts duplicate chunks into Qdrant/pgvector every time a task retries!
- Passing a 15MB base64 PDF directly inside the Celery message payload bloats Redis memory and clogs broker serialization—always pass an S3 URI / DB ID (**Claim Check Pattern**).

### 🎯 ~4-YoE Production Rule

- Never dual-write directly to Postgres and a message broker when lost or phantom events are unacceptable: use the **Transactional Outbox** (or `transaction.on_commit` hook + reconciliation sweep) on the producer side, and enforce **Unique Idempotency Keys** on the consumer side.

---
title: "Errors, retries, timeouts and idempotency"
original_id: "2.9"
part: "02-backend-fastapi"
priority: P0
status: todo
last_verified: ""
tags: []
---

# Errors, retries, timeouts and idempotency

## Interview question

The model provider timed out. Should you retry immediately?

## Key takeaway

Timeouts leave uncertainty. Bound retries and make side effects safe before repeating them.

🧩 Understand it

## Concept

A timeout bounds waiting, not necessarily execution. A retry repeats an operation after a failure. Idempotency makes repetition safe in intended effect. These controls must be designed together because an unknown outcome is common in distributed calls.

## How it works

A request may time out after a provider completed work but before the response arrived. Separate connection, read, write, pool-acquisition and overall deadlines where the client supports them. Retry transient failures only within the remaining budget, with capped exponential backoff and jitter. Respect provider retry guidance. An idempotency record can bind a tenant and key to a normalized request hash and operation result, using a uniqueness constraint to coordinate concurrent attempts. Define in-progress, completed, failed and expired states.

## Example

A client sends `POST /ingestions` with key K. The server inserts `(tenant, K, request_hash)` and creates operation O atomically in its database. A repeated identical request returns O. A repeated key with a different payload gets a conflict. Publishing through an outbox closes the database-to-broker gap. Downstream steps still need their own repeat-safe writes; deduplicating the initial request does not make all later side effects safe.

🗣️ Say it: your ~60-second answer

## Strong answer

I first distinguish a connection failure from an unknown completion outcome and check whether repetition has side effects or extra cost. I retry only transient failures within the request deadline, with bounded attempts and jitter. For a user-visible operation, I keep a durable operation identity so the client does not accidentally create multiple jobs. Some model requests may be duplicate-billed even if our final result is deduplicated.

⚠️ Defend it: what breaks and what it costs

## Failure modes

Every service retries independently and creates a retry storm. A timeout starts only after pool acquisition. The idempotency key is stored after the side effect. A key is global across tenants. A circuit breaker opens on user validation failures instead of dependency-health failures. Error responses disclose internals.

## Trade-offs

Retries improve transient success but increase load and tail latency. Long idempotency retention costs storage; short retention permits later duplicates. Return a stable operation ID for durable work and document retention and replay semantics.

🧪 Self-test: answer these aloud before moving on

## Follow-up questions

Why is jitter useful? Which 4xx errors are retryable? Can cancellation roll back remote work? How long should idempotency keys live? How do concurrent duplicate requests behave?

**🚧 Interview depth ends here.** You are done with this topic when you can answer the ❓ question above *aloud in about 60 seconds*: key takeaway + one example + one failure mode. Rate yourself on the recall card. Saw an unfamiliar term? Click the dotted term for a one-line definition, or press P to park it. Don't open a new tab.

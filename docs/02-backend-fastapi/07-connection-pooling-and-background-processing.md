---
title: "Connection pooling and background processing"
original_id: "2.7"
part: "02-backend-fastapi"
priority: P0
status: todo
last_verified: ""
tags: []
---

# Connection pooling and background processing

## Interview question

Why not put every long-running operation into FastAPI BackgroundTasks?

## Key takeaway

Pool capacity is per process unless deliberately centralized. Durable work needs durable ownership and repeat-safe execution.

🧩 Understand it

## Concept

A pool reuses expensive network connections and limits active dependency work. A background mechanism separates request completion from later processing. In-process response background tasks and durable queued jobs have different reliability guarantees.

## How it works

A connection pool lends a connection, performs work and receives it back after cleanup. Requests wait when capacity is occupied, so pool acquisition time is part of latency. Build pools and HTTP clients during application lifespan, usually once per worker. A FastAPI background task runs after the response through the application process; process termination can lose the work. A broker-backed job gives persistence and redelivery according to broker and worker configuration, but requires idempotency.

## Example

A lightweight best-effort event may use `BackgroundTasks`. A paid document extraction should persist a job and publish to Celery, returning an operation ID. Workers store status in UTC and write results durably. If the database commit and queue publication must agree, use an outbox pattern rather than pretending those independent writes are one transaction.

🗣️ Say it: your ~60-second answer

## Strong answer

It does not provide durable job storage or recovery if the API process dies. It also shares the service's resources. I use it for short work where losing execution is acceptable, or where another mechanism can reconstruct it. For important extraction or ingestion, I use a persistent job record and queue, with retries, idempotency and observable status.

⚠️ Defend it: what breaks and what it costs

## Failure modes

Eight workers each create a pool sized 30, exceeding a database's practical budget. An open transaction occupies a connection during an LLM call. An in-process task disappears during a rolling deployment. Queue publication succeeds but the client retries because the HTTP response was lost.

## Trade-offs

Large pools reduce local waiting until they overwhelm the dependency. Small pools protect dependencies but require clear overload behavior. Durable queues add operational work but make long operations recoverable. See Parts 3 and 5 for canonical mechanisms.

🧪 Self-test: answer these aloud before moving on

## Follow-up questions

How many database connections exist with eight workers? What happens when a task runs twice? How do you close HTTP clients? How would you recover a job committed but never published?

**🚧 Interview depth ends here.** You are done with this topic when you can answer the ❓ question above *aloud in about 60 seconds*: key takeaway + one example + one failure mode. Rate yourself on the recall card. Saw an unfamiliar term? Click the dotted term for a one-line definition, or press P to park it. Don't open a new tab.

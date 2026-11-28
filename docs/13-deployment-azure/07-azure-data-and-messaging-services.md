---
title: "Azure data and messaging services"
original_id: "11.7"
part: "13-deployment-azure"
priority: unset
status: todo
last_verified: ""
tags: []
---

# Azure data and messaging services

## Interview question

“Why do you still need idempotency with Service Bus?”

## Key takeaway

Use PostgreSQL for authoritative application state, object storage for files, messaging for durable handoff and Redis for explicitly defined cache/coordination roles. Verify Redis migration and broker compatibility details.

🧩 Understand it

## Concept

Compute runs code; durable storage and messaging preserve business state across failures. Match the service to its delivery and data guarantees rather than treating every managed service as interchangeable.

## How it works

**Azure Database for PostgreSQL Flexible Server** provides managed PostgreSQL. Use it for documents, versions, jobs, users, permissions and application transactions. The pgvector extension supports vector search alongside relational data; supported extension versions and configuration are service-specific. Configure backups, availability and pooling for the selected SKU/region. High availability is not the same as a verified point-in-time restore procedure. A read replica can lag; do not use it for a read that requires a just-committed permission revocation.

**Azure Blob Storage** holds originals and derived files economically. Access through scoped identity and short-lived access mechanisms where needed. Define retention, versioning and deletion behavior. Object storage plus metadata references is usually better than placing large file bodies in queue messages.

**Azure Service Bus** supplies managed queues and topics/subscriptions. In Peek-Lock mode, a receiver processes under a temporary lock, then completes the message after durable success. Abandonment or lock expiry can lead to redelivery. Renew locks for longer processing and bound renewal time. A completion failure after business success can still produce duplicates, so consumers need idempotency. Dead-letter subqueues hold failed/undeliverable messages; inspect and explicitly remove or replay them after correcting the cause. Do not equate broker duplicate detection with exactly-once business effects.

Service Bus is not automatically a drop-in Redis/RabbitMQ broker replacement for every Celery deployment. Celery broker transport support and semantics depend on Kombu/transport versions. For a new Service Bus design, an SDK-based consumer or Functions trigger may be clearer. For an existing Celery application, verify the transport, dependencies, supported features and failure behavior before choosing it. See Part 5 for canonical Celery semantics.

**Azure Cache for Redis** is a requested historical service name. Official guidance now directs migration to **Azure Managed Redis**. As checked on 15 October 2026, Azure Cache for Redis Enterprise/Enterprise Flash retirement is 31 March 2027, and Basic/Standard/Premium retirement is 30 September 2028. Creation restrictions and migration details can change; verify the current FAQ for a real environment. For a new design, evaluate Azure Managed Redis and validate client, clustering, authentication and command compatibility. Cache contents must remain reconstructible unless the application explicitly designs stronger durability.

## Example

A document upload creates a PostgreSQL record and outbox entry. A publisher sends its reference to Service Bus. A worker reads the Blob, produces an unpublished vector version, records completion, and settles the message. If settlement fails, a second delivery finds the committed run and avoids repeating costly work. Redis may cache safe metadata; it is not the authoritative ingestion ledger.

🗣️ Say it: your ~60-second answer

## Strong answer

“The worker can commit business work and then lose the lock or fail to complete the message. The message may be delivered again. I would identify the operation with a stable business ID and use durable constraints or state transitions to avoid duplicate effects. Broker duplicate detection addresses particular duplicate sends, not every possible repeat of business processing.”

⚠️ Defend it: what breaks and what it costs

## Failure modes

Redelivery duplicates writes. Immediate abandon creates a hot retry loop. A DLQ grows unnoticed. A storage object is deleted before its queued reference is processed. Redis cluster/client mismatch breaks multi-key operations. A backup exists but restore has never been tested. A stale replica returns old permissions.

## Trade-offs

Managed services reduce infrastructure work but retain application-level consistency responsibilities. PostgreSQL plus pgvector simplifies data management; a separate search service may offer needed retrieval features and independent scaling. Durable queues improve recovery while introducing eventual processing and duplicate-delivery handling.

🧪 Self-test: answer these aloud before moving on

## Follow-up questions

How do you handle a lock expiring during OCR? What is in the dead-letter queue? How do you restore PostgreSQL? Can a cache be a source of truth?

**🚧 Interview depth ends here.** You are done with this topic when you can answer the ❓ question above *aloud in about 60 seconds*: key takeaway + one example + one failure mode. Rate yourself on the recall card. Saw an unfamiliar term? Click the dotted term for a one-line definition, or press P to park it. Don't open a new tab.

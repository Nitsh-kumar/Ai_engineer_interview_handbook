# Part 5 — Celery, Queues and Background Processing

## About this part

The central question is not “does Celery run asynchronously?” It is “which component owns the job at each moment, and what survives if that component disappears?” Examples are illustrative and use UTC schedules. Broker, transport, worker-pool and version choices change failure behavior.

## Topics

- [Why queues exist and Celery's architecture](01-why-queues-exist-and-celery-s-architecture.md) — Celery moves execution out of the request. Durable acceptance, business progress and result tracking still require explicit design. 🧩 Understand it
- [Acknowledgment, late acknowledgment and exact crash cases](02-acknowledgment-late-acknowledgment-and-exact-crash-cases.md) — Acknowledgment governs message ownership, not business correctness. Name the failed process and the exact point of failure before predicting redelivery. 🧩 Understand it
- [Retry, backoff, timeouts and poison messages](03-retry-backoff-timeouts-and-poison-messages.md) — Retry only a named recoverable condition, under a deadline. Poison work needs quarantine and diagnosis, not infinite optimism. 🧩 Understand it
- [Idempotency, duplicate effects and the transactional outbox](04-idempotency-duplicate-effects-and-the-transactional-outbox.md) — Expect duplicate attempts. Make the effect safe at its own commit boundary, and use an outbox when a committed job must eventually be published. 🧩 Understand it
- [Redis versus RabbitMQ, visibility timeout and broker durability](05-redis-versus-rabbitmq-visibility-timeout-and-broker-durability.md) — Specify the transport, queue durability, publication guarantee and redelivery trigger. Then test those claims by interrupting real components. 🧩 Understand it
- [Concurrency, scheduling, priority and when not to use Celery](06-concurrency-scheduling-priority-and-when-not-to-use-celery.md) — Scale against the slowest dependency. Separate workload classes, schedule by durable identity and choose Celery for bounded distributed tasks rather than every form of concurrency. 🧩 Understand it

## Operational rehearsal

Before describing a queue as reliable, rehearse a producer losing its publication response, a whole worker being killed, a child being killed, a broker disconnect during a running task, task duration exceeding visibility limits, a poison input, duplicate publication and result-backend failure. Observe both transport state and the durable business job record. A passing test means the final business effect and recovery time match the stated requirement, not merely that a worker log eventually says SUCCESS.

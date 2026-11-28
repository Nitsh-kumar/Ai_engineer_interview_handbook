---
title: "Concurrency, scheduling, priority and when not to use Celery"
original_id: "5.6"
part: "05-queues-celery"
priority: P0
status: todo
last_verified: ""
tags: []
---

# Concurrency, scheduling, priority and when not to use Celery

## Interview question

“How do you keep a large ingestion job from delaying interactive tasks?”

## Key takeaway

Scale against the slowest dependency. Separate workload classes, schedule by durable identity and choose Celery for bounded distributed tasks rather than every form of concurrency.

🧩 Understand it

## Concept

Concurrency is how many tasks can make progress together. Celery worker pools determine execution behavior. Scheduling determines when work becomes eligible; priority influences which eligible work is delivered first. None guarantees completion at an exact instant.

## How it works

The prefork pool uses processes and is a common default. Threads or cooperative pools suit some I/O workloads but differ in blocking behavior and feature support, including time-limit behavior. Prefetch reserves work ahead of execution. A large prefetch can let one worker hold long tasks while another is idle. Prefetch controls and newer transport-specific options are version-dependent; setting a multiplier to one does not mean every possible configuration reserves exactly one total task.

Celery beat publishes periodic tasks. Normally run one scheduler for a schedule unless using a scheduler design that safely coordinates multiple instances. Periodic tasks can overlap when a run exceeds its interval. ETA/countdown tasks can be reserved in worker memory and interact badly with long broker timeouts; use appropriate durable scheduling for distant-future work.

## Example

Route short notifications, CPU-heavy parsing and quota-limited embedding to separate queues. Give each a capacity budget. A thousand workers cannot overcome a provider limit of ten concurrent requests; they can merely create more waiting and retries. For CPU-bound Python work, processes provide parallelism, but memory consumption increases with concurrency.

A midnight UTC reconciliation job should record which reporting window it handles. If it starts late or is replayed, its window identity still prevents duplicate billing. Do not derive its business period solely from the worker's current wall-clock time.

🗣️ Say it: your ~60-second answer

## Strong answer

“I would separate queues and worker capacity for different latency classes, limit prefetch for long work and bound task size. Broker priority alone is insufficient because work already reserved or executing is not preempted. I would monitor oldest-job age and provider saturation. I would also prevent periodic jobs from overlapping and use UTC with explicit business-window IDs.”

⚠️ Defend it: what breaks and what it costs

## Failure modes

Duplicate schedulers publish duplicate periodic tasks. A scheduled task overlaps itself. A high-priority message waits behind work already prefetched. A cooperative pool calls a blocking library and stalls many tasks. More workers exhaust database connections or provider quotas. A task waits synchronously for another task in the same saturated pool and deadlocks progress.

## Trade-offs

Separate queues provide stronger workload isolation than priority alone but require capacity planning. Smaller tasks improve retry granularity while increasing coordination overhead. Celery is a poor fit for hard real-time execution, a simple inline operation, or a complex durable workflow requiring rich replay and orchestration semantics beyond what the team is prepared to build. Consider a managed queue plus workers, a durable workflow engine, or ordinary request processing based on the requirement.

🧪 Self-test: answer these aloud before moving on

## Follow-up questions

- How does priority differ across Redis and RabbitMQ transports?
- Why can adding concurrency make throughput worse?
- What if beat starts twice during a deployment?

**🚧 Interview depth ends here.** You are done with this topic when you can answer the ❓ question above *aloud in about 60 seconds*: key takeaway + one example + one failure mode. Rate yourself on the recall card. Saw an unfamiliar term? Click the dotted term for a one-line definition, or press P to park it. Don't open a new tab.

---
title: "Redis versus RabbitMQ, visibility timeout and broker durability"
original_id: "5.5"
part: "05-queues-celery"
priority: P0
status: todo
last_verified: ""
tags: []
---

# Redis versus RabbitMQ, visibility timeout and broker durability

## Interview question

“Would you pick Redis or RabbitMQ for production ingestion?”

## Key takeaway

Specify the transport, queue durability, publication guarantee and redelivery trigger. Then test those claims by interrupting real components.

🧩 Understand it

## Concept

Redis transport and RabbitMQ deliver Celery messages using different mechanisms. Redis offers operational simplicity in some stacks; RabbitMQ provides native message-broker acknowledgments and routing. Neither product name alone specifies the durability of a Celery deployment.

## How it works

Redis transport uses a visibility timeout for reserved, unacknowledged messages. If that period expires before acknowledgment, a message can become available again while its original task still runs. Raising the timeout can reduce premature redelivery but delays recovery after a genuinely lost worker. Celery 5.6 Redis documentation describes a default one-hour timeout and coordinated settings for broker transport, backend transport and application visibility timeout when overriding it. Verify the exact installed version and all applications sharing the broker.

RabbitMQ requeues unacknowledged deliveries after connection/channel loss. Durable queues, persistent messages, publisher confirmation and suitable replicated queue types address different failure points. RabbitMQ also has a consumer acknowledgment timeout: long-running unacknowledged Celery tasks can violate broker policy and cause channel closure. Check queue type and broker configuration rather than assuming tasks may run indefinitely.

## Example

A 90-minute late-acknowledged task with a one-hour Redis visibility timeout can run twice concurrently after the timeout. A 24-hour timeout avoids that threshold but can leave genuinely lost work unavailable for many hours. Split ingestion into bounded stages, checkpoint progress and set a timeout appropriate to the longest reserved execution or ETA behavior.

🗣️ Say it: your ~60-second answer

## Strong answer

“I would compare failure requirements and operational support. Redis can be sufficient with isolated memory, suitable persistence and carefully chosen visibility timeout. RabbitMQ fits richer routing and broker-native acknowledgment requirements, but durable replicated queues and publisher confirmation still need configuration. In both cases I would test broker restarts, ambiguous publish results, connection loss and recovery with idempotent consumers.”

⚠️ Defend it: what breaks and what it costs

## Failure modes

Redis memory pressure removes required transport state under an unsafe policy. A broker acknowledges publication before the durability level you assumed. A task exceeds visibility or consumer timeout. All applications share a Redis instance with inconsistent timeout settings. Retry after an uncertain publish duplicates jobs. A result-backend key expires and is mistaken for evidence the task never ran.

## Trade-offs

Redis may reduce the number of technologies to operate but can couple caches, queues and results dangerously if not isolated. RabbitMQ adds broker-specific operational knowledge and richer queue choices. Long visibility values trade faster duplicate avoidance for slower failure recovery; task decomposition often improves both.

🧪 Self-test: answer these aloud before moving on

## Follow-up questions

- What changes if Redis evicts broker keys?
- Is a Redis result backend subject to the same job recovery logic as the broker?
- How does a RabbitMQ consumer timeout affect a long late-ack task?

**🚧 Interview depth ends here.** You are done with this topic when you can answer the ❓ question above *aloud in about 60 seconds*: key takeaway + one example + one failure mode. Rate yourself on the recall card. Saw an unfamiliar term? Click the dotted term for a one-line definition, or press P to park it. Don't open a new tab.

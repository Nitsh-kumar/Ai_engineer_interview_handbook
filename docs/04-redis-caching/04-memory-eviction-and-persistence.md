---
title: "Memory, eviction and persistence"
original_id: "4.4"
part: "04-redis-caching"
priority: P2
status: todo
last_verified: ""
tags: []
---

# Memory, eviction and persistence

## Interview question

“Is Redis safe for durable application data?”

## Key takeaway

Choose eviction based on whether losing a key is acceptable. Choose persistence based on the amount of acknowledged state you can afford to lose.

🧩 Understand it

## Concept

Eviction removes keys to honor a configured memory policy. Expiry removes keys because their lifetime elapsed. Persistence stores recoverable state on disk. These are separate mechanisms: a durable key can still be evicted, and a non-expired key can disappear through eviction.

## How it works

Policies may target all keys or only keys with expiry, and approximate recency or frequency. `noeviction` causes memory-growing writes to fail instead of automatically removing keys. RDB snapshots record point-in-time state. AOF records writes and uses a configured fsync policy; its durability window depends on that policy and failure conditions. Replication and persistence buffers also need memory headroom.

## Example

A response cache can use an appropriate all-keys eviction policy because misses are recoverable. A Redis instance holding Celery broker messages should not casually share that eviction policy: removing queue-related keys can destroy transport state or pending work. Isolate roles and define recovery objectives. A separate logical database number does not create a separate memory or failure boundary.

🗣️ Say it: your ~60-second answer

## Strong answer

“It depends on persistence, replication, acknowledgment requirements and the acceptable loss window. I would inspect the actual managed-service guarantees and configuration. AOF with periodic fsync can still lose recent writes. Replication alone is not a backup, and noeviction prevents silent cache-style removal but can make writes fail when memory is full. For critical business facts, PostgreSQL may remain the simpler authoritative choice.”

⚠️ Defend it: what breaks and what it costs

## Failure modes

Snapshot-only recovery loses changes since the last snapshot. AOF disk exhaustion compromises persistence. Fork-based persistence work increases memory pressure. A restart creates a cold-cache surge. An eviction policy silently removes sessions or queue state that the application expected to survive. `noeviction` errors are ignored and the application reports a write that never happened.

## Trade-offs

More frequent durability work increases disk activity and may affect latency. Less persistence is reasonable for a fully rebuildable cache, if cold recovery is controlled. Cache and broker isolation costs more resources but prevents a cache workload from consuming required job state.

🧪 Self-test: answer these aloud before moving on

## Follow-up questions

- What does a snapshot omit after a crash?
- Why might memory use exceed the eviction threshold?
- What happens if the broker shares a cache's eviction policy?

**🚧 Interview depth ends here.** You are done with this topic when you can answer the ❓ question above *aloud in about 60 seconds*: key takeaway + one example + one failure mode. Rate yourself on the recall card. Saw an unfamiliar term? Click the dotted term for a one-line definition, or press P to park it. Don't open a new tab.

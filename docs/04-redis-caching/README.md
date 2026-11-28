# Part 4 — Redis and Caching

## About this part

Redis can serve several roles: disposable cache, session store, coordination service, broker or result backend. State the role before discussing guarantees. Losing a cached document title and losing a queued ingestion job have very different consequences. Commands below illustrate common Redis Open Source behavior; managed products can differ.

## Topics

- [Why Redis exists and how its data structures fit](01-why-redis-exists-and-how-its-data-structures-fit.md) — Choose a Redis structure for a specific operation, and distinguish disposable acceleration from required application state. 🧩 Understand it
- [Cache-aside, write-through, write-behind and invalidation](02-cache-aside-write-through-write-behind-and-invalidation.md) — Define what may be stale and for how long. Cache correctness depends on key scope, invalidation races and source-of-truth ownership. 🧩 Understand it
- [TTL, stampedes, penetration and hot keys](03-ttl-stampedes-penetration-and-hot-keys.md) — Protect the source when the cache is cold. TTL alone does not control the work caused by a miss. 🧩 Understand it
- [Memory, eviction and persistence](04-memory-eviction-and-persistence.md) — Choose eviction based on whether losing a key is acceptable. Choose persistence based on the amount of acknowledged state you can afford to lose. 🧩 Understand it
- [Replication, clustering and failure behavior](05-replication-clustering-and-failure-behavior.md) — Plan for missing, stale and ambiguously written data. Test client behavior during failover, not just healthy-state throughput. 🧩 Understand it
- [Distributed locks, rate limits and sessions](06-distributed-locks-rate-limits-and-sessions.md) — Use Redis coordination to control work, and enforce business correctness where the effect is committed. Choose outage behavior explicitly. 🧩 Understand it

---
title: "TTL, stampedes, penetration and hot keys"
original_id: "4.3"
part: "04-redis-caching"
priority: unset
status: todo
last_verified: ""
tags: []
---

# TTL, stampedes, penetration and hot keys

## Interview question

“Why did model cost spike at exactly 10 a.m.?”

## Key takeaway

Protect the source when the cache is cold. TTL alone does not control the work caused by a miss.

🧩 Understand it

## Concept

TTL expires a key after a duration. A cache stampede occurs when many callers rebuild the same missing value. Cache penetration is repeated lookup of values absent from both cache and source. A hot key receives disproportionate traffic and can overload a shard even when overall memory is available.

## How it works

Expiry is enforced through lazy checks and active expiry work, rather than one dedicated timer per key. Many identical TTLs can align expirations. Jitter spreads them. Single-flight coordination allows one caller to rebuild while others wait briefly or receive stale data. Negative caching stores an explicit short-lived absence result. Stale-while-revalidate serves a previously valid value while refreshing in the background, where the freshness contract permits it.

## Example

A popular policy document summary takes eight seconds to generate. If its key expires while 300 requests arrive, naive cache-aside can launch 300 model calls. Use one bounded refresh claim, retain a stale answer within an explicit stale window, and apply request admission limits. If no stale answer exists, callers can receive a job status rather than all launching generation.

For nonexistent IDs, cache an absence sentinel briefly, after checking authorization and ID validity. Distinguish that sentinel from Redis unavailability and database timeout.

🗣️ Say it: your ~60-second answer

## Strong answer

“I would correlate the spike with cache expiry, deployments and traffic. Simultaneous expiration can fan one logical refresh into many expensive calls. I would add TTL jitter and single-flight refresh, then check whether tenant-scoped keys reduce sharing too far or unsafe global sharing hides a data leak. I would also set an upstream cost and concurrency limit so a cache issue cannot create unlimited generation work.”

⚠️ Defend it: what breaks and what it costs

## Failure modes

Negative caching hides a newly created object until expiry. A refresh lock outlives its owner or expires too early. Every waiting request repeatedly polls Redis and creates a second overload. An expensive missing ID bypasses caches repeatedly. A “serve stale” policy serves revoked access or obsolete financial information.

## Trade-offs

Long TTLs improve hit rate but increase staleness. Short TTLs increase source work. Single-flight reduces duplication but creates a waiting dependency. Replicated local caches can reduce hot-key read load but add invalidation complexity. Request coalescing must have bounded waits and safe fallback.

🧪 Self-test: answer these aloud before moving on

## Follow-up questions

- What if the refresh owner crashes?
- Why does sharding not fix one hot key automatically?
- When is stale data unsafe to serve?

**🚧 Interview depth ends here.** You are done with this topic when you can answer the ❓ question above *aloud in about 60 seconds*: key takeaway + one example + one failure mode. Rate yourself on the recall card. Saw an unfamiliar term? Click the dotted term for a one-line definition, or press P to park it. Don't open a new tab.

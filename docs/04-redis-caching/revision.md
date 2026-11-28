## Redis / Celery — 12 questions

<a id="q-102"></a>1. **How do you choose a Redis structure?**

→ <a id="ans-q-102"></a>Strings for cached values/counters; hashes for fields; sets for membership; sorted sets for ordering/windows; streams versus ephemeral Pub/Sub.

<a id="q-103"></a>2. **How does cache-aside become stale?**

→ <a id="ans-q-103"></a>Miss/refill and write-invalidation race; TTL bounds lifetime; tenant/versioned keys; authoritative read for sensitive freshness.

<a id="q-104"></a>3. **Stampede, penetration and hot key?**

→ <a id="ans-q-104"></a>Concurrent refresh, absent-key traffic, skewed load; single-flight, jitter, negative caching and bounded fallback.

<a id="q-105"></a>4. **Expiry, eviction and persistence?**

→ <a id="ans-q-105"></a>Lifetime versus memory removal versus recovery; noeviction errors; RDB/AOF loss windows; isolate broker state from caches.

<a id="q-106"></a>5. **Can Redis locks ensure an effect runs once?**

→ <a id="ans-q-106"></a>SET NX lease plus owner-checked release; expiry/pauses and failover; fencing or durable idempotency at effect boundary.

<a id="q-112"></a>11. **Why implement LLM RPM+TPM rate limiting as a single Redis Lua script?**

→ <a id="ans-q-112"></a>Redis executes Lua atomically on a single thread, preventing race conditions between reading current token balance and deducting reserved tokens across 50 API pods.

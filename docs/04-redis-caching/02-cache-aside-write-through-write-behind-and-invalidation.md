---
title: "Cache-aside, write-through, write-behind and invalidation"
original_id: "4.2"
part: "04-redis-caching"
priority: unset
status: todo
last_verified: ""
tags: []
---

# Cache-aside, write-through, write-behind and invalidation

## Interview question

“How do you keep a cached document status consistent?”

## Key takeaway

Define what may be stale and for how long. Cache correctness depends on key scope, invalidation races and source-of-truth ownership.

🧩 Understand it

## Concept

Cache-aside reads the cache first, then reads the source on a miss and populates the cache. Write-through updates the cache as part of the application's write path through a caching layer. Write-behind accepts a cached change and persists it later. These patterns describe coordination; naming a pattern does not solve distributed atomicity.

## How it works

In a typical cache-aside write, commit the source change and invalidate the affected cache key. Future readers refill it. Updating the database and cache cannot usually happen in one atomic transaction. TTL bounds how long a cached value may survive without refresh, but does not guarantee immediate freshness after a write. Versioned keys separate incompatible schemas and revisions.

## Example

```python
def load_document(tenant_id, document_id):
    key = f"document:v3:{tenant_id}:{document_id}"
    cached = cache.get(key)
    if cached is not None:
        return decode(cached)
    value = database.load_authorized_document(tenant_id, document_id)
    if value is not None:
        cache.set(key, encode(value), ex=120)
    return value
```

Authorization must apply on cache hits too, either before reading or through a cache design that safely scopes and validates access. Tenant ID alone does not capture every document permission change.

A stale refill race: reader A loads old data; writer B commits new data and deletes the cache; A then writes its old result into the cache. Solutions depend on requirements: short TTL, version checks, transactional change events, or avoiding cache for sensitive reads. “Delete after commit” alone does not eliminate this race.

🗣️ Say it: your ~60-second answer

## Strong answer

“I would first define acceptable staleness. For a status that tolerates a few seconds, cache-aside with invalidation and a short TTL may be sufficient. I would include tenant and schema version in keys, and consider document revision for generated results. If freshness affects authorization or billing, I would prefer an authoritative read or a version-validated design rather than claim that a dual write is atomic.”

⚠️ Defend it: what breaks and what it costs

## Failure modes

A shared key omits tenant scope. A prompt cache omits model version or generation parameters. Write-behind loses acknowledged changes when volatile state fails. Invalidation misses a derived list or count. A timeout is treated as a cached “not found.” Privacy-sensitive content outlives its retention period because the cache was omitted from deletion workflows.

## Trade-offs

Cache-aside is simple and keeps the source independent, but misses add latency. Write-through can improve warm reads but increases write-path coupling. Write-behind improves write latency while introducing loss and reconciliation risk. Use it only with durable buffering and recovery appropriate to the data.

🧪 Self-test: answer these aloud before moving on

## Follow-up questions

- What if database commit succeeds but cache deletion fails?
- Can deletion before commit make stale data reappear?
- How would you cache an LLM answer safely across tenants?

**🚧 Interview depth ends here.** You are done with this topic when you can answer the ❓ question above *aloud in about 60 seconds*: key takeaway + one example + one failure mode. Rate yourself on the recall card. Saw an unfamiliar term? Click the dotted term for a one-line definition, or press P to park it. Don't open a new tab.

**🔬 Visual cheat sheet (optional): diagram, traps and production rules**

VISUAL CHEAT SHEET **Taming the Stampede — Cache-Aside, Single-Flight Coalescing & Delete-vs-Update Races**

**💡 Mental Model:** In **Cache-Aside**, the application checks Redis first, falls back to PostgreSQL/LLM on a miss, and populates Redis with a TTL. That works great until a hot key (e.g., global system prompt config or popular RAG query) expires while 500 concurrent requests arrive: all 500 see a cache miss simultaneously and stampede your database or LLM API (**Thundering Herd**)! Even worse, if a writer updates Postgres and then *overwrites* the cache key, two concurrent writers can execute out-of-order (`DB(A) -> DB(B) -> Cache(B) -> Cache(A)`), leaving stale data in Redis until TTL expiry.

1. **Step 1 (Delete, Don't Overwrite on Write):** When updating PostgreSQL, commit the DB transaction first, then `DEL` the Redis key (rather than `SET`) so the next reader lazily loads the latest truth.
2. **Step 2 (Jittered TTLs):** Never assign `ttl = 3600` to 10,000 keys hydrated in a batch; add random jitter (`3600 + random.randint(-300, 300)`) so they don't expire at the exact same millisecond.
3. **Step 3 (Single-Flight / Lock Coalescing):** On a cache miss for an expensive key, acquire a per-key `asyncio.Lock` (or Redis lock) so **1** worker computes/fetches the result while the other 499 wait and share the freshly cached value.

![Cache-Aside pattern with Single-Flight stampede protection and write invalidation ordering](../../assets/diagrams/04-redis-caching-cache-aside-write-through-write-behind-and-invalidation-1.svg)

Left: Single-Flight coalescing ensures that when a hot key expires under 200 concurrent requests, only 1 leader queries the database/LLM while 199 followers share the result. Right: Invalidate via `DEL` after DB commit and protect against stampede, avalanche, and penetration.

### ✅ When It Shines

- **Deterministic Embedding Cache:** Keying Redis by `emb:{model_name}:v1:{sha256(normalized_text)}` cuts repeat query embedding latency from `80ms` to `0.5ms` and saves API cost.
- **Negative Caching:** Caching a sentinel `"__NULL__"` with a short 30–60s TTL stops malicious/buggy requests for non-existent IDs from hammering PostgreSQL.

### ⚠️ When It Struggles / Traps

- **Semantic Cache Cross-Tenant Leak:** Returning a cached LLM answer based purely on vector similarity (`cosine > 0.94`) without scoping the cache partition by `tenant_id` and `rbac_role_hash` leaks private data across customers!
- Using `Write-Behind` (async Redis-to-DB flush) for billing or user records risks permanent data loss if the Redis node crashes before flushing.

### 🎯 ~4-YoE Production Rule

- Always namespace cache keys with schema/model version (`tenant:model:v2:hash`), add `±10%` random jitter to every TTL, and wrap expensive cache-miss recomputations in a single-flight lock with double-check after lock acquisition.

---
title: "Distributed locks, rate limits and sessions"
original_id: "4.6"
part: "04-redis-caching"
priority: unset
status: todo
last_verified: ""
tags: []
---

# Distributed locks, rate limits and sessions

### Production Code: Atomic Redis Lua Dual Token-Bucket Rate Limiter (LLM RPM + TPM)

```python
import math
from dataclasses import dataclass
from fastapi import HTTPException
from redis.asyncio import Redis

# Runs atomically inside Redis: refills both RPM and TPM buckets using Redis server clock,
# and only deducts if BOTH request and token budgets are available.
DUAL_BUCKET_LUA = """
local key = KEYS[1]
local rpm_cap = tonumber(ARGV[1])
local rpm_rate = tonumber(ARGV[2])   -- requests refilled per millisecond
local tpm_cap = tonumber(ARGV[3])
local tpm_rate = tonumber(ARGV[4])   -- tokens refilled per millisecond
local req_cost = tonumber(ARGV[5])
local tok_cost = tonumber(ARGV[6])
local ttl_ms = tonumber(ARGV[7])

local t = redis.call('TIME')
local now_ms = tonumber(t[1]) * 1000 + math.floor(tonumber(t[2]) / 1000)

local data = redis.call('HMGET', key, 'req_tokens', 'tok_tokens', 'last_ms')
local req_tokens = tonumber(data[1])
local tok_tokens = tonumber(data[2])
local last_ms = tonumber(data[3])

if req_tokens == nil then
    req_tokens = rpm_cap
    tok_tokens = tpm_cap
    last_ms = now_ms
else
    local elapsed = math.max(0, now_ms - last_ms)
    req_tokens = math.min(rpm_cap, req_tokens + elapsed * rpm_rate)
    tok_tokens = math.min(tpm_cap, tok_tokens + elapsed * tpm_rate)
    last_ms = now_ms
end

if req_cost > rpm_cap or tok_cost > tpm_cap then
    return {-1, math.floor(req_tokens), math.floor(tok_tokens), -1}
end
if req_tokens >= req_cost and tok_tokens >= tok_cost then
    req_tokens = req_tokens - req_cost
    tok_tokens = tok_tokens - tok_cost
    redis.call('HMSET', key, 'req_tokens', req_tokens, 'tok_tokens', tok_tokens, 'last_ms', last_ms)
    redis.call('PEXPIRE', key, ttl_ms)
    return {1, math.floor(req_tokens), math.floor(tok_tokens), 0}
else
    redis.call('HMSET', key, 'req_tokens', req_tokens, 'tok_tokens', tok_tokens, 'last_ms', last_ms)
    redis.call('PEXPIRE', key, ttl_ms)
    local wait_req = (req_cost > req_tokens) and ((req_cost - req_tokens) / rpm_rate) or 0
    local wait_tok = (tok_cost > tok_tokens) and ((tok_cost - tok_tokens) / tpm_rate) or 0
    local retry_ms = math.ceil(math.max(wait_req, wait_tok))
    return {0, math.floor(req_tokens), math.floor(tok_tokens), retry_ms}
end
"""

@dataclass(slots=True)
class RateLimitResult:
    allowed: bool
    remaining_requests: int
    remaining_tokens: int
    retry_after_sec: int

class LLMRateLimiter:
    def __init__(self, redis: Redis, rpm_limit: int = 60, tpm_limit: int = 120_000) -> None:
        self.redis = redis
        self.rpm_limit = rpm_limit
        self.tpm_limit = tpm_limit
        self._script = self.redis.register_script(DUAL_BUCKET_LUA)

    async def acquire(self, tenant_id: str, estimated_tokens: int) -> RateLimitResult:
        key = f"rl:{{{tenant_id}}}:llm"  # Hash-tag safe for Redis Cluster
        res = await self._script(
            keys=[key],
            args=[
                self.rpm_limit,
                self.rpm_limit / 60_000.0,
                self.tpm_limit,
                self.tpm_limit / 60_000.0,
                1,
                max(1, estimated_tokens),
                120_000,
            ],
        )
        if estimated_tokens <= 0 or estimated_tokens > self.tpm_limit:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid or oversized token estimate ({estimated_tokens}); max bucket capacity is {self.tpm_limit}.",
            )
        allowed, rem_req, rem_tok, retry_ms = (int(x) for x in res)
        retry_sec = math.ceil(retry_ms / 1000.0)
        if allowed <= 0:
            raise HTTPException(
                status_code=429,
                detail="LLM rate limit exceeded (RPM/TPM)",
                headers={
                    "Retry-After": str(max(1, retry_sec)),
                    "X-RateLimit-Remaining-Requests": str(rem_req),
                    "X-RateLimit-Remaining-Tokens": str(rem_tok),
                },
            )
        return RateLimitResult(True, rem_req, rem_tok, 0)
```

## Interview question

“Can a Redis lock guarantee that a payment runs once?”

## Key takeaway

Use Redis coordination to control work, and enforce business correctness where the effect is committed. Choose outage behavior explicitly.

🧩 Understand it

## Concept

A distributed lock coordinates competing processes. A rate limiter controls accepted work over time. A session store shares login state across API workers. All three use short-lived shared state, but they have different correctness and availability requirements.

## How it works

A basic Redis lock uses a unique owner token and `SET key token NX PX duration`. Release must atomically check that token before deleting; unconditional deletion can remove a newer owner's lock. A lease can expire while a paused owner still runs. For correctness-sensitive writes, a monotonically increasing fencing token enforced by the protected resource can reject stale owners; a random Redis ownership token alone does not provide fencing.

Rate limiting may use a fixed window, sliding window or token bucket. Read-modify-write steps should run atomically through appropriate scripting or transactions. Fixed windows permit bursts around boundaries. Sessions need cryptographically strong IDs, expiry, revocation and secure transport and cookie settings.

## Example

```lua
-- Compare-and-delete release; KEYS[1] is the lock, ARGV[1] the token.
if redis.call('GET', KEYS[1]) == ARGV[1] then
  return redis.call('DEL', KEYS[1])
end
return 0
```

An LLM API limiter may budget both requests and estimated tokens per tenant. A request counter alone does not protect model-token quotas. Reserve estimated work, reconcile actual usage and define behavior when the limiter cannot be reached.

🗣️ Say it: your ~60-second answer

## Strong answer

“No. A worker can pause past lease expiry, or complete the payment before losing the response. I would enforce a durable operation key and use the payment provider's idempotency facility. A Redis lock may reduce duplicate attempts, but I would not use it as the only correctness boundary. Database uniqueness and external idempotency are closer to the actual effect.”

⚠️ Defend it: what breaks and what it costs

## Failure modes

Lease expiry allows overlapping owners. Failover loses an acquired lock. A separate `INCR` and `EXPIRE` leaves an immortal counter after a crash. The limiter key omits tenant scope. Session eviction unexpectedly logs users out. Failure-open policy allows cost abuse; failure-closed policy blocks legitimate users during Redis downtime.

## Trade-offs

A cache-refresh lock can tolerate occasional duplicate refreshes. A financial lock cannot substitute for durable idempotency. Sliding windows improve precision but use more state than fixed windows. Central session storage enables revocation while adding availability dependence; stateless tokens reduce lookups but need a separate strategy for early revocation.

🧪 Self-test: answer these aloud before moving on

## Follow-up questions

- Why must lock release compare the owner token?
- When should a rate limiter fail open or fail closed?
- How do all sessions get revoked after an account compromise?

**🚧 Interview depth ends here.** You are done with this topic when you can answer the ❓ question above *aloud in about 60 seconds*: key takeaway + one example + one failure mode. Rate yourself on the recall card. Saw an unfamiliar term? Click the dotted term for a one-line definition, or press P to park it. Don't open a new tab.

**🔬 Visual cheat sheet (optional): diagram, traps and production rules**

VISUAL CHEAT SHEET **Atomic Dual-Bucket Gatekeeper — Redis Lua LLM Rate Limiter (RPM + TPM) & Safe Lock Release**

**💡 Mental Model:** Standard web APIs rate-limit only **Requests Per Minute (RPM)**. LLM gateways must atomically enforce **both RPM and Tokens Per Minute (TPM)**—because a single 64k-token prompt consumes as much GPU capacity as 640 short prompts! If you implement token-bucket math in Python (`GET tokens` → subtract in Python → `SET tokens`), two concurrent requests will read the same balance and bypass your limit. By executing a **Redis Lua script (`EVALSHA`)**, Redis runs the entire refill + dual-bucket check + deduction as a **single atomic step** on its single-threaded event loop with zero race conditions!

1. **Step 1 (Continuous Refill Math):** Instead of cron jobs resetting counters, store `tokens` and `last_ms`. On each call, lazily compute `elapsed_sec * refill_rate` capped at `capacity`.
2. **Step 2 (Pre-Flight Estimate + Post-Flight Reconcile):** Deduct `1 request` + `estimated_prompt_tokens + max_tokens` atomically before calling the LLM; refund or adjust the delta once `response.usage.total_tokens` arrives.
3. **Step 3 (Distributed Lock Fencing):** When acquiring a Redis lock (`SET key uuid NX PX 10000`), always release it via a Lua script that checks `if GET(key) == my_uuid then DEL(key)` so an expired lock never deletes another worker's active lock!

![Redis atomic Lua dual token bucket rate limiter for LLM requests per minute RPM and tokens per minute TPM](../../assets/diagrams/04-redis-caching-distributed-locks-rate-limits-and-sessions-1.svg)

Atomic Redis Lua dual-bucket rate limiter: calculates continuous token refill using Redis server time, verifies both RPM and TPM budgets atomically, and returns exact `Retry-After` seconds on HTTP 429.

### ✅ When It Shines

- Multi-tenant LLM gateways enforcing tiered budgets (e.g., Free: `20 RPM / 40k TPM`, Enterprise: `500 RPM / 2M TPM`) in `<1ms` per request.
- Using Redis server `TIME` inside Lua eliminates clock-skew bugs across different Kubernetes nodes.

### ⚠️ When It Struggles / Traps

- **Fixed-Window Boundary Burst:** Naive `INCR key` per minute allows 2x burst at `00:59` and `01:00`. Always use Token Bucket or Sliding Window.
- **Redis Cluster Hash-Slot Error:** If a Lua script touches multiple keys, they must share a hash tag (e.g., `rl:{tenant_42}:bucket`) or Redis Cluster raises `CROSSSLOT`.

### 🎯 ~4-YoE Production Rule

- Remember that Redis TTL locks provide **liveness (efficiency)**, not 100% safety against process pauses—always pair distributed locks with an idempotent database constraint or monotonic fencing token at the storage layer!

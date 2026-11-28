---
title: "API versioning, pagination, rate limits and caching"
original_id: "2.6"
part: "02-backend-fastapi"
priority: P0
status: todo
last_verified: ""
tags: []
---

# API versioning, pagination, rate limits and caching

## Interview question

Why can a request-per-minute limit fail to protect an LLM service?

## Key takeaway

Bound payload, concurrency and spend independently. Compatibility and cache identity are explicit contracts.

🧩 Understand it

## Concept

These controls protect compatibility, response size and shared capacity. Versioning manages contract changes. Pagination bounds result sets. Rate limits bound usage over time; concurrency limits bound simultaneous work. Caches reuse eligible results.

## How it works

A URL version such as `/v1` is easy to route and document. Additive changes can still break strict clients, so define compatibility policy. Offset pagination skips a count and becomes expensive at deep positions; cursor pagination continues after a stable sort key and tie-breaker. A token bucket allows bursts while enforcing a refill rate. In distributed deployments, the limiter needs shared state or an explicitly accepted approximation. Cache keys must include factors that change the response: tenant, authorization scope, normalized inputs and relevant versions.

## Example

`GET /v1/documents?limit=50&cursor=...` sorts by `(created_at, id)`. A signed or opaque cursor represents that position and its filter scope. A tenant-level budget limits expensive answer generation separately from cheap status checks. A cached answer includes tenant, model, prompt template and knowledge-index version in its key; personal or authorization-sensitive content needs additional care.

🗣️ Say it: your ~60-second answer

## Strong answer

Requests have different token sizes and durations. A user can stay below a request limit while launching many long, expensive generations. I would combine request, token or cost budgets with a concurrency cap, bounded input and output sizes, and provider-aware backpressure. Limits must apply across replicas if they are intended to be global.

⚠️ Defend it: what breaks and what it costs

## Failure modes

Offset pages duplicate or miss records during inserts. A cursor leaks data or accepts an arbitrary tenant filter. Each replica independently grants the full quota. A cache returns one user's answer to another. A deployment changes prompts but old cached responses survive.

## Trade-offs

Cursor pagination gives stable continuation but complicates random page navigation. Shared rate limiting adds an external dependency. Caching improves speed and cost but introduces freshness and isolation requirements. For detailed cache behavior see Part 4.

🧪 Self-test: answer these aloud before moving on

## Follow-up questions

Why does a cursor need a tie-breaker? What invalidates a cursor? What does `Retry-After` tell clients? Why can caching a successful authorization decision be dangerous?

**🚧 Interview depth ends here.** You are done with this topic when you can answer the ❓ question above *aloud in about 60 seconds*: key takeaway + one example + one failure mode. Rate yourself on the recall card. Saw an unfamiliar term? Click the dotted term for a one-line definition, or press P to park it. Don't open a new tab.

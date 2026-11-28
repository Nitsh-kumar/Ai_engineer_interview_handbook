---
title: "Architecture E — High-volume LLM API"
original_id: "10.7"
part: "12-ai-system-design"
priority: P0
status: todo
last_verified: ""
tags: []
---

# Architecture E — High-volume LLM API

## Interview question

“Latency rose while API CPU stayed low. What would you inspect?”

## Key takeaway

Model capacity and request size determine throughput. Measure waiting, not only CPU, and make overload explicit.

🧩 Understand it

## Concept

A high-volume LLM API is primarily an admission, scheduling and dependency-management system around expensive model calls. Extra web replicas cannot fix exhausted model capacity.

## How it works

**Step 1: define the request classes.** Separate interactive streaming, short synchronous generation and offline batch work. Validate maximum input size, output budget, model choice and allowed features before model admission. Authenticate callers and use stable request IDs and idempotency semantics where the API supports resumable jobs.

**Step 2: introduce a model gateway module.** Centralize deployment routing, provider clients, token estimation, request limits, retries and metrics. It can begin as shared application code, not a network microservice. Keep model-specific behavior behind an adapter; supposedly compatible endpoints can differ in supported parameters, streaming events and errors. Do not silently switch models when the application depends on output behavior or contractual data handling.

**Step 3: control capacity in two dimensions.** Maintain a concurrency ceiling to bound active waits and a rate/token budget to respect provider admission. Check both RPM and TPM; many short calls can hit RPM before TPM. For batch jobs, persist a durable queue and expire stale work. For an interactive endpoint, cap waiting time and reject before starting if its deadline is infeasible. Backpressure must reach callers rather than accumulating in Python memory.

**Step 4: optimize useful work.** Reuse HTTP connections. Stream with backpressure and cancellation handling. Cache exact repeatable requests only when permitted by data scope and nondeterministic behavior requirements. Reduce unnecessary context and route eligible tasks to a cheaper model validated for that task. PostgreSQL stores API keys/identity references, job status and usage records; raw vector storage is unnecessary unless retrieval is a feature.

**Step 5: build dependency recovery.** Per-deployment breakers contain sustained failures. Retry bounded transient failures within the original deadline. A stream that has already emitted text cannot be transparently restarted without potential duplication or contradiction; emit a terminal error/state and let the client recover deliberately. Offline jobs can retry with stable job identity. Meter successful, failed and retried calls to understand actual spend.

## Example

Assume 50 requests/second, 8-second mean response time and 2,000 mean input plus 500 mean output tokens. That implies about 400 simultaneous requests and 7.5 million tokens/minute of illustrative demand. If usable capacity is only 2 million tokens/minute at this mix, sustainable throughput is roughly 13.3 requests/second before headroom and provider-specific differences. Raising replicas from 4 to 40 cannot close that gap. Reduce demand, obtain capacity, cache eligible requests or move suitable work offline.

🗣️ Say it: your ~60-second answer

## Strong answer

“Low CPU suggests requests may be waiting. I would trace pool acquisition, quota admission, model time-to-first-token and total generation time. I would check 429s, retries and input/output lengths. If the model is the bottleneck, more API workers may make contention worse. I would bound concurrency, reduce overload and adjust model capacity or request size.”

⚠️ Defend it: what breaks and what it costs

## Failure modes

An unbounded HTTP pool overloads downstream systems; an undersized pool creates long waits. Excessive output-token limits can affect quota admission. Autoscaling multiplies local semaphores. Client disconnects may leave generation running. A provider failover may use a different model version or region. A usage update failure must not make billing data silently disappear; use durable records or reconciliation.

## Trade-offs

Central coordination improves fairness but adds latency and an availability dependency. Streaming improves responsiveness while complicating error semantics and proxy configuration. Provisioned capacity can improve predictability for steady workloads but has utilization and eligibility constraints; pay-as-you-go capacity can fit variable workloads.

🧪 Self-test: answer these aloud before moving on

## Follow-up questions

How do you handle a slow streaming client? Can you retry after the first token? How do you distinguish time-to-first-token from total latency? How do you test a cheaper fallback?

**🚧 Interview depth ends here.** You are done with this topic when you can answer the ❓ question above *aloud in about 60 seconds*: key takeaway + one example + one failure mode. Rate yourself on the recall card. Saw an unfamiliar term? Click the dotted term for a one-line definition, or press P to park it. Don't open a new tab.

**🔬 Visual cheat sheet (optional): diagram, traps and production rules**

SYSTEM DESIGN BLUEPRINT E**High-Volume LLM Gateway — Dual RPM/TPM Admission, Tier Routing & Stream Failover**

**💡 Architecture Walk-Through:** At 200+ RPS, calling a single LLM endpoint directly causes cascading 429/503 outages. Build a centralized **LLM Gateway** with:

1. **Dual Admission Control (RPM + Pre-Estimated TPM):** Reserve `input_tokens + max_tokens` upfront in a Redis Lua token bucket, then refund `(max_tokens - actual_output_tokens)` when the stream completes.
2. **Complexity / Tier Router:** Route simple classification/extraction to fast small models (`gpt-4o-mini` / `Haiku`) and complex reasoning to frontier models, or spill over from **Azure PTU (Provisioned Throughput)** to **PAYG** on HTTP 429.
3. **Stream-Aware Failover Rule:** Automatic failover to a secondary region/provider is only transparent **before the first SSE token is flushed to the client**. Once tokens are emitted, never silently stitch a second model's output mid-sentence!

![Architecture E High-Volume LLM Gateway Blueprint](../../assets/diagrams/12-ai-system-design-architecture-e-high-volume-llm-api-1.svg)

Figure 10.6 — Architecture E: High-Volume LLM Gateway with PTU-to-PAYG spillover, priority load shedding, and pre-first-token failover semantics.

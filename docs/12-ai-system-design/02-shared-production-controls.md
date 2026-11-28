---
title: "Shared production controls"
original_id: "10.2"
part: "12-ai-system-design"
priority: P0
status: todo
last_verified: ""
tags: []
---

# Shared production controls

## Interview question

“Why are retries making your outage worse?”

## Key takeaway

Bound work before scaling it. Observe stage-level behavior and evaluate answer quality independently of infrastructure health.

🧩 Understand it

## Concept

Every architecture below needs bounded work, predictable failure behavior and evidence about answer quality. These controls are shared; later designs explain their specific application.

## How it works

An admission controller enforces user and tenant limits before expensive work. A semaphore limits concurrent calls inside a process; a shared quota coordinator or partitioned allocation is needed when limits apply across replicas. Keep request concurrency, model tokens/minute and model requests/minute as separate limits. Use bounded queues and reject or defer work that cannot meet its deadline.

Propagate an end-to-end deadline. If 2 seconds remain, do not launch a 10-second retry. Set connection, pool acquisition, read and overall timeouts deliberately. A read timeout may mean time between chunks rather than a maximum total duration; inspect the client. Assign retry ownership to one layer, classify transient errors, honor provider retry guidance and use jitter with an attempt limit. Three retries in each of three nested layers can multiply downstream attempts dramatically.

A circuit breaker avoids repeatedly waiting on a dependency already showing sustained failure. Closed allows traffic, open rejects it for a period, and half-open allows limited recovery probes. Scope breakers to the actual failure boundary, such as one model deployment. Do not globally disable every tenant because one tenant supplied invalid input. Fallbacks must preserve security and communicate limitations; an ungrounded answer is not a valid fallback for a policy assistant.

Trace the request across API, retrieval, model and worker stages. Record stage duration, queue age, pool wait, errors, throttles, tokens and cost estimates. Keep user text and secrets out of routine logs. Evaluate retrieval and generation separately, with a fixed regression set and fresh samples. An HTTP 200 measures successful transport, not grounded correctness.

## Example

A 12-second request deadline might reserve 1 second for authorization and retrieval, 8 seconds for generation, and the remainder for scheduling and response overhead. These are planning budgets; load tests establish whether the targets are feasible. A slow reranker can be skipped only if a tested retrieval-only path remains acceptable.

🗣️ Say it: your ~60-second answer

## Strong answer

“The dependency may already be saturated. Retries add load and hold connections. I would check retry counts across SDK, API and worker layers, keep one bounded policy, add jitter and honor the remaining deadline. I would reduce admission and use a breaker for sustained failure. For writes I would also check whether a timeout left the outcome unknown.”

⚠️ Defend it: what breaks and what it costs

## Failure modes

Unbounded async tasks exhaust memory. Per-replica limits multiply when replicas scale. Premature timeouts create duplicate attempts while the original call continues. Cancellation may stop local waiting without stopping upstream compute or billing. A telemetry label containing user IDs creates excessive metric cardinality.

## Trade-offs

Shared limiters provide coordination but become dependencies. Local allocations are simpler but less flexible. Aggressive retry improves recovery from short glitches and worsens congestion. Detailed traces help debugging but increase cost and privacy exposure.

🧪 Self-test: answer these aloud before moving on

## Follow-up questions

How do you share quota between replicas? What is the breaker scope? Can a client cancel an ongoing generation? What evidence justifies a fallback model?

**🚧 Interview depth ends here.** You are done with this topic when you can answer the ❓ question above *aloud in about 60 seconds*: key takeaway + one example + one failure mode. Rate yourself on the recall card. Saw an unfamiliar term? Click the dotted term for a one-line definition, or press P to park it. Don't open a new tab.

**🔬 Visual cheat sheet (optional): diagram, traps and production rules**

VISUAL CHEAT SHEET**The 6 Non-Negotiable Production GenAI Controls**

**💡 Mental Model:** In any AI System Design interview, explicitly place these 6 shared controls on your whiteboard before diving into boxes: (1) **Server-Bound Auth & ACL Context**, (2) **Dual RPM + Token-Bucket Admission Control**, (3) **Version- & Permission-Scoped Cache Keys**, (4) **Parallel Input/Output Guardrails + PII Redaction**, (5) **Idempotency Outbox for Side Effects**, and (6) **OpenTelemetry `gen_ai.*` Spans + FinOps Cost Ledger**.

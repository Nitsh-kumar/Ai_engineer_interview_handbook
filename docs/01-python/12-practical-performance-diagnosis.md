---
title: "Practical performance diagnosis"
original_id: "1.12"
part: "01-python"
priority: P0
status: todo
last_verified: ""
tags: []
---

# Practical performance diagnosis

## Interview question

What are your first steps when a Python service slows down as traffic increases?

## Key takeaway

Measure the whole request. Improve algorithms, round trips and allocation before syntax-level tuning.

🧩 Understand it

## Concept

Optimize a measured bottleneck. A fast Python expression cannot compensate for hundreds of database round trips, repeated model calls or a quadratic algorithm.

## How it works

Start with request traces and a realistic load profile. Separate CPU time, external wait, queueing and allocation. A CPU profiler identifies hot call stacks; allocation snapshots identify retained memory. Record p50, p95 and p99 rather than relying on an average. Reproduce with input sizes and concurrency representative of production. Compare before and after using the same workload.

## Example

A RAG request makes 20 sequential metadata queries, each taking 15 ms. Replacing a comprehension with a loop saves almost nothing. Fetching metadata in one parameterized batch can remove most of the 300 ms of network waiting. If parsing instead consumes 80% CPU, investigate parsing and batch size before increasing HTTP connections.

🗣️ Say it: your ~60-second answer

## Strong answer

I measure where time accumulates and whether it is CPU, I/O, memory pressure or queueing. I inspect algorithmic growth, repeated work and pool waits. I change one cause at a time, test under the same load and check correctness. Scaling out helps capacity only if the database or provider limit is not already the bottleneck.

⚠️ Defend it: what breaks and what it costs

## Failure modes

A benchmark ignores warmup, cache behavior or production payload size. Unbounded concurrency increases tail latency. Synchronous logging blocks requests. Repeated JSON serialization copies large structures. Building the same embedding client or tokenizer for every request adds avoidable work.

## Trade-offs

Batching improves throughput but can increase waiting time. Caching reduces repeated work but introduces freshness and memory concerns. Optimize the clearest expensive path before introducing a harder architecture.

🧪 Self-test: answer these aloud before moving on

## Follow-up questions

What is an N+1 query? How do you detect event-loop lag? Why can caching increase latency? How can logging become a bottleneck?

**🚧 Interview depth ends here.** You are done with this topic when you can answer the ❓ question above *aloud in about 60 seconds*: key takeaway + one example + one failure mode. Rate yourself on the recall card. Saw an unfamiliar term? Click the dotted term for a one-line definition, or press P to park it. Don't open a new tab.

---
title: "Memory management and garbage collection"
original_id: "1.9"
part: "01-python"
priority: P0
status: todo
last_verified: ""
tags: []
---

# Memory management and garbage collection

## Interview question

Your service's memory grows after every request. What do you investigate?

## Key takeaway

Find the retaining owner before changing garbage-collector settings. Reachability, Python allocations and process RSS are different measurements.

🧩 Understand it

## Concept

Memory growth can mean live data, retained references, native allocations or allocator behavior. It does not automatically mean the garbage collector is broken. CPython combines reference counting with cyclic garbage collection; exact collector generations and thresholds vary by version.

## How it works

Objects remain alive while reachable references exist. CPython generally destroys ordinary objects when their reference count reaches zero, but cycles need separate detection. Small-object allocators reuse pools, so freeing objects may not immediately reduce process RSS. Extension libraries may allocate outside Python's tracked heap. `del name` removes a binding; it does not guarantee an object is unreachable or that memory returns to the OS.

## Example

A worker appends every retrieved chunk to a global `debug_history`. Each request completes successfully, yet the global list retains all chunks. Start with an allocation snapshot using `tracemalloc`, exercise repeated requests, compare snapshots and inspect references around the growing structure. Compare Python-tracked memory with process RSS to detect a possible native component.

🗣️ Say it: your ~60-second answer

## Strong answer

I first confirm whether growth stabilizes under a fixed workload. Then I check unbounded caches, global collections, background tasks and clients that are never closed. I compare allocation snapshots and RSS. If Python allocations are stable but RSS grows, I inspect native parsing, model libraries and fragmentation. Calling garbage collection repeatedly is a diagnostic experiment, not my default fix.

⚠️ Defend it: what breaks and what it costs

## Failure modes

An unbounded `lru_cache` retains inputs and outputs. Exception tracebacks retain frames containing large payloads. Suspended tasks retain request objects. A native model loads separately into each worker. Closing a request does not cancel detached tasks automatically.

## Trade-offs

Caching saves computation but spends memory and needs bounded capacity. More workers isolate failures and use cores but multiply memory. Stream and batch large datasets before tuning collector parameters.

🧪 Self-test: answer these aloud before moving on

## Follow-up questions

What is a reference cycle? Why can a cache be an intentional leak? Why might deleting a large list not lower RSS? What does a weak reference change?

**🚧 Interview depth ends here.** You are done with this topic when you can answer the ❓ question above *aloud in about 60 seconds*: key takeaway + one example + one failure mode. Rate yourself on the recall card. Saw an unfamiliar term? Click the dotted term for a one-line definition, or press P to park it. Don't open a new tab.

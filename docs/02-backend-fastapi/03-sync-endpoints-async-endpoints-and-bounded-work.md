---
title: "Sync endpoints, async endpoints and bounded work"
original_id: "2.3"
part: "02-backend-fastapi"
priority: P0
status: todo
last_verified: ""
tags: []
---

# Sync endpoints, async endpoints and bounded work

## Interview question

Your async endpoint calls `requests.get`. What happens under concurrency?

## Key takeaway

Choose the endpoint style from the libraries and work involved. Measure loop lag and pool waiting before increasing concurrency.

🧩 Understand it

## Concept

Use `async def` for operations that await compatible I/O libraries. A normal `def` endpoint is dispatched through a thread pool by FastAPI/Starlette. A synchronous helper called directly from an async endpoint still runs on that event-loop thread.

## How it works

An async endpoint shares an event loop with other connections in the worker. Blocking it delays unrelated requests. Framework-managed sync endpoints and sync dependencies can be offloaded through AnyIO. That capacity is finite and shared with other framework work; Starlette currently documents a default limiter of 40 tokens, which is a version-specific default rather than a throughput recommendation. CPU-heavy pure Python does not become cheaply parallel just because it is offloaded to threads.

## Example

```python
from fastapi import FastAPI
import asyncio

app = FastAPI()

@app.get("/summary")
async def summary():
    async with asyncio.timeout(8):
        # model_client must be an async client created during lifespan.
        return await model_client.summarize("bounded input")

@app.get("/legacy")
def legacy():
    # Framework runs this sync route outside the event-loop thread.
    return legacy_storage_client.read_status()
```

A short legacy call can also be explicitly offloaded. Long CPU work belongs in a bounded execution pool or background worker.

🗣️ Say it: your ~60-second answer

## Strong answer

That synchronous call blocks the worker's event loop while waiting for the network. Other requests on that loop cannot progress. I would use an async client or bounded thread offloading for a legacy dependency. I would then measure provider limits and pool waits; merely changing the keyword to async does not improve a blocking library.

⚠️ Defend it: what breaks and what it costs

## Failure modes

Thread-pool exhaustion queues requests. A semaphore allows too much work because each process owns a separate instance. Hundreds of unbounded LLM calls hit provider throttles. A timed-out thread continues the external operation and consumes capacity.

## Trade-offs

Async reduces thread overhead for many waits. Sync routes integrate existing libraries with simpler code. Both require deadlines, bounded queues and capacity planning.

🧪 Self-test: answer these aloud before moving on

## Follow-up questions

What if all thread tokens are occupied? Why can low CPU coexist with high latency? Does adding workers fix an exhausted database? How do you bound provider concurrency?

**🚧 Interview depth ends here.** You are done with this topic when you can answer the ❓ question above *aloud in about 60 seconds*: key takeaway + one example + one failure mode. Rate yourself on the recall card. Saw an unfamiliar term? Click the dotted term for a one-line definition, or press P to park it. Don't open a new tab.

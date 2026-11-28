---
title: "Asyncio, async/await and the event loop"
original_id: "1.11"
part: "01-python"
priority: P0
status: todo
last_verified: ""
tags: []
---

# Asyncio, async/await and the event loop

### Production Pattern: Bounded TaskGroup Fan-Out with Semaphore & contextvars

```python
import asyncio
from contextvars import ContextVar

# 1. Task-local context variables automatically inherited by child Tasks
current_tenant: ContextVar[str] = ContextVar("current_tenant", default="anonymous")
current_trace_id: ContextVar[str] = ContextVar("current_trace_id", default="no-trace")

async def embed_chunk(chunk: str, sem: asyncio.Semaphore) -> tuple[str, list[float]]:
    # 2. Bound in-flight concurrency so 200 chunks don't trigger HTTP 429
    async with sem:
        tenant = current_tenant.get()
        trace = current_trace_id.get()
        try:
            # Simulated non-blocking network call to embedding provider
            await asyncio.sleep(0.05)
            return (f"{tenant}:{trace}", [0.12, -0.44, 0.88])
        except asyncio.CancelledError:
            # Clean up any partial resources, then ALWAYS re-raise CancelledError!
            raise

async def embed_document_safely(
    tenant_id: str, trace_id: str, chunks: list[str], max_concurrency: int = 10
) -> list[tuple[str, list[float]]]:
    t_tok = current_tenant.set(tenant_id)
    tr_tok = current_trace_id.set(trace_id)
    sem = asyncio.Semaphore(max_concurrency)
    tasks: list[asyncio.Task[tuple[str, list[float]]]] = []
    try:
        # 3. Enforce hard deadline + structured concurrency (auto-cancels siblings on error)
        async with asyncio.timeout(5.0):
            async with asyncio.TaskGroup() as tg:
                for chunk in chunks:
                    tasks.append(tg.create_task(embed_chunk(chunk, sem)))
        return [t.result() for t in tasks]
    finally:
        current_tenant.reset(t_tok)
        current_trace_id.reset(tr_tok)
```

## Interview question

CPU is low, yet an async API has high latency. What do you inspect?

## Key takeaway

Async improves how a process waits. Bound concurrency, manage task lifetimes and treat cancellation as part of the contract.

🧩 Understand it

## Concept

Calling an `async def` coroutine function without `yield` returns a coroutine object. An `async def` function containing `yield` instead returns an async generator. Awaiting it runs or resumes its work. A task schedules a coroutine on an event loop. A single event-loop thread runs one Python callback or coroutine segment at a time and switches when work yields.

## How it works

The loop monitors I/O readiness and timers, then schedules runnable callbacks. `await` can suspend a coroutine when the awaited operation is incomplete; it does not magically move arbitrary computation to a thread. `asyncio.sleep` yields; `time.sleep` blocks the loop. Concurrent tasks overlap waiting. Bound their number with a semaphore, queue or worker set. Python 3.11 introduced `TaskGroup` and `asyncio.timeout`; structured scopes help connect task lifetime to operation lifetime. Cleanup should generally propagate cancellation.

## Example

```python
import asyncio

async def retrieve_many(client, queries):
    limit = asyncio.Semaphore(8)
    async def one(query):
        async with limit:
            async with asyncio.timeout(5):
                return await client.search(query)
    async with asyncio.TaskGroup() as group:
        tasks = [group.create_task(one(q)) for q in queries]
    return [task.result() for task in tasks]
```

This bounds simultaneous provider calls, but still creates one task per query. For millions of inputs, feed a bounded queue to a fixed worker set instead. `TaskGroup` failure handling differs from `gather`: failure can cancel sibling tasks and surface grouped exceptions.

🗣️ Say it: your ~60-second answer

## Strong answer

I break latency into queueing, dependency and application time. I check blocking calls on the loop, exhausted connection or thread pools, slow providers and unbounded concurrency. Low CPU often means waiting. I measure event-loop lag and dependency timing, then apply the relevant fix: async I/O, bounded offloading, better pool sizing or shorter deadlines.

⚠️ Defend it: what breaks and what it costs

## Failure modes

A sync HTTP call blocks all requests on that worker's loop. Fire-and-forget tasks lose exceptions or outlive their request. A semaphore limits active work but an enormous task list still consumes memory. Cancelling an await on thread work generally does not terminate the running function. `asyncio.run` inside an already running loop fails.

## Trade-offs

Async works well for many concurrent I/O waits but propagates through the call stack. Thread offloading helps legacy clients but has finite capacity. Keep CPU work and durable jobs outside the request loop.

🧪 Self-test: answer these aloud before moving on

## Follow-up questions

Why does calling an async function without awaiting it do nothing useful? What happens on cancellation? Does timing out `to_thread` stop the underlying thread? How does `TaskGroup` differ from `gather`?

**🚧 Interview depth ends here.** You are done with this topic when you can answer the ❓ question above *aloud in about 60 seconds*: key takeaway + one example + one failure mode. Rate yourself on the recall card. Saw an unfamiliar term? Click the dotted term for a one-line definition, or press P to park it. Don't open a new tab.

**🔬 Visual cheat sheet (optional): diagram, traps and production rules**

VISUAL CHEAT SHEET **Structured Concurrency — Event Loop Wheel, `TaskGroup` Cancellation & `contextvars`**

**💡 Mental Model:** Unstructured concurrency (fire-and-forget `asyncio.create_task` or `gather` without cleanup) leaks orphan background tasks when one sibling fails. Python 3.11+ `asyncio.TaskGroup` enforces **Structured Concurrency**: child tasks are bound to a lexical `async with` scope. If any child raises an exception, the `TaskGroup` immediately injects `CancelledError` into all sibling tasks and awaits their cleanup before exiting the block! Meanwhile, `contextvars.ContextVar` acts as task-local storage, automatically snapshotting `trace_id` and `tenant_id` into every child task.

1. **Step 1 (Context Snapshot):** Setting a `ContextVar` in middleware records the tenant/request ID; every `tg.create_task()` inherits an isolated copy of that context.
2. **Step 2 (Bounded Fan-Out):** Wrap every external call inside an `asyncio.Semaphore(limit)` so a 500-chunk document doesn't fire 500 simultaneous requests and trigger HTTP 429s.
3. **Step 3 (Cancellation Propagation):** Never swallow `asyncio.CancelledError` with a bare `except Exception:` (it inherits from `BaseException` in 3.8+, so if you catch it for cleanup, you **must** `raise` it!).

![Asyncio event loop TaskGroup structured concurrency cancellation and contextvars propagation](../../assets/diagrams/01-python-asyncio-async-await-and-the-event-loop-1.svg)

Structured concurrency with `asyncio.TaskGroup`: `ContextVar` propagates tenant metadata into every child task, `Semaphore` bounds concurrency, and any task failure cancels and awaits all siblings before raising `ExceptionGroup`.

### ✅ When It Shines

- Parallel RAG retrieval (vector + BM25 + graph + metadata filter) with guaranteed cleanup if one backend times out.
- Request-scoped observability (`trace_id`, `tenant_id`, token cost accumulators) via `contextvars` without polluting every function signature.

### ⚠️ When It Struggles / Traps

- **Garbage-Collected Task Trap:** Calling `asyncio.create_task(coro())` without storing a strong reference in a `set` lets the GC destroy the task mid-flight!
- Calling `time.sleep()`, synchronous `requests.get()`, or `tiktoken.encode()` on a 1MB string directly inside `async def` freezes the entire event loop for all users.

### 🎯 ~4-YoE Production Rule

- Always prefer `asyncio.TaskGroup()` + `asyncio.timeout(sec)` over raw `asyncio.gather()`, and gate external API fan-out with an `asyncio.Semaphore`.

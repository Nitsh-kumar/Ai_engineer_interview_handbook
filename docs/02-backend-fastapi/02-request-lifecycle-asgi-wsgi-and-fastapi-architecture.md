---
title: "Request lifecycle, ASGI, WSGI and FastAPI architecture"
original_id: "2.2"
part: "02-backend-fastapi"
priority: P0
status: todo
last_verified: ""
tags: []
---

# Request lifecycle, ASGI, WSGI and FastAPI architecture

## Interview question

What happens before and after your FastAPI endpoint function runs?

## Key takeaway

Know which layer owns routing, validation, execution and cleanup. ASGI is an interface, not a promise that your code cannot block.

🧩 Understand it

## Concept

FastAPI supplies routing, dependency resolution, validation and response handling. Starlette provides much of the web framework machinery. Pydantic handles data models and validation. Uvicorn is an ASGI server that connects network requests to the application.

## How it works

A typical path is load balancer → Uvicorn → middleware → routing → dependencies and input validation → endpoint → response validation/serialization → middleware → network. Details can interleave: dependencies have their own subdependencies and parameter validation. ASGI uses an application callable receiving a connection `scope`, plus asynchronous `receive` and `send` callables. It supports HTTP and long-lived protocols such as WebSockets. WSGI uses a synchronous application interface designed around HTTP request/response. ASGI support does not automatically make blocking application code nonblocking.

## Example

For `GET /documents/d1`, the route extracts `d1`, validates it, obtains the authenticated principal and a database session, checks ownership, loads a record and serializes a public response model. On application startup, a lifespan context initializes shared clients; shutdown closes them. Startup happens once per worker process, not once for the entire deployment.

🗣️ Say it: your ~60-second answer

## Strong answer

The ASGI server translates the protocol into application events. Middleware surrounds application processing. Routing selects the endpoint, FastAPI resolves dependencies and validates inputs, then calls the endpoint. The return value may be validated and serialized through a response model before the server sends it. Errors and dependency cleanup also follow this lifecycle, so I place resource management at the appropriate scope.

⚠️ Defend it: what breaks and what it costs

## Failure modes

A client is created on every request. A connection is shared unsafely between concurrent requests. An import-time network failure prevents the entire app importing. A middleware consumes the request stream and leaves nothing for downstream code. A streaming response outlives a dependency whose cleanup timing was assumed incorrectly.

## Trade-offs

Framework defaults simplify APIs. Explicit lifespan and dependency ownership require more setup but make resource behavior clear. In current FastAPI, `Depends(..., scope="request")` runs cleanup after the response is sent, whereas `Depends(..., scope="function")` runs cleanup after the endpoint function finishes and before sending the response. For `StreamingResponse`, a `function`-scoped dependency cleans up before streaming body chunks are produced, while a `request`-scoped DB session stays checked out for the entire stream duration—so prefer fetching needed DB state before opening a long LLM stream and closing the session early.

🧪 Self-test: answer these aloud before moving on

## Follow-up questions

Which resources belong in lifespan? What happens if startup fails? Why is a database session per request but a pool per worker? How does middleware ordering affect error handling?

**🚧 Interview depth ends here.** You are done with this topic when you can answer the ❓ question above *aloud in about 60 seconds*: key takeaway + one example + one failure mode. Rate yourself on the recall card. Saw an unfamiliar term? Click the dotted term for a one-line definition, or press P to park it. Don't open a new tab.

**🔬 Visual cheat sheet (optional): diagram, traps and production rules**

VISUAL CHEAT SHEET **The FastAPI Request Conveyor — Uvicorn, Dependency DAG, `def` vs `async def` & Pydantic v2**

**💡 Mental Model:** Every HTTP request enters Uvicorn's C-accelerated event loop (`uvloop` + `httptools`) as an ASGI `(scope, receive, send)` triple. It passes through ASGI middleware, resolves FastAPI's `Depends()` Directed Acyclic Graph (deduplicating shared sub-dependencies per request), validates inputs via Pydantic v2's Rust core (`pydantic-core`), and then hits a critical fork: **`async def` routes run directly on the single event loop thread**, whereas **plain `def` routes are dispatched to AnyIO's 40-thread worker pool** so blocking I/O won't freeze the loop.

1. **Step 1 (ASGI & Middleware):** Uvicorn parses HTTP bytes and invokes the middleware stack. Pure ASGI middleware wraps `receive/send` directly with minimal overhead (`BaseHTTPMiddleware` buffers bodies and adds overhead).
2. **Step 2 (Dependency DAG & `yield` Setup):** FastAPI resolves `Depends()` topologically, caching results per request (`use_cache=True`) and pausing `yield` dependencies right before the route executes.
3. **Step 3 (Route Execution & Scoped `yield` Teardown):** After the route returns and Pydantic v2 serializes the response, `yield` cleanup timing depends on FastAPI's dependency `scope`: with `Depends(..., scope="function")`, teardown runs right after the endpoint function finishes and *before* the response is sent; with `scope="request"` (the default), teardown runs *after* the response is sent.

![FastAPI request lifecycle from Uvicorn ASGI through Dependency DAG to async loop vs sync threadpool and Pydantic v2 serialization](../../assets/diagrams/02-backend-fastapi-request-lifecycle-asgi-wsgi-and-fastapi-architecture-1.svg)

End-to-end FastAPI request flow: Uvicorn ASGI handoff, per-request Dependency DAG resolution, the critical `async def` (event loop) vs `def` (worker threadpool) execution fork, and Pydantic v2 outbound serialization + `yield` teardown.

### ✅ When It Shines

- Swapping auth, DB sessions, or LLM clients in integration tests via `app.dependency_overrides[get_llm] = FakeLLM`.
- Initializing shared connection pools (`AsyncOpenAI`, `asyncpg`, `redis.asyncio`) once per worker in the ASGI `lifespan` context manager.

### ⚠️ When It Struggles / Traps

- **The #1 FastAPI Production Outage:** Calling synchronous `requests.post()` or a sync ORM query inside an `async def` route blocks the single event loop thread, spiking P99 latency across all concurrent endpoints.
- Returning an ORM object without a strict `response_model` can either leak sensitive columns or trigger lazy-load `MissingGreenlet` crashes during serialization.

### 🎯 ~4-YoE Production Rule

- Use `async def` **only** when every I/O call inside is truly non-blocking (`await`); if calling sync libraries, either declare the route as plain `def` or wrap the call in `await asyncio.to_thread(...)`.

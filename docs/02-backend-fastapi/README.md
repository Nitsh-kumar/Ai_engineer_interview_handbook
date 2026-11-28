# Part 2 — FastAPI and Backend Engineering

## About this part

Assumptions: modern FastAPI, Pydantic v2 and an ASGI server. Pin actual dependencies before deployment; examples describe patterns, not a complete secure application. For Python concurrency fundamentals see [Part 1](../01-python/README.md). For durable execution see Part 5; for database pooling see Part 3.

## Topics

- [HTTP, REST, methods and status codes](01-http-rest-methods-and-status-codes.md) — Methods express semantics, not merely route names. Status codes must match what has actually completed. 🧩 Understand it
- [Request lifecycle, ASGI, WSGI and FastAPI architecture](02-request-lifecycle-asgi-wsgi-and-fastapi-architecture.md) — Know which layer owns routing, validation, execution and cleanup. ASGI is an interface, not a promise that your code cannot block. 🧩 Understand it
- [Sync endpoints, async endpoints and bounded work](03-sync-endpoints-async-endpoints-and-bounded-work.md) — Choose the endpoint style from the libraries and work involved. Measure loop lag and pool waiting before increasing concurrency. 🧩 Understand it
- [Dependencies, Pydantic and validation](04-dependencies-pydantic-and-validation.md) — Validate structure at the boundary, business rules in the service and permissions against the requested resource. 🧩 Understand it
- [Middleware, authentication, authorization and JWT](05-middleware-authentication-authorization-and-jwt.md) — Verify identity, then authorize every protected operation. Signing protects integrity, not confidentiality. 🧩 Understand it
- [API versioning, pagination, rate limits and caching](06-api-versioning-pagination-rate-limits-and-caching.md) — Bound payload, concurrency and spend independently. Compatibility and cache identity are explicit contracts. 🧩 Understand it
- [Connection pooling and background processing](07-connection-pooling-and-background-processing.md) — Pool capacity is per process unless deliberately centralized. Durable work needs durable ownership and repeat-safe execution. 🧩 Understand it
- [File uploads, streaming and WebSockets](08-file-uploads-streaming-and-websockets.md) — Bound bytes and buffers. A stream needs a completion protocol, and a long-lived connection needs explicit lifecycle management. 🧩 Understand it
- [Errors, retries, timeouts and idempotency](09-errors-retries-timeouts-and-idempotency.md) — Timeouts leave uncertainty. Bound retries and make side effects safe before repeating them. 🧩 Understand it
- [API security, workers and Docker deployment](10-api-security-workers-and-docker-deployment.md) — Scale the whole capacity budget, not just process count. Keep shared state external and verify the deployment command against pinned versions. 🧩 Understand it
- [ORM persistence, sessions and transaction ownership](11-orm-persistence-sessions-and-transaction-ownership.md) — An engine owns connection infrastructure; a session owns a unit of work; a transaction owns atomic database changes. Make each lifetime explicit and budget pools across the whole deployment. 🧩 Understand it
- [Testing a database-plus-LLM endpoint](12-testing-a-database-plus-llm-endpoint.md) — Keep application tests controlled, database tests realistic and AI quality evaluations representative. A passing mock-based endpoint test proves orchestration behavior, not model intelligence. 🧩 Understand it

## Backend / FastAPI — 42 questions

<a id="q-033"></a>1. **How do REST resources and HTTP method semantics guide API design?**

→ <a id="ans-q-033"></a>Resources/representations; safe GET; PUT/DELETE idempotent in intended effect; POST generally not; PATCH depends on operation.

<a id="q-034"></a>2. **201 versus 202?**

→ <a id="ans-q-034"></a>Created resource versus accepted processing; durable operation and status contract for asynchronous work.

<a id="q-035"></a>3. **Authentication versus authorization, and 401 versus 403?**

→ <a id="ans-q-035"></a>Verify identity, then action/resource/tenant permission; missing/invalid authentication versus forbidden access.

<a id="q-036"></a>4. **What happens during a FastAPI request?** 60-MIN CORE

→ <a id="ans-q-036"></a>Server, middleware, routing, dependencies/input validation (entering `yield` dependencies in `function` or `request` scope), endpoint execution, response serialization, and cleanup (`function`-scoped `yield` exit runs before response streaming; `request`-scoped cleanup and `BackgroundTasks` run after response send).

<a id="q-037"></a>5. **ASGI versus WSGI?**

→ <a id="ans-q-037"></a>Async event interface and long-lived protocol support versus synchronous HTTP application interface.

<a id="q-038"></a>6. **Why use lifespan?**

→ <a id="ans-q-038"></a>Initialize/close shared clients per worker; explicit startup/shutdown resource ownership.

<a id="q-039"></a>7. **Sync versus async endpoints, and what blocks the event loop?**

→ <a id="ans-q-039"></a>Sync routes use framework offloading; async routes must await nonblocking clients; synchronous HTTP/CPU work needs an appropriate bounded boundary.

<a id="q-040"></a>8. **Why can low CPU accompany high latency?**

→ <a id="ans-q-040"></a>Dependency waits, pool exhaustion, queueing or blocking I/O; inspect stage traces and event-loop lag.

<a id="q-041"></a>9. **How does dependency injection help?**

→ <a id="ans-q-041"></a>Explicit collaborators/context; dependency graph, request reuse and cleanup; test replacement boundary.

<a id="q-042"></a>10. **What does Pydantic validate?**

→ <a id="ans-q-042"></a>Runtime shape/constraints; coercion versus strict mode; business rules remain separate.

<a id="q-043"></a>11. **Why define response models?**

→ <a id="ans-q-043"></a>Public contract, output validation/filtering; prevent accidental internal-field disclosure.

<a id="q-044"></a>12. **Where does middleware fit?**

→ <a id="ans-q-044"></a>Cross-cutting request handling; ordering and error boundaries; avoid consuming body streams accidentally.

<a id="q-045"></a>13. **What must JWT verification check?**

→ <a id="ans-q-045"></a>Trusted algorithm/key, signature, issuer, audience and expiry; decode is not verification.

<a id="q-046"></a>14. **Does CORS secure an API?**

→ <a id="ans-q-046"></a>Browser-origin access policy; no replacement for authentication, authorization, CSRF or safe rendering.

<a id="q-047"></a>15. **How do you version an API?**

→ <a id="ans-q-047"></a>Compatibility policy, versioned contracts, migration window; additive changes may affect strict clients.

<a id="q-048"></a>16. **Offset versus cursor pagination?**

→ <a id="ans-q-048"></a>Deep skip cost and shifting pages versus indexed ordered continuation; stable tie-breaker and repeated authorization filters.

<a id="q-049"></a>17. **Rate limit versus concurrency limit?**

→ <a id="ans-q-049"></a>Usage over time versus simultaneous work; shared enforcement and token/cost budgets.

<a id="q-050"></a>18. **What belongs in a cache key?**

→ <a id="ans-q-050"></a>Tenant/access scope, normalized request, relevant data/model/prompt versions; freshness and revocation behavior.

<a id="q-051"></a>19. **Why reuse pools, and why do workers multiply their limits?**

→ <a id="ans-q-051"></a>Reuse setup cost; bound work; separate per-process clients; deployment-wide connection/memory budget and pool-wait measurement.

<a id="q-052"></a>20. **BackgroundTasks versus Celery?**

→ <a id="ans-q-052"></a>In-process best-effort post-response work versus queued execution with explicitly designed durability, retries and recovery.

<a id="q-053"></a>21. **How do you safely receive large uploads?**

→ <a id="ans-q-053"></a>Bound size, stream/spool, validate ownership/type, safe storage paths and background parsing.

<a id="q-054"></a>22. **How do you report a streaming failure?**

→ <a id="ans-q-054"></a>Headers may already be committed; explicit completion/error events and disconnect handling.

<a id="q-055"></a>23. **SSE versus WebSockets?**

→ <a id="ans-q-055"></a>Server-to-client events versus bidirectional communication; connection lifetime and scaling needs.

<a id="q-056"></a>24. **What makes a good timeout/retry policy?**

→ <a id="ans-q-056"></a>Overall deadline plus stage limits; transient errors, bounded attempts, jitter and no retry multiplication.

<a id="q-057"></a>25. **How do you make a POST repeat-safe?**

→ <a id="ans-q-057"></a>Tenant-scoped key, request hash, unique durable operation, concurrent/in-progress policy and outbox where needed.

<a id="q-058"></a>26. **How do you deploy FastAPI safely?**

→ <a id="ans-q-058"></a>Pinned image/dependencies, runtime secrets, process/capacity budget, health checks and graceful shutdown.

<a id="q-059"></a>27. **Engine versus connection versus pool versus session?**

→ <a id="ans-q-059"></a>Engine configures dialect/connection infrastructure; connection communicates with the DB; pool bounds/reuses connections; session tracks a unit of work.

<a id="q-060"></a>28. **What does a SQLAlchemy session represent?**

→ <a id="ans-q-060"></a>Identity map and mutable persistence/transaction state; not a global cache or concurrency-safe shared object; connection acquired when needed.

<a id="q-061"></a>29. **Flush versus commit versus rollback?**

→ <a id="ans-q-061"></a>Flush sends SQL inside the current transaction; commit finalizes it; rollback abandons uncommitted changes; failed flush requires rollback before reuse.

<a id="q-062"></a>30. **Why use a request-scoped session?**

→ <a id="ans-q-062"></a>Clear ownership/cleanup and isolation between requests; explicit short transactions; independent background/concurrent work owns its own session.

<a id="q-063"></a>31. **Lazy loading versus eager loading?**

→ <a id="ans-q-063"></a>Relationship access triggers queries versus planned loading; joined/select-in strategies trade row multiplication against round trips.

<a id="q-064"></a>32. **How does an ORM create an N+1 problem?**

→ <a id="ans-q-064"></a>Initial collection query plus per-object relationship loads, often during serialization; inspect SQL and choose deliberate loading.

<a id="q-065"></a>33. **Why can scaling API replicas exhaust PostgreSQL?**

→ <a id="ans-q-065"></a>Replicas × workers × per-pool ceiling, plus overflow, jobs and rollout surge; inspect leaks/long transactions and budget against usable DB capacity.

<a id="q-066"></a>34. **Why avoid holding a DB transaction during an LLM call?** 60-MIN CORE

→ <a id="ans-q-066"></a>Occupies connections/locks through unpredictable external latency; remote effect is not atomic with DB; use short phases and version checks.

<a id="q-067"></a>35. **How do expand/backfill/contract migrations support rolling deployments?**

→ <a id="ans-q-067"></a>Add compatible schema, migrate data/readers/writers, remove old fields only after old versions/workers are gone; test intermediate compatibility.

<a id="q-068"></a>36. **Unit versus integration versus API test?**

→ <a id="ans-q-068"></a>Rule/component boundary; real collaborator interaction; observable HTTP behavior; categories can overlap and should test invariants.

<a id="q-069"></a>37. **What should you mock when testing an endpoint that calls an LLM?**

→ <a id="ans-q-069"></a>Control paid/network provider output/errors in routine tests; retain real orchestration; use separate real-DB tests and representative live AI evaluations.

<a id="q-070"></a>38. **How do FastAPI dependency overrides help testing?**

→ <a id="ans-q-070"></a>Replace the exact dependency callable with a controlled identity/repository/provider; restore overrides and manage app/lifespan isolation.

<a id="q-071"></a>39. **Why should some database tests use real PostgreSQL?**

→ <a id="ans-q-071"></a>Verify actual SQL, types, constraints, locks/isolation and commits; SQLite/dictionary mocks do not establish those guarantees; isolate DB/schema or correctly owned transactions.

<a id="q-072"></a>40. **How do you test timeout, retry and authentication/authorization failures?**

→ <a id="ans-q-072"></a>Controlled clock/stubs, bounded attempts/deadlines and cleanup; expired/wrong-scope identities; no provider call/data leak after denial; verify persisted effects and separate real auth tests.

<a id="q-073"></a>41. **Why set `X-Accel-Buffering: no` on FastAPI SSE streaming responses?**

→ <a id="ans-q-073"></a>Prevents NGINX/reverse proxies from buffering token chunks in memory before flushing to the client, preserving real-time TTFT.

<a id="q-074"></a>42. **How do you stop burning LLM output tokens when a browser closes an SSE stream early?**

→ <a id="ans-q-074"></a>Check `await request.is_disconnected()` inside the generator and catch `asyncio.CancelledError` in a `finally` block to close the upstream model stream.

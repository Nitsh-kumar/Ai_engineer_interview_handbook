# Hands-on Practice Checklist

Twenty small exercises use concepts already taught here. Write code or SQL where appropriate; explain diagnosis/design exercises aloud. The completion checks show what to demonstrate, not an entire solution.

| # | Exercise | Completion check / reference |
| --- | --- | --- |
| 1 | Implement a decorator that records elapsed time and preserves the wrapped function's metadata. | Works for the intended sync function; records failures without swallowing exceptions. [Python](../docs/01-python/README.md) |
| 2 | Implement a generator that reads or yields records incrementally. | Explain one-pass consumption, cleanup and memory behavior. [Python](../docs/01-python/README.md) |
| 3 | Reproduce and fix a mutable-default bug; show a shallow-copy nested-mutation surprise. | Explain which references alias and why the fix works. [Python](../docs/01-python/README.md) |
| 4 | Write bounded concurrent async calls; choose threads, processes or async for three I/O/CPU scenarios. | Demonstrate a concurrency cap, timeout/cleanup behavior and the reason for each choice. [Python](../docs/01-python/README.md) |
| 5 | Implement an idempotent POST around a durable operation record. | Repeated and concurrent same-key requests do not duplicate the effect; mismatched payloads have a defined response. [Backend](../docs/02-backend-fastapi/README.md) |
| 6 | Find a blocking call inside `async def` and fix the execution boundary. | Explain how the old version delays other requests and how the new version is bounded. [Backend](../docs/02-backend-fastapi/README.md) |
| 7 | Specify a deadline/retry policy and test timeout, exhausted retry and authentication-denial paths. | Bound total attempts/time; permanent failures are not retried; denied calls do not reach the LLM. [Testing](../docs/02-backend-fastapi/12-testing-a-database-plus-llm-endpoint.md#testing-a-database-plus-llm-endpoint) |
| 8 | Trace a FastAPI request, then test it with a dependency override for the model provider. | Explain middleware/dependencies/validation/serialization; restore overrides and verify the returned schema. [Backend](../docs/02-backend-fastapi/README.md) |
| 9 | Join tenants, documents and jobs to report each tenant's document/job totals, including tenants with none. | Handle LEFT JOIN filtering and avoid multiplied counts. [SQL](../docs/03-sql-databases/README.md) |
| 10 | Use a window function to return the latest job per document. | Define a deterministic timestamp-plus-ID tie-breaker. [SQL](../docs/03-sql-databases/README.md) |
| 11 | Choose a composite index for a tenant-filtered ordered query and inspect its EXPLAIN plan. | Explain column order, estimated/actual rows and read/write trade-offs. [SQL](../docs/03-sql-databases/README.md) |
| 12 | Walk through two transactions racing to consume the last unit of credit. | Identify the invariant and explain a safe update/lock/isolation approach. [Transactions](../docs/03-sql-databases/README.md) |
| 13 | Spot ORM N+1 access in a document/author response and choose an eager-loading strategy. | Predict query count and discuss joined-row multiplication. [ORM](../docs/02-backend-fastapi/11-orm-persistence-sessions-and-transaction-ownership.md#orm-persistence-sessions-and-transaction-ownership) |
| 14 | Calculate connection ceilings before/after replica scaling, including workers, overflow and rollout surge. | Compare with the usable database budget; distinguish pool wait from query time. [ORM](../docs/02-backend-fastapi/11-orm-persistence-sessions-and-transaction-ownership.md#orm-persistence-sessions-and-transaction-ownership) |
| 15 | Design request-scoped session ownership and an expand/backfill/contract migration. | Place commit/rollback boundaries; keep an LLM call outside the transaction; support old/new application versions. [ORM and migrations](../docs/02-backend-fastapi/11-orm-persistence-sessions-and-transaction-ownership.md#orm-persistence-sessions-and-transaction-ownership) |
| 16 | Diagnose a failed RAG answer using extracted text, chunks, candidates, final context and citations. | Identify the first failed stage rather than changing the prompt blindly. [RAG](../docs/09-rag/README.md) |
| 17 | Choose prompting, RAG or fine-tuning for three task descriptions. | Separate missing knowledge from behavior adaptation; state quality/cost checks. [LLM decision framework](../docs/06-llm-internals-inference/README.md) |
| 18 | Trace an agent tool timeout after an uncertain external effect. | Separate proposed action from execution; reconcile before retrying a mutation. [Agents](../docs/10-agents/README.md), [MCP](../docs/11-mcp/README.md) |
| 19 | Explain one real project's request/data flow and your personal implementation boundary without notes. | Use verified facts, identify the source of truth and mark unknowns. Project drill |
| 20 | Diagnose a latency rise with low API CPU using a hypothetical trace or a permitted real incident. | Separate queue, pool, database, retrieval and model time; propose one evidence-based mitigation. [System design](../docs/12-ai-system-design/README.md) |

## 12.6 Python, Backend & SQL Fundamentals Coding Drill (Priority 1 — 4 Implementations)

5-STEP CODING RECONSTRUCTION WORKFLOW **Reconstruct From Invariants—Never Memorize Lines by Rote**

When writing code or SQL in a live interview, walk the interviewer through these **5 steps aloud**:

1. **State the input/output contract:** Types, return structure, and error exceptions (e.g., sync vs async callable, empty input behavior).
2. **Identify the core invariant:** The one rule that must never be violated (e.g., *“retained overlap + new words must never exceed `max_tokens`”* or *“ambiguous post-send errors must never delete the idempotency record”*).
3. **Write the minimal correct implementation:** Keep control flow flat, validate parameters at the top, and use standard library primitives.
4. **Test 4 classes of inputs aloud:** (a) Normal path, (b) Boundary/edge case (`k=0`, empty list, exact cap), (c) Failure/timeout case, and (d) Malformed/invalid input.
5. **State production extensions:** Explain what changes when moving from a single-process teaching snippet to multi-worker production (e.g., replacing an in-memory `dict` with PostgreSQL/Redis + TTL).

## 12.7 Applied AI Live-Coding Round Drill (Priority 2 — 7 Implementations)

After securing the Python/SQL fundamentals in §12.6, practise reconstructing these seven applied AI utilities using the 5-step workflow above. Pay special attention to the invariant checks in #4 (`DualTokenBucketLimiter`), #5 (`recursive_token_chunker`), and #7 (`execute_idempotent_tool`).

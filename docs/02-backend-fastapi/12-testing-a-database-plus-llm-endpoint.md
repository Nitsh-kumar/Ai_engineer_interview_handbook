---
title: "Testing a database-plus-LLM endpoint"
original_id: "2.12"
part: "02-backend-fastapi"
priority: P0
status: todo
last_verified: ""
tags: []
---

# Testing a database-plus-LLM endpoint

## Interview question

What would you test in a FastAPI endpoint that calls a database and an LLM?

## Key takeaway

Keep application tests controlled, database tests realistic and AI quality evaluations representative. A passing mock-based endpoint test proves orchestration behavior, not model intelligence.

🧩 Understand it

## Concept

A useful test establishes behavior at a chosen boundary. A unit test checks one rule or component with controlled dependencies. An integration test checks collaborating components, such as a repository against PostgreSQL. An API test checks observable HTTP behavior through the application. A contract/schema test checks compatibility of request, response or provider/tool formats. These categories overlap: an API test with a real test database is also an integration test.

Testing should answer what the caller can rely on, including failure behavior. A high code-coverage percentage does not prove correct authorization, safe retries or meaningful answers. Separate deterministic application correctness from statistical AI quality. Both matter, but they need different evidence.

## How it works

Start with business invariants: a tenant cannot read another tenant's document; an unauthorized request does not call the model; invalid inputs do not incur provider cost; a completed operation is stored once; a timeout produces the documented response and state. Then choose the narrowest test boundary that can expose each likely failure.

| Boundary | Keep real | Replace/control | Useful assertion |
| --- | --- | --- | --- |
| Unit: cost calculation | Calculation and validation logic | Token counts/configuration | Boundary values and rounding policy |
| Unit: answer service | Orchestration and decisions | Repository/provider interfaces | No model call when access fails |
| Integration: persistence | ORM, driver, PostgreSQL schema | External model | Tenant filtering, constraints and rollback |
| API | Routing, validation, serialization, policy | Provider; database as appropriate | Status, response schema and side effects |
| Contract | Parser/schema and adapter | Recorded synthetic provider response | Required fields, allowed evolution, error handling |
| AI evaluation | Prompt/retrieval/model under evaluation | Fixed approved inputs and corpus | Grounding, task success, quality/cost/latency |

A stub returns selected outputs; a mock can additionally record interactions and verify them. Mock an external paid model or unstable network boundary in routine application tests. Do not replace the database with a dictionary in every test and then claim PostgreSQL isolation, constraints or SQL correctness were verified. Likewise, replacing authentication with an always-valid user makes endpoint tests convenient but leaves token verification untested. Keep separate tests for the real authentication implementation.

Dependency overrides let FastAPI inject test implementations for a session, repository, identity or provider. Override the same dependency callable that the application uses. Restore overrides after every test, including failures. Shared mutable overrides can leak between tests and make parallel execution unsafe; use isolated app instances or disciplined fixture ownership.

For async code, use an async-aware test runner and client when the test must await database operations. Pytest is one common test runner; AnyIO can execute marked async test functions. FastAPI documents HTTPX `AsyncClient` with `ASGITransport` for this purpose. An in-process ASGI request does not reproduce real network, reverse-proxy or deployment behavior. HTTPX transport does not itself trigger application startup/shutdown, so tests depending on lifespan-created pools need explicit lifespan management or fixtures that create and close those resources.

Test database isolation has two common strategies. A disposable database/schema per test worker gives realistic commits and supports concurrency cases, but needs cleanup and migration setup. A fixture-owned outer transaction can be rolled back after each test for speed. However, a session rollback at the end cannot undo commits that already escaped that transaction. If application code commits, configure sessions to join a fixture-owned transaction using an appropriate savepoint strategy; SQLAlchemy 2.0 documents `join_transaction_mode="create_savepoint"`. The application's operations must actually use that connection, and driver/database savepoint behavior matters. A separately connected worker cannot see uncommitted test setup. Choose a committed disposable database for such cases rather than pretending transaction rollback spans every process.

## Example

Illustrative API test shape; it assumes a test app with `get_model` injection and an existing authenticated `client` fixture. The fixture supplies any required application lifespan, test database and valid credentials. The example asserts behavior, not personal experience:

```python
from unittest.mock import AsyncMock

async def test_answer_uses_controlled_model(app, client):
    fake_model = AsyncMock()
    fake_model.answer.return_value = {
        "text": "Approved evidence-based answer", "citations": ["doc-7"]
    }
    app.dependency_overrides[get_model] = lambda: fake_model
    try:
        response = await client.post(
            "/v1/answers", json={"document_id": "doc-7", "question": "Why?"}
        )
        assert response.status_code == 200
        assert response.json()["citations"] == ["doc-7"]
        fake_model.answer.assert_awaited_once()
    finally:
        app.dependency_overrides.pop(get_model, None)
```

`get_model`, route fields and fixtures are application-specific placeholders. A standalone async client is commonly constructed with `AsyncClient(transport=ASGITransport(app=app), base_url="http://test")`. Its base URL labels requests; it does not launch a server. Use the runner's async support rather than invoking this coroutine as an ordinary synchronous function.

Extend the same controlled provider with a sequence: first call raises your adapter's retryable rate-limit exception, second succeeds. Assert two attempts, bounded elapsed budget, expected operation state and a single persisted result. Inject a fake clock/sleep function so the test need not wait through real backoff. For a permanent validation error assert one attempt. For exhausted retries assert a documented error and recoverable state. Test the retry policy at the component that owns it so SDK retries and application retries do not silently multiply.

For timeout coverage, a stub can wait until cancelled and record cleanup. Assert the application deadline, cancellation propagation where supported, released database session and final operation state. An immediate `TimeoutError` stub tests error mapping, but does not establish that the real HTTP client's network timeout is configured correctly. Keep a smaller adapter-level test for that configuration and its exception mapping. Never infer that local cancellation undid a remote provider side effect.

For database rollback, create a valid job and force the next required write to violate a real constraint in the same transaction. Check from a fresh session that neither business change committed. Also assert the session is not left checked out after the request. For authentication, test missing, malformed, expired, wrong-issuer and wrong-audience credentials according to the token policy. For authorization, use a valid identity from tenant A requesting tenant B's known document: verify the agreed 403/404 policy, no result leak, no provider call and no cross-tenant cache hit. A 404 concealment policy is deliberate API design, not proof by itself that authorization worked.

🗣️ Say it: your ~60-second answer

## Strong answer

I would test input validation, real authentication separately, and tenant/resource authorization before any expensive provider call. Service tests would use a controlled provider to check prompt inputs, success, malformed responses, refusal, timeout and bounded retry decisions. Database integration tests would cover scoped queries, constraints, transaction rollback and idempotent writes against PostgreSQL. API tests would verify status codes, response schema and persisted effects, including duplicate concurrent requests. I would also test cancellation and cleanup. Finally, a separate evaluation set would measure actual model answer quality; a mocked model cannot establish grounding or task success.

⚠️ Defend it: what breaks and what it costs

## Failure modes

Only testing HTTP 200 misses rejected access and partial writes. An over-mocked repository hides a missing tenant filter. Checking that a function was called does not verify its arguments or final business effect. Tests accidentally call a paid provider because the wrong dependency was overridden. An override authenticates every request and masks broken credentials. Test order matters because records or globals leak. Async resources are created in the wrong event loop. Retried requests double-charge or create duplicate rows. A mocked timeout passes while the deployed client has no overall deadline. An endpoint returns malformed provider output without validating its response contract.

A rollback-only suite can miss commit-time failures or background work that uses a different connection. Add targeted committed-transaction tests for those cases. Test the actual business conflict: two concurrent requests with the same idempotency key should coordinate through the real uniqueness mechanism, not a sequential in-memory substitute.

## Trade-offs

Unit tests are fast and isolate failures but cannot validate the deployed system. Integration tests reveal wiring and database behavior but require controlled infrastructure. End-to-end tests exercise more boundaries but are slower and harder to diagnose. Use a small set for critical journeys rather than repeating every rule at every layer. Live AI evaluations capture real behavior but need representative inputs, version tracking and accepted statistical variation. Model-graded checks can help scale evaluation, but deterministic validators and human review of meaningful failures remain necessary.

🧪 Self-test: answer these aloud before moving on

## Follow-up questions

- What should remain deterministic? Request validation, authorization decisions, retry counts under controlled conditions, schemas and persistence invariants.
- Must real model output match a fixed string? Usually evaluate meaning, evidence and allowed structure; exact matches fit tightly constrained classification labels more than summaries.
- Can a seeded or temperature-zero model replace application tests? No. Output repeatability is not a guarantee of correctness, and provider behavior can change.
- Why not run every test against the real provider? Cost, latency, quotas and output variability make diagnosis difficult; maintain a smaller deliberate live contract/evaluation suite.
- Does SQLite substitute for PostgreSQL? It can aid some fast checks but differs in types, locking, SQL and constraints. Verify production-specific behavior on PostgreSQL.

**🚧 Interview depth ends here.** You are done with this topic when you can answer the ❓ question above *aloud in about 60 seconds*: key takeaway + one example + one failure mode. Rate yourself on the recall card. Saw an unfamiliar term? Click the dotted term for a one-line definition, or press P to park it. Don't open a new tab.

Sources and version notes: [FastAPI testing](https://fastapi.tiangolo.com/tutorial/testing/), [dependency overrides](https://fastapi.tiangolo.com/advanced/testing-dependencies/), [async tests and lifespan caveat](https://fastapi.tiangolo.com/advanced/async-tests/), [SQLAlchemy external transaction test recipe](https://docs.sqlalchemy.org/en/20/orm/session_transaction.html#joining-a-session-into-an-external-transaction-such-as-for-test-suites), and [Python AsyncMock](https://docs.python.org/3/library/unittest.mock.html#unittest.mock.AsyncMock). Tool names identify illustrative options, not skills the reader is assumed to have used.

---
title: "Architecture D — Multi-tenant GenAI application"
original_id: "10.6"
part: "12-ai-system-design"
priority: P0
status: todo
last_verified: ""
tags: []
---

# Architecture D — Multi-tenant GenAI application

```sql
# PostgreSQL Row-Level Security (RLS): DDL Policy + Fail-Closed Transaction Scope
# 1. One-time migration DDL (setting a session variable alone does NOTHING without a policy + non-bypass role!):
#    ALTER TABLE tenant_documents ENABLE ROW LEVEL SECURITY;
#    ALTER TABLE tenant_documents FORCE ROW LEVEL SECURITY;  -- Enforces policy even for the table owner!
#    CREATE POLICY tenant_isolation_policy ON tenant_documents
#        FOR ALL TO app_tenant_user
#        USING (tenant_id = current_setting('app.current_tenant_id', true)::uuid)
#        WITH CHECK (tenant_id = current_setting('app.current_tenant_id', true)::uuid);
#    -- Note: SUPERUSER roles and roles with BYPASSRLS always bypass RLS; connect as app_tenant_user.

from contextvars import ContextVar
from contextlib import asynccontextmanager

current_tenant_var: ContextVar[str | None] = ContextVar("current_tenant_id", default=None)

@asynccontextmanager
async def tenant_scoped_db_session(pool):
    tenant_id = current_tenant_var.get()
    if not tenant_id:
        raise PermissionError("Fail-Closed: Missing authenticated tenant_id in ContextVar!")
    async with pool.acquire() as conn:
        async with conn.transaction():
            # Transaction-local (is_local=true) config resets automatically on commit/rollback
            await conn.execute("SELECT set_config('app.current_tenant_id', $1, true)", tenant_id)
            yield conn
```

## Interview question

“Where could cross-tenant data leak even if all SQL queries are correct?”

## Key takeaway

Trace the tenant boundary through every component. Security, fairness and cost attribution all need explicit tenancy rules.

🧩 Understand it

## Concept

A multi-tenant application shares infrastructure while isolating each customer's data, permissions, capacity and billing. A tenant boundary is a system-wide invariant, not just a database column.

## How it works

**Step 1: resolve tenant identity at ingress.** Validate the caller and membership, then derive an immutable tenant context for the request. Every database operation, object-storage reference, search filter, cache key, queued job and trace must carry the correct scope. Do not let a tool or prompt replace that context.

**Step 2: select an isolation model.** Shared tables with tenant IDs can be economical; PostgreSQL row-level security adds database enforcement when configured and tested correctly. Schema-per-tenant or database-per-tenant offers different operational and isolation properties. Dedicated search indexes or compute may be appropriate for a regulated or unusually large tenant. Tenant ID fields alone do not prove isolation.

**Step 3: enforce fair use.** A global model quota must coexist with per-tenant request, token, concurrent-work and daily spend budgets. Keep interactive and batch work separate. A scheduler can allocate weighted capacity and prevent one tenant's reindex from monopolizing workers. The API may return a clear 429 for tenant limits and a different availability error when the service itself lacks capacity.

**Step 4: make configuration versioned.** Store tenant prompts, model policy, retention, data location and allowed tools as validated configuration. Include relevant versions in caches and audits. Tenant-supplied system prompts cannot grant new backend privileges. PostgreSQL handles metadata and accounting; vector search may be shared with enforced filters or physically separated. Background queues carry validated tenant context and workers revalidate access when appropriate.

**Step 5: make deletion and recovery complete.** Deletion covers source objects, chunks, embeddings, cache entries and retained application records under the agreed policy. Backups have a separate retention and restore process; document how restored systems reapply deletion records. Audit cross-tenant access attempts. Evaluate retrieval leakage using adversarial test tenants containing recognizable documents.

## Example

Assume 100 tenants and 300,000 tokens/minute of usable model capacity. A single tenant bursting to 250,000 tokens/minute can starve the rest despite low total user count. An illustrative scheduler might reserve a base share and allow tenants to borrow idle capacity up to a cap. This is a product policy, not a universal allocation. At 1,000 active tenants, database-per-tenant migrations may become an important operational cost.

🗣️ Say it: your ~60-second answer

## Strong answer

“Through search filters, answer caches, object storage links, queued jobs, logs or agent tools. I would derive tenant identity from authentication and pass it through each boundary. Cache keys and retrieval filters need that scope, and workers must not trust arbitrary tenant fields from job payloads. I would test isolation end to end with two tenants and deliberately overlapping document names.”

⚠️ Defend it: what breaks and what it costs

## Failure modes

A reused pooled connection can retain session context if isolation relies on mutable connection settings without proper transaction/reset handling. A shared semantic cache can reveal another tenant's answer. A huge tenant can exhaust connection pools or model quota. Logs may disclose prompts even when the user-facing API is isolated. Failover to an unapproved region may violate data-location commitments.

## Trade-offs

Shared infrastructure lowers cost and makes upgrades easier; dedicated infrastructure improves isolation and predictability at higher operational cost. Strict reservations protect tenants but leave capacity idle. Per-tenant customization improves flexibility and expands the evaluation matrix.

🧪 Self-test: answer these aloud before moving on

## Follow-up questions

How do you move one tenant to dedicated infrastructure? Can support staff impersonate customers? What is your retention policy? How do you attribute retries to cost?

**🚧 Interview depth ends here.** You are done with this topic when you can answer the ❓ question above *aloud in about 60 seconds*: key takeaway + one example + one failure mode. Rate yourself on the recall card. Saw an unfamiliar term? Click the dotted term for a one-line definition, or press P to park it. Don't open a new tab.

**🔬 Visual cheat sheet (optional): diagram, traps and production rules**

SYSTEM DESIGN BLUEPRINT D**Multi-Tenant GenAI Platform — Isolation, Noisy-Neighbor Fair Queuing & RLS**

**💡 Architecture Walk-Through:** In a B2B SaaS GenAI platform, two failure modes are existential: **Cross-Tenant Data Bleed** and **Noisy-Neighbor Quota Starvation** (Tenant A uploads 5,000 PDFs and exhausts your global Azure OpenAI TPM quota so Tenant B's interactive chat fails with HTTP 429). Solve both across 4 boundaries:

![Architecture D Multi-Tenant GenAI Platform Blueprint](../../assets/diagrams/12-ai-system-design-architecture-d-multi-tenant-genai-application-1.svg)

Figure 10.5 — Architecture D: Multi-Tenant GenAI defense-in-depth across ingress token buckets, scoped cache keys, Postgres RLS, vector namespaces, and FinOps token attribution.

---
title: "Architecture B — Enterprise document assistant"
original_id: "10.4"
part: "12-ai-system-design"
priority: P0
status: todo
last_verified: ""
tags: []
---

# Architecture B — Enterprise document assistant

```python
# Two-Stage Enterprise Security Trimming (Index Pre-Filter + Authoritative Ledger Gate)
async def retrieve_enterprise_authorized_chunks(query: str, user_principal: dict, search_idx, acl_ledger_db) -> list[dict]:
    principals = [f"user:{user_principal['sub']}"] + [f"group:{g}" for g in user_principal["groups"]]

    # Stage 1: Index-level pre-filtered hybrid retrieval
    candidates = await search_idx.hybrid_search(
        query=query,
        top_k=20,
        filter_expr={"tenant_id": user_principal["tenant_id"], "allowed_principals_any": principals},
    )
    if not candidates:
        return []

    # Stage 2: Authoritative Postgres ACL & Tombstone check on candidate doc_ids (closes webhook lag)
    doc_ids = list({c["doc_id"] for c in candidates})
    live_allowed_docs: set[tuple[str, int]] = await acl_ledger_db.fetch_authorized_doc_versions(
        tenant_id=user_principal["tenant_id"], doc_ids=doc_ids, principals=principals
    )
    # Only pass chunks belonging to currently active, non-deleted, authorized document versions
    return [c for c in candidates if (c["doc_id"], c["doc_version"]) in live_allowed_docs][:6]
```

## Interview question

“Our internal assistant returned an HR document to an unauthorized employee. What would you investigate?”

## Key takeaway

Enterprise retrieval quality includes permission correctness and freshness. Document text changes are only one class of synchronization event.

🧩 Understand it

## Concept

An enterprise assistant extends RAG with changing source permissions, connectors, document lineage and auditability. Its distinguishing problem is keeping searchable evidence aligned with authoritative enterprise access rules.

## How it works

**Step 1: identify sources and identity.** Establish which repository owns each file, which identities/groups can read it, and how deletions and permission changes arrive. The API derives identity from a validated token. It does not trust a request field saying `tenant_id` or `is_admin`. Group memberships may be large or stale; define the refresh and revocation behavior.

**Step 2: build a connector and change ledger.** A scheduled or event-driven connector discovers content changes and writes durable source IDs, version identifiers, ACL versions and change cursors into PostgreSQL. A queue carries processing references. Workers fetch approved content into object storage, parse supported formats and build searchable chunks with source/page references. Cache connector tokens securely and bound per-source requests to avoid being throttled.

**Step 3: bind search to access.** Store tenant and document permission metadata with searchable content. Push permission filters into retrieval where possible, then validate selected document access before context construction when the risk model requires it. Rechecking only after generation is too late. If source authorization cannot be confirmed, fail closed for that content. Permission metadata needs its own update path: a file can become restricted without its text changing.

**Step 4: add operational visibility.** Track source scan delay, latest successful cursor, ingestion age, ACL synchronization age and documents unavailable due to permission uncertainty. Audit access decisions and document identifiers without indiscriminately logging document bodies. The user should see which document/version supports a claim and when the source was updated.

**Step 5: scale connectors and serving independently.** A large repository reindex should not consume all query model quota or database connections. Use separate worker queues, connector budgets and embedding batches. Split search infrastructure when corpus size or ACL filtering load requires it, with PostgreSQL remaining the authoritative metadata/job store. Cache only within a verified access scope.

## Example

Assume 20 departments, 500,000 files and 1% daily changes: 5,000 changed files/day. At an assumed 20 chunks/file that is 100,000 chunks/day to embed, excluding deletes and retries. If the source allows 10 fetches/second, a full 500,000-file content fetch takes at least about 13.9 hours even before parsing and network overhead. Incremental discovery is therefore a functional necessity, not an optional optimization. An access revocation objective of five minutes must be reflected in connector polling, caches and permission checks.

🗣️ Say it: your ~60-second answer

## Strong answer

“I would first contain the affected retrieval path and inspect the request's verified identity, tenant scope, indexed ACL version and cache key. I would check whether permission updates were processed separately from content changes. The retrieved chunks and model context tell us whether the leak happened before generation. I would add a regression test for that user/document pair and confirm deletion and cache invalidation behavior before reopening the path.”

⚠️ Defend it: what breaks and what it costs

## Failure modes

Incremental cursors can be lost, causing missed changes or expensive rescans. An expired connector credential silently stops freshness unless monitored. Group changes invalidate previously valid cache entries. Malicious content can contain prompt-injection instructions; retrieved text remains untrusted data. A backup restore can reintroduce deleted documents unless tombstones and reconciliation are applied.

## Trade-offs

Fresh source authorization improves revocation behavior but adds latency and dependence on source availability. Indexed ACLs make retrieval faster but need a defined staleness bound. Department-specific indexes ease isolation while increasing operational work and cross-department search complexity.

🧪 Self-test: answer these aloud before moving on

## Follow-up questions

What if a user belongs to thousands of groups? How do you handle an inaccessible source? Can citations reveal restricted titles? How do you propagate deletions?

**🚧 Interview depth ends here.** You are done with this topic when you can answer the ❓ question above *aloud in about 60 seconds*: key takeaway + one example + one failure mode. Rate yourself on the recall card. Saw an unfamiliar term? Click the dotted term for a one-line definition, or press P to park it. Don't open a new tab.

**🔬 Visual cheat sheet (optional): diagram, traps and production rules**

SYSTEM DESIGN BLUEPRINT B**Enterprise Document Assistant — Connectors, ACL Ledger & Zero-Leak Revocation**

**💡 Architecture Walk-Through:** Enterprise search across SharePoint, Google Drive, Confluence, and Jira fails on **Permission Drift** if ACL changes require re-embedding millions of chunks. Separate **Content Indexing** from the **Document ACL Ledger**:

1. **Dual Sync Channels:** Content webhooks re-parse/re-embed modified text, while ACL webhooks update `allowed_principals` metadata in milliseconds without re-embedding vectors.
2. **Two-Stage Security Trimming:** Fast pre-filter in the search index (`acl_groups && user_groups`) followed by a live **Authoritative Permission Ledger Check** on the final Top-6 `doc_id`s before prompt injection to close webhook propagation lag.

![Architecture B Enterprise Document Assistant Blueprint](../../assets/diagrams/12-ai-system-design-architecture-b-enterprise-document-assistant-1.svg)

Figure 10.3 — Architecture B: Decoupling the fast Postgres ACL/Tombstone Ledger from heavy vector re-indexing closes the revocation consistency window.

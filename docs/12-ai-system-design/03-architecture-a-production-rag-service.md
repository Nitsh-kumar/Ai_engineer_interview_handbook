---
title: "Architecture A — Production RAG service"
original_id: "10.3"
part: "12-ai-system-design"
priority: P0
status: todo
last_verified: ""
tags: []
---

# Architecture A — Production RAG service

```python
# Production Hybrid RAG Orchestrator with Reranker Circuit Breaker & Citation Check
import asyncio, re

async def serve_rag_query(query: str, auth_ctx: dict, dense_idx, bm25_idx, reranker, llm) -> dict:
    acl_filter = {"tenant_id": auth_ctx["tenant_id"], "groups_any": auth_ctx["groups"]}

    # 1. Parallel Pre-Filtered Hybrid Retrieval
    dense_task = asyncio.create_task(dense_idx.search(query, top_k=40, filters=acl_filter))
    bm25_task = asyncio.create_task(bm25_idx.search(query, top_k=40, filters=acl_filter))
    dense_hits, bm25_hits = await asyncio.gather(dense_task, bm25_task)

    # 2. Reciprocal Rank Fusion (k=60)
    fused = reciprocal_rank_fusion([dense_hits, bm25_hits], k=60)[:25]
    if not fused:
        return {"answer": "I could not find authorized documents matching your query.", "citations": []}

    # 3. Cross-Encoder Reranker with 350ms Circuit Breaker Fallback
    try:
        async with asyncio.timeout(0.35):
            ranked = await reranker.rerank(query, fused, top_n=6)
    except TimeoutError:
        ranked = fused[:6]  # Graceful degradation to RRF rank order

    # 4. Grounded Generation + Citation Verification
    valid_ids = {c["chunk_id"] for c in ranked}
    answer = await llm.generate_grounded(query=query, chunks=ranked)
    cited_ids = [cid for cid in re.findall(r"\[([A-Za-z0-9_-]+)\]", answer) if cid in valid_ids]
    return {"answer": answer, "citations": cited_ids, "degraded_reranker": ranked is fused[:6]}
```

## Interview question

“How would you productionize a notebook RAG demo?”

## Key takeaway

A reliable RAG system manages evidence identity, access, freshness and evaluation. Adding an LLM endpoint is the smallest part of the production design.

🧩 Understand it

## Concept

A production RAG service retrieves authorized evidence and constructs an answer under a latency and cost budget. It has two distinct paths: preparing searchable content and serving a question.

## How it works

**Step 1: begin with one useful synchronous request.** FastAPI authenticates the caller, validates a bounded question, resolves tenant and permission context, retrieves candidate chunks, builds a bounded context and calls the model. The response returns answer text, citation identifiers and an answer/request ID. Streaming improves perceived responsiveness but does not make the answer finish sooner. Validate citation identifiers against the selected evidence.

**Step 2: add persistence for things that must survive restart.** PostgreSQL stores documents, versions, ownership, ingestion state and feedback. Blob/object storage holds original files and parsed artifacts. Start with pgvector in PostgreSQL when the workload fits: shared transactions and metadata simplify consistency. A dedicated search/vector service is justified by measured retrieval scale, filtering, hybrid search or independent operational needs. The raw file, database metadata and vector index have different responsibilities.

**Step 3: move ingestion off the request path.** The upload endpoint creates a job and durable submission intent; workers parse, chunk, embed and publish a version. A broker absorbs bursts. Use the outbox approach from Part 5 when database commit and broker publishing must agree. Keep the previous version searchable until the replacement is complete. Queries filter for the published version, not partial batches.

**Step 4: add selective caches.** Cache public/static metadata, embeddings for repeated normalized text, and permission-scoped retrieval results. An answer cache key needs tenant, authorization scope, query representation, corpus version, prompt version and model configuration. A semantic cache can return a confidently wrong answer for superficially similar questions. Start with exact caching where semantics and freshness are clear.

**Step 5: add capacity and failure controls.** Pool database and HTTP connections. Limit model calls across replicas. API replicas serve network waits; parser workers need separate CPU/memory limits. Apply the shared deadline, retry and breaker policy from §10.2. Keep interactive model quota separate from batch embedding quota when deployments or scheduling permit.

| Path | Ordered component flow | Boundary that matters |
| --- | --- | --- |
| Question | API/permission check → authorized retrieval → context/model → answer/citations | Only authorized published evidence reaches the model |
| Upload | Durable ingestion job → parse/chunk/embed → publish document version → retrieval | Partial versions remain invisible until validated |

## Example

Assume 5 peak questions/second, 6-second mean response duration, 100,000 chunks and 1,536-dimensional float32 embeddings. There are roughly 30 in-flight requests. Raw vector values occupy about 614 MB in decimal units: 100,000 × 1,536 × 4. Text, row overhead, indexes, replicas and backups add storage; do not quote 614 MB as the database size. If each answer uses 3,000 input and 500 output tokens, peak demand averages 1.05 million total tokens/minute before retries and provider-specific accounting.

Measure a representative filtered query set before selecting an approximate index or splitting services. A filter that leaves few authorized chunks can alter recall and query plans. Test recall, latency and access control together.

🗣️ Say it: your ~60-second answer

## Strong answer

“I would separate ingestion from query serving, persist document versions and job states, and enforce permissions during retrieval. I would add a bounded API, pooled clients, model rate limits, timeouts and traces. Then I would test retrieval recall and grounded answers with a small representative dataset. I would choose pgvector first if it meets filtering and latency needs, rather than adding another database immediately.”

⚠️ Defend it: what breaks and what it costs

## Failure modes

An upload acknowledged before durable recording can disappear. A failed batch can expose half a document unless publication is versioned. An embedding-model change makes old and new vectors incomparable unless explicitly supported. Provider throttling can increase queueing and tail latency. Returning a cached answer after access revocation leaks information. Treat security filters as mandatory and relevance enhancements as selectively degradable.

## Trade-offs

Reranking improves evidence selection at additional latency and cost. More context may improve coverage while reducing precision. A separate vector service isolates load but adds consistency and deletion coordination. Synchronous answers simplify clients; long analyses may be better as asynchronous jobs.

🧪 Self-test: answer these aloud before moving on

## Follow-up questions

How are deleted documents removed from cached answers? How do you change embedding models? What happens when the reranker fails? How do you detect a retrieval regression?

**🚧 Interview depth ends here.** You are done with this topic when you can answer the ❓ question above *aloud in about 60 seconds*: key takeaway + one example + one failure mode. Rate yourself on the recall card. Saw an unfamiliar term? Click the dotted term for a one-line definition, or press P to park it. Don't open a new tab.

**🔬 Visual cheat sheet (optional): diagram, traps and production rules**

SYSTEM DESIGN BLUEPRINT A**Production RAG Service — End-to-End Online & Async Architecture**

**💡 Architecture Walk-Through (How to draw & narrate this in 3 minutes):**

1. **Ingress & Security Gate:** API Gateway authenticates the JWT, extracts `tenant_id` and ACL groups, enforces dual RPM/TPM rate limits, and checks a **Tenant-Scoped Semantic/Exact Cache**.
2. **Query Understanding & Parallel Hybrid Retrieval:** Query Rewriter resolves conversation coreferences; then **BM25 Lexical Search** and **Dense Vector Search (HNSW)** execute concurrently with **mandatory Pre-Filter ACLs** (``WHERE tenant_id = `1 AND acl<sub>g</sub>roups &&2``).
3. **RRF Fusion & Reranking:** Top-50 lexical + Top-50 dense hits merge via Reciprocal Rank Fusion (k=60), deduplicate by `(doc_id, chunk_id)`, and pass Top-30 to a Cross-Encoder Reranker with an 800ms circuit breaker fallback.
4. **Grounded Streaming & Async Telemetry:** Prompt Assembler packs Top-6 parent chunks in XML delimiters; LLM streams tokens over SSE while an async worker logs OpenTelemetry spans and runs sampled RAG Triad evaluations.

![Architecture A Production RAG Service Blueprint](../../assets/diagrams/12-ai-system-design-architecture-a-production-rag-service-1.svg)

Figure 10.2 — Architecture A: Production RAG Service combining pre-filtered hybrid retrieval, circuit-broken cross-encoder reranking, citation verification, and asynchronous RAG Triad evaluation.

### ✅ Key Design Wins

- **Circuit-Broken Reranker:** If Cross-Encoder latency exceeds 350ms, fall back gracefully to RRF fused order rather than failing the request.
- **Abstention Threshold:** Skip LLM generation if top reranker score < τ to save tokens and eliminate ungrounded guessing.

### ⚠️ Production Failure Modes

- **Post-Filter Starvation:** Running Top-K vector search globally and filtering by tenant afterward returns 0 results for small tenants.
- **Phantom Citations:** LLM invents `[doc_99]` not present in the retrieved context unless verified post-generation.

### 🎯 ~4-YoE Production Rule

- Include `(tenant_id, acl_scope_hash, index_version, prompt_version)` in every RAG cache key so permission changes never leak cached answers.

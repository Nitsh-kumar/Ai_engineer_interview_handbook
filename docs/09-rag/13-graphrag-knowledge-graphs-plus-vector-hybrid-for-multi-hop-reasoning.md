---
title: "GraphRAG — knowledge graphs + vector hybrid for multi-hop reasoning"
original_id: "7.13"
part: "09-rag"
priority: P1
status: todo
last_verified: ""
tags: []
---

# GraphRAG — knowledge graphs + vector hybrid for multi-hop reasoning

**📌 Priority P1 / Optional Specialist Depth:** Master the P0 core foundations first. Study the full internals below when interviewing for roles involving self-hosted GPU serving, fine-tuning, voice/vision pipelines, or advanced multi-hop RAG architectures; otherwise focus on the high-level trade-offs and when-to-use boundaries.

## Interview question

“When is GraphRAG worth its extra ingestion cost, and when is standard Hybrid + Parent-Child RAG better?”

## Key takeaway

Use GraphRAG for multi-hop relational reasoning, bound degree fan-out during traversal, and attach mandatory ACL + chunk provenance to every edge.

🧩 Understand it

## Concept

**GraphRAG** augments unstructured text chunks with a structured **Knowledge Graph** of entities `(V)` and typed relations `(E)`, where every edge maintains a provenance pointer back to the source `chunk_id` and `document_id`. It solves two classes of queries where flat vector search fails: **multi-hop relational queries** (connecting fact A in document 1 to fact B in document 2 via a shared entity) and **global corpus sensemaking** (via hierarchical community summaries, as in Microsoft's GraphRAG architecture).

## How it works

During ingestion, deterministic extractors (for code ASTs, API schemas, Jira links, or SQL foreign keys) or schema-constrained LLM extractors emit `(subject, predicate, object, source_chunk_id, acl_scope)` triples. Entity resolution merges aliases (e.g., `"Auth Svc"` and `"lib-auth-v1"`) into canonical node IDs. At query time, the retriever identifies seed entities in the user's question, expands a bounded `k`-hop neighborhood (`k ∈ {1, 2}`) filtered by the user's authorization scope, and serializes both the structured relation paths and their backing text chunks into the LLM prompt.

## Example

```sql
-- PostgreSQL Recursive CTE for 2-Hop Authorized GraphRAG Edge Traversal
WITH RECURSIVE entity_walk AS (
    -- Hop 1: Start from seed entity "RFC-402" within authorized tenant
    SELECT e.src_entity, e.rel_type, e.dst_entity, e.source_chunk_id, 1 AS hop
    FROM kg_edge e
    WHERE e.tenant_id = $1 AND e.src_entity = $2
      AND e.acl_principals && $3::text[]
    UNION ALL
    -- Hop 2: Follow outgoing edges (bounded to max 2 hops, cycle-safe)
    SELECT e.src_entity, e.rel_type, e.dst_entity, e.source_chunk_id, w.hop + 1
    FROM kg_edge e
    JOIN entity_walk w ON e.src_entity = w.dst_entity
    WHERE w.hop < 2 AND e.tenant_id = $1
      AND e.acl_principals && $3::text[]
)
SELECT w.hop, w.src_entity, w.rel_type, w.dst_entity, c.body AS evidence_passage
FROM entity_walk w
JOIN knowledge_chunk c ON c.chunk_id = w.source_chunk_id
LIMIT 25;
```

🗣️ Say it: your ~60-second answer

## Strong answer

“Standard Hybrid RAG with Parent-Child chunking is 10× cheaper to index, much simpler to operate, and outperforms GraphRAG on single-document or direct lookup questions. GraphRAG is justified when answers require connecting disparate facts across documents—such as dependency impact analysis, root-cause chains across incidents, or compliance cross-referencing—or when users ask corpus-wide thematic questions. Whenever deterministic metadata or foreign keys already exist (like code imports, ticket links, or document citations), I build the graph from those deterministic edges first before paying an LLM to extract triples from free text.”

⚠️ Defend it: what breaks and what it costs

## Failure modes

Unbounded fan-out on high-degree hub nodes explodes context size and latency. Pre-computed community summaries leak restricted facts across ACL groups. Duplicate unmerged entity aliases fragment the graph.

## Trade-offs

LLM-extracted graphs multiply ingestion token costs by 5–20× and complicate document deletion/updates (edges and summaries must be recomputed or tombstoned).

🧪 Self-test: answer these aloud before moving on

## Follow-up questions

How do you enforce document-level ACLs on graph edges and community summaries? What happens when a super-node (e.g., `"Production"`) has 50,000 edges during a 2-hop traversal?

**🚧 Interview depth ends here.** You are done with this topic when you can answer the ❓ question above *aloud in about 60 seconds*: key takeaway + one example + one failure mode. Rate yourself on the recall card. Saw an unfamiliar term? Click the dotted term for a one-line definition, or press P to park it. Don't open a new tab.

**🔬 Visual cheat sheet (optional): diagram, traps and production rules**

RAG 101 Cheat Sheet · Module 11B — GraphRAG (Knowledge Graphs + Vector Hybrid)

### 💡 Mental Model: Vector Search Finds Isolated Islands; GraphRAG Builds the Bridges Between Them

Standard vector RAG retrieves top-`K` chunks based on direct similarity to the question. That works when the answer lives in one paragraph, but fails on **multi-hop relational chains** (*"Which customer-facing services depend on the auth library deprecated in RFC-402?"*) and **global thematic synthesis** across thousands of documents. **GraphRAG** extracts entities (nodes) and relationships (edges) into a Knowledge Graph (plus hierarchical community summaries in Microsoft GraphRAG) and combines **k-hop graph traversal** with **vector similarity**.

![GraphRAG Architecture: Entity/Edge Graph Traversal + Community Summaries + Vector Hybrid MULTI-HOP KNOWLEDGE GRAPH TRAVERSAL (LOCAL SEARCH) RFC-402 (Doc #12) lib-auth-v1 (Package) Checkout-API (Tier-0 Svc) Billing-Worker (Tier-1 Svc) DEPRECATES USED_BY USED_BY Why Vector Search Alone Fails Here: Chunk #89 ("Checkout-API depends on lib-auth-v1") never mentions "RFC-402" or "deprecated"! 2-hop graph edge traversal connects them. GRAPHRAG DUAL RETRIEVAL MODES Mode A: Entity-Anchored Local Hybrid Search 1. Link query entities → Graph Nodes (Vector + Exact) 2. Traverse 1..2 hops (filtered by tenant_id & ACL!) 3. Fetch provenance chunk_ids attached to edges 4. Combine subgraph triples + vector chunks in prompt Mode B: Hierarchical Community Summaries (Global) 1. Leiden clustering groups dense entity communities 2. Pre-summarize each community at index time 3. Map-Reduce over community reports for global Qs ⚠️ High LLM indexing cost ($); use only when global thematic sensemaking is a core requirement.](../../assets/diagrams/09-rag-graphrag-knowledge-graphs-plus-vector-hybrid-for-multi-hop-reasoning-1.svg)

Figure 7.13A — GraphRAG multi-hop entity/edge traversal resolving implicit dependencies invisible to single-hop vector similarity.

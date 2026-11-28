---
title: "Embeddings, similarity and vector storage"
original_id: "7.4"
part: "09-rag"
priority: P0
status: todo
last_verified: ""
tags: []
---

# Embeddings, similarity and vector storage

## Interview question

“Why might pgvector return only two rows when `LIMIT 10` is set and the tenant has thousands of records?”

## Key takeaway

Version the embedding space. Compare approximate retrieval with an exact baseline before blaming model quality.

🧩 Understand it

## Concept

An embedding maps text to a vector that supports a model-specific notion of similarity. Similarity is a retrieval signal; it is not a probability that a passage answers the question.

## How it works

Use compatible document and query embedding configurations. Some models require different input prefixes for queries and documents. Record model, dimension, preprocessing and normalization. Two models with the same dimension still produce incompatible spaces. Model upgrades normally require re-embedding the corpus and a controlled index migration.

Cosine compares direction: `dot(a,b) / (norm(a)*norm(b))`. Dot product also depends on vector magnitude. Euclidean distance measures geometric separation. If both vectors have unit length, squared Euclidean distance is `2 - 2*cosine`, so rankings align; without those conditions, do not assume equivalence. Use the metric recommended for the embedding model and match the index operator to it.

An exact scan gives a useful correctness baseline. Approximate nearest-neighbor search reduces candidate work while trading recall for latency and memory. Evaluate ANN recall against exact neighbors separately from semantic relevance: an ANN index can perfectly reproduce a poor embedding model's neighbors.

## Example

A small illustrative PostgreSQL setup:

```sql
CREATE EXTENSION IF NOT EXISTS vector;
CREATE TABLE knowledge_chunk (
    id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    tenant_id bigint NOT NULL,
    document_id bigint NOT NULL,
    document_version text NOT NULL,
    body text NOT NULL,
    embedding vector(3) NOT NULL
);
CREATE INDEX knowledge_chunk_tenant ON knowledge_chunk (tenant_id);
CREATE INDEX knowledge_chunk_cosine ON knowledge_chunk
    USING hnsw (embedding vector_cosine_ops);

-- $1 and $2 are bound parameters, never string interpolation.
SELECT id, body, embedding <=> $1::vector AS cosine_distance
FROM knowledge_chunk
WHERE tenant_id = $2
ORDER BY embedding <=> $1::vector
LIMIT 10;
```

The dimension 3 only keeps this example readable; use the actual embedding dimension. In pgvector, filtered approximate searches can return fewer results than expected because candidates are filtered after index scanning. Iterative scans, available from 0.8.0, can search further within configured limits. Tune against real tenant distributions; more scanning costs time. HNSW favors query performance with memory/build costs; IVFFlat needs suitable training data and probe tuning. Inspect installed extension capabilities rather than assuming current upstream behavior.

🗣️ Say it: your ~60-second answer

## Strong answer

“LIMIT is an upper bound. With an approximate index, the initial candidate set may contain mostly other tenants and filtering removes them. I would inspect the plan, compare with exact search, verify the tenant predicate and then test larger search effort or supported iterative scans. For highly selective tenants, a filtered exact scan or a different physical layout may work better.”

⚠️ Defend it: what breaks and what it costs

## Failure modes

Silent input truncation drops the answer. Wrong distance operator prevents the intended index plan. Index memory pressure raises latency. A migration mixes embedding spaces. Backup exists but restore does not rebuild the searchable service within recovery targets.

## Trade-offs

PostgreSQL can simplify transactions, metadata joins and operations for an existing team. A dedicated search system may offer capabilities or independent scaling that justify another service. Benchmark corpus size, update rate, filters and concurrency together.

🧪 Self-test: answer these aloud before moving on

## Follow-up questions

Can you combine old and new embedding models? How do you measure index recall? What does increasing search effort change?

**🚧 Interview depth ends here.** You are done with this topic when you can answer the ❓ question above *aloud in about 60 seconds*: key takeaway + one example + one failure mode. Rate yourself on the recall card. Saw an unfamiliar term? Click the dotted term for a one-line definition, or press P to park it. Don't open a new tab.

**🔬 Visual cheat sheet (optional): diagram, traps and production rules**

RAG 101 Cheat Sheet · Module 06 & 07B — Text Embeddings & Vector Stores

### 💡 Mental Model: Reading Meaning in Geometric Space + HNSW Skip-Graphs vs IVFFlat

An embedding turns text into coordinates in a high-dimensional geometric map where synonyms live in the same neighborhood. Searching 10 million vectors exactly (`O(N·d)`) is too slow for real-time requests, so vector stores use **Approximate Nearest Neighbor (ANN)** indexes. In interviews, you must explain both **how HNSW and IVFFlat navigate space** and why **metadata filtering can starve ANN candidate pools** unless iterative scanning or pre-filtering is configured.

![HNSW Multi-Layer Skip Graph vs IVFFlat Centroid Partitions & Filtered ANN Starvation 1. HNSW (Hierarchical Navigable Small World) Layer 2 (Express Highway — Sparse) Layer 1 (Regional Arterial) Layer 0 (All Vectors — Fine Local Neighborhood) Top-K Hit • m: max bi-directional edges/node (mem) • ef_construction: build candidate queue • ef_search: query beam width (recall vs ms) 2. IVFFlat (Inverted File Centroids) C1 (Probed) C2 (Probed) C3 (Skipped) C4 (Skipped) Query Q • lists: k-means clusters at build • probes: cells scanned at query ⚠️ Needs training data; misses boundary neighbors if probes=1 is too low. 3. Why Filtered ANN Returns < K ❌ Naive Post-Filter After Fixed ef_search=40: HNSW fetches 40 nearest vectors globally: \[T9, T4, T2, T1, T9, ... 38 other tenants\] WHERE tenant_id = 'T1' → Only 2 survive! Even though T1 owns 5,000 rows in table. ✅ Production Fixes (pgvector 0.8+ / Dedicated): SET hnsw.iterative_scan = relaxed_order; SET hnsw.max_scan_tuples = 20000; • Continues graph walk until LIMIT K rows matching tenant_id are collected. • Or partition table/index per large tenant so HNSW graph only contains T1 vectors.](../../assets/diagrams/09-rag-embeddings-similarity-and-vector-storage-1.svg)

Figure 7.4A — HNSW multi-layer skip-graph traversal vs IVFFlat Voronoi cells, and solving multi-tenant filtered ANN starvation.

| ✅ HNSW vs IVFFlat Choice | ⚠️ Embedding Space Traps | 🎯 ~4-YoE Production Rule |
| --- | --- | --- |
| **HNSW:** Default production choice—high recall, fast query latency, handles incremental inserts without retraining centroids (at higher RAM cost). **IVFFlat:** Lower RAM footprint, requires representative data before index creation. | Mixing embeddings from two model versions in the same column; using `<->` (L2) when the index was built with `vector_cosine_ops` (`<=>`), which silently falls back to a sequential scan! | Always store `embedding_model_version` on every row, verify index usage with `EXPLAIN (ANALYZE, BUFFERS)`, and measure **ANN recall@k against an exact scan** separately from semantic answer quality. |

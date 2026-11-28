---
title: "Conversational memory, semantic caching & the complete RAG 101 architecture matrix"
original_id: "7.16"
part: "09-rag"
priority: unset
status: todo
last_verified: ""
tags: []
---

# Conversational memory, semantic caching & the complete RAG 101 architecture matrix

## Interview question

“Walk me through how you evolve a RAG system from Day 1 MVP to a mature enterprise platform without over-engineering on Day 1.”

## Key takeaway

Start with clean parsing, breadcrumb chunking, ACL-enforced Hybrid RRF, and golden-set evaluation; add reranking, CRAG, GraphRAG, Multimodal, or Agentic loops only where measured failure slices demand them.

🧩 Understand it

## Concept

Production RAG systems rarely process isolated single-turn prompts in a vacuum. They must maintain **conversational memory** across turns without polluting retrieval, apply **multi-layer caching** without leaking data across tenants or serving false-positive semantic hits, and select the right architectural pattern from the **RAG 101 spectrum** based on failure evidence rather than hype.

## How it works

Always run **conversational coreference resolution** *before* checking retrieval or answer caches, because raw follow-up text like `"What about Windows?"` is meaningless without its prior turn context. Keep chat history in a sliding token window (e.g., last 4–6 turns plus a structured state summary of pinned entities like `product="Product A", version="9.0"`). When using a semantic cache, extract hard entities (version numbers, SKUs, dates, negation words) and require exact equality on those attributes in addition to high vector similarity (`≥ 0.96`).

## Example

**Complete RAG 101 Architecture Selection Matrix (Interview Quick-Reference):**

| RAG Pattern | Primary Problem Solved | Added Latency / Cost | When to Deploy in Production |
| --- | --- | --- | --- |
| **Naive Dense RAG** | Basic semantic lookup over small clean text | Baseline (1×) | Internal prototypes only; fails on exact codes, tables, and permissions. |
| **Hybrid (BM25 + Dense + RRF)** | Exact SKUs, error codes, acronyms + semantics | +10–25 ms (parallel) | **Mandatory production baseline** for almost every enterprise RAG system. |
| **Parent-Child + Contextual Prefix** | Small search target vs broad generation context | Storage +1.5×, Query +5 ms | Documents with nested sections, thresholds, and exception clauses. |
| **Cross-Encoder Reranker** | High Recall@50 but poor Precision@5 | +60–120 ms | When relevant chunks are retrieved in Top-50 but ranked below Top-5 cutoff. |
| **RAG Fusion / Multi-Query** | Broad, comparative, or multi-faceted queries | +200–350 ms (1 LLM call) | Complex analytical or comparison questions; trigger selectively via classifier. |
| **HyDE** | Short abstract question vs long prose style gap | +250–400 ms (1 LLM call) | Zero-shot general domains where query-to-passage lexical overlap is near zero. |
| **Corrective RAG (CRAG) / Self-RAG** | Hallucinations caused by noisy/irrelevant retrieval | +50–400 ms (conditional) | High-stakes compliance/support where bad retrieval must trigger fallback or abstention. |
| **GraphRAG** | Multi-hop entity chains & global corpus themes | Ingest 5–15×, Query +150 ms | Dependency graphs, incident root-cause chains, cross-document relational reasoning. |
| **Multimodal RAG** | Answers locked inside charts, diagrams & tables | Ingest VLM cost + Vision tokens | Engineering PDFs, financial decks, architecture blueprints, scanned manuals. |
| **Agentic RAG** | Multi-step tool use across SQL + Vector + Live APIs | +500–2000 ms (1–3 loops) | Compound investigative queries requiring live metrics + unstructured manuals. |

🗣️ Say it: your ~60-second answer

## Strong answer

“On Day 1, I build a rock-solid deterministic foundation: layout-aware PDF/table parsing, structure-aware recursive chunking with section breadcrumb prefixes, server-enforced tenant/ACL metadata filters, Hybrid Search (BM25 + Dense HNSW fused with RRF), and a 50-question golden evaluation set measuring Recall@K and Faithfulness. On Day 2, I inspect the evaluation failure slices: if Recall@50 is high but Recall@5 is low, I add a Cross-Encoder reranker and Parent-Child expansion; if multi-turn chat fails, I add a standalone query condenser. Only when specific query classes still fail do I add selective conditional layers like CRAG fallback grading, GraphRAG for multi-hop entity dependencies, or a bounded Agentic RAG router for SQL + Vector tool synthesis.”

⚠️ Defend it: what breaks and what it costs

## Failure modes

Semantic cache collides on `"v8"` vs `"v9"` or `"is supported"` vs `"is not supported"`. Embedding raw follow-up chat turns without coreference condensation. Deploying Agentic + GraphRAG + HyDE on every query and blowing up p95 latency to 12 seconds.

## Trade-offs

Every advanced RAG module trades latency and token cost for recall or precision on a specific query distribution; progressive complexity gated by evaluation metrics prevents wasted spend.

🧪 Self-test: answer these aloud before moving on

## Follow-up questions

Why can semantic caching return a catastrophically wrong answer even at 0.98 cosine similarity? When should you invalidate L1/L2 caches?

**🚧 Interview depth ends here.** You are done with this topic when you can answer the ❓ question above *aloud in about 60 seconds*: key takeaway + one example + one failure mode. Rate yourself on the recall card. Saw an unfamiliar term? Click the dotted term for a one-line definition, or press P to park it. Don't open a new tab.

**🔬 Visual cheat sheet (optional): diagram, traps and production rules**

RAG 101 Cheat Sheet · Module 14 & Master Synthesis — Memory, Caching & Decision Matrix

### 💡 Mental Model: Conversational Memory Resolves "It/That"; Semantic Caching Must Never Blur "v8 vs v9" or "Not"

In multi-turn RAG, users ask follow-up questions with pronouns (*"What if we disable it?"*). Embedding that raw string retrieves garbage because `"it"` has no semantic anchor. A **Conversational Query Condenser** rewrites history + latest turn into a standalone search query before touching the cache or retriever. Meanwhile, **Semantic Caching** must be partitioned by `tenant_id`, `acl_scope`, and `corpus_version`, and guarded against false-positive collisions on numbers, versions, and negations.

![Conversational Memory Query Condenser and 3-Tier Permission-Safe RAG Cache Hierarchy 1. Multi-Turn Chat State Turn 1: "How to rotate TLS certs in Product A v9?" Turn 2: "Does that require a rolling restart?" ⚠️ Raw Turn 2 lacks "Product A v9" 2. Standalone Condenser Rewritten Standalone Q*: "Does TLS cert rotation in Product A v9.0 require restart?" Preserves version, entity & negation 3. Three-Layer Permission-Safe Cache Hierarchy L1 Exact/Semantic Answer Cache: key=(tenant, acl_hash, corpus_v, Q*) L2 Retrieval Candidate Cache: key=(tenant, acl_hash, corpus_v, Q*) L3 Embedding Vector Cache: key=(embed_model_v, sha256(text)) SEMANTIC CACHE COLLISION GUARDRAIL (WHY COSINE > 0.96 ALONE IS UNSAFE) "How to configure TLS in v8?" vs "How to configure TLS in v9?" have cosine similarity ~0.985! Rule: Require exact match on extracted numbers, version strings, product codes, and negation tokens before serving a semantic cache hit.](../../assets/diagrams/09-rag-conversational-memory-semantic-caching-and-the-complete-rag-101-architecture-matrix-1.svg)

Figure 7.16A — Standalone conversational query condensation and the 3-layer permission-scoped RAG cache hierarchy.

---
title: "RAG Fusion & HyDE (Hypothetical Document Embeddings) deep dive"
original_id: "7.11"
part: "09-rag"
priority: P1
status: todo
last_verified: ""
tags: []
---

# RAG Fusion & HyDE (Hypothetical Document Embeddings) deep dive

**📌 Priority P1 / Optional Specialist Depth:** Master the P0 core foundations first. Study the full internals below when interviewing for roles involving self-hosted GPU serving, fine-tuning, voice/vision pipelines, or advanced multi-hop RAG architectures; otherwise focus on the high-level trade-offs and when-to-use boundaries.

## Interview question

“When would you choose RAG Fusion over HyDE, and when can HyDE actively hurt retrieval quality?”

## Key takeaway

Use RAG Fusion for multi-facet coverage and HyDE only when bridging question-to-document style gaps in well-known domains; always anchor to the original query and discard hypothetical probes before generation.

🧩 Understand it

## Concept

**RAG Fusion** and **HyDE (Hypothetical Document Embeddings)** address pre-retrieval mismatch between how users phrase questions and how technical documentation is written. RAG Fusion expands one user query into `M` distinct search queries covering different sub-facets, runs parallel searches, and applies Reciprocal Rank Fusion (RRF) across all result lists. HyDE asks an LLM to synthesize one or more hypothetical answer passages first, embeds those passages into vector space, and retrieves real corpus chunks via document-to-document similarity.

## How it works

In **RAG Fusion**, always anchor the expansion set with the user's original query `q<sub>0</sub>` (often given higher RRF weight, such as `w<sub>0</sub> = 2.0`) alongside 3 generated variations `(q<sub>1</sub>, q<sub>2</sub>, q<sub>3</sub>)`. Execute the 4 hybrid retrieval calls concurrently using `asyncio.gather` so wall-clock retrieval time equals the slowest single search rather than 4× sequential latency. Deduplicate chunks by `chunk_id` and sum `w<sub>i</sub> / (60 + rank<sub>i</sub>(d))`.

In **HyDE** (Gao et al., 2022), a zero-shot prompt generates `K` short hypothetical passages `d̂<sub>1</sub>, …, d̂<sub>K</sub>`. The query vector is computed as the normalized centroid of the original query embedding and the hypothetical passage embeddings: `v<sub>HyDE</sub> = norm(α·Embed(q) + ((1−α)/K)·∑ Embed(d̂<sub>k</sub>))`. Crucially, `d̂<sub>k</sub>` is a **disposable search probe**: once real chunks are retrieved from the vector database, `d̂<sub>k</sub>` is discarded so unverified hallucinated text never enters the final answer prompt.

## Example

```python
import asyncio
from collections import defaultdict

async def rag_fusion_retrieve(
    original_query: str,
    tenant_id: str,
    llm_expand_fn,
    search_fn,
    rrf_k: int = 60,
    top_n: int = 10,
) -> list[tuple[str, float]]:
    # Run RAG Fusion with anchored original query weight and concurrent retrieval
    sub_queries = await llm_expand_fn(original_query, max_queries=3)
    queries_with_weights = [(original_query, 2.0)] + [(q, 1.0) for q in sub_queries]

# Fan out all authorized searches concurrently
    ranked_lists = await asyncio.gather(
        *(search_fn(query=q, tenant_id=tenant_id, limit=30) for q, _ in queries_with_weights)
    )

rrf_scores: dict[str, float] = defaultdict(float)
    for (_, weight), ranked_chunks in zip(queries_with_weights, ranked_lists):
        for rank_idx, chunk_id in enumerate(ranked_chunks, start=1):
            rrf_scores[chunk_id] += weight / (rrf_k + rank_idx)

return sorted(rrf_scores.items(), key=lambda item: item[1], reverse=True)[:top_n]
```

🗣️ Say it: your ~60-second answer

## Strong answer

“I use RAG Fusion when queries are compound, comparative, or ambiguous—such as comparing two product versions or asking a broad troubleshooting question—because multiple sub-queries combined with RRF surface chunks that satisfy each facet. I consider HyDE only when queries are very short, abstract questions whose vocabulary differs sharply from long declarative prose in the corpus. HyDE actively hurts retrieval on proprietary internal codebases, exact SKU/error identifiers, or niche post-cutoff domains where the LLM has zero prior knowledge: the model fabricates plausible-sounding but wrong terminology in the hypothetical passage, pulling retrieval toward irrelevant clusters. Even when using HyDE, I blend the original query vector with the hypothetical vector and never expose the hypothetical passage to the final answer generator.”

⚠️ Defend it: what breaks and what it costs

## Failure modes

LLM query expansion drifts away from the user's intent or drops negation. HyDE hallucinates a competitor's API name and retrieves unrelated docs. Sequential execution of 4 sub-queries multiplies latency and exhausts database connection pools.

## Trade-offs

Both patterns require an extra pre-retrieval LLM call (+150–400 ms TTFT and extra token cost). Trigger them selectively via a lightweight query classifier rather than running them blindly on simple keyword lookups.

🧪 Self-test: answer these aloud before moving on

## Follow-up questions

How do you keep RAG Fusion from adding 800 ms to p95 latency? Why do we weight the original query higher in RRF? How does Step-Back prompting differ from HyDE?

**🚧 Interview depth ends here.** You are done with this topic when you can answer the ❓ question above *aloud in about 60 seconds*: key takeaway + one example + one failure mode. Rate yourself on the recall card. Saw an unfamiliar term? Click the dotted term for a one-line definition, or press P to park it. Don't open a new tab.

**🔬 Visual cheat sheet (optional): diagram, traps and production rules**

RAG 101 Cheat Sheet · Module 09 & 10 — RAG Fusion vs HyDE

### 💡 Mental Model: Multi-Perspective Camera Angles (RAG Fusion) vs Sketching a Police Composite (HyDE)

Single-query retrieval fails in two distinct ways: (1) the user's question is broad or multi-faceted (*"How does v9 migration affect HA and certs?"*), which **RAG Fusion** solves by generating multiple targeted query perspectives and fusing their ranked lists with RRF; or (2) a short 6-word question sits in a different embedding region than a 300-word technical manual paragraph, which **HyDE** solves by having an LLM draft a *hypothetical answer passage* and embedding that passage to search real documents.

![RAG Fusion (Multi-Query + Reciprocal Rank Fusion) vs HyDE (Hypothetical Document Embeddings) MODULE 09: RAG FUSION (MULTI-QUERY + RRF) User Q0: "Compare v8 and v9 certificate failover" Sub-Q1 (v8) List L1 \[C4, C1, C9\] Sub-Q2 (v9) List L2 \[C2, C4, C7\] Sub-Q3 (HA TLS) List L3 \[C4, C2, C5\] Reciprocal Rank Fusion Across Q0 + Q1 + Q2 + Q3 score(c) = Σ 1/(60 + rank_i(c)) → Deduped \[C4, C2, C1\] Always include original Q0 with weight >= 1.0 to prevent drift! ✅ Best for: Broad, comparative, or multi-aspect queries Run all sub-queries concurrently via asyncio.gather() MODULE 10: HyDE (HYPOTHETICAL DOC EMBEDDINGS) Short Vague Q: "Why does node heartbeat flap?" LLM Generates Hypothetical Manual Excerpt (d_hat) "Heartbeat flapping occurs when keepalive timeout..." Embed(d_hat) → Dense Search Over REAL Corpus v_search = normalize(0.5·Embed(Q) + 0.5·Embed(d_hat)) DISCARD d_hat immediately after retrieval — never pass to final LLM! ⚠️ Danger: Hallucinated jargon in d_hat pulls wrong docs Avoid HyDE when query contains exact product SKUs or proprietary codes](../../assets/diagrams/09-rag-rag-fusion-and-hyde-hypothetical-document-embeddings-deep-dive-1.svg)

Figure 7.11A — RAG Fusion (Multi-Query expansion + RRF) vs HyDE (Hypothetical Document Embedding in answer-space).

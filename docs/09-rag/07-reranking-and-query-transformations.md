---
title: "Reranking and query transformations"
original_id: "7.7"
part: "09-rag"
priority: P0
status: todo
last_verified: ""
tags: []
---

# Reranking and query transformations

## Interview question

“Would you add a reranker or query rewriting first?”

## Key takeaway

Match the intervention to the failing stage. More model calls do not automatically produce better retrieval.

🧩 Understand it

## Concept

Reranking chooses among retrieved candidates. Query rewriting changes the search input. Multi-query retrieval broadens search coverage. These are targeted remedies for different failure stages.

## How it works

A bi-encoder embeds question and passage independently, enabling precomputed document vectors. A cross-encoder-style reranker evaluates a question and passage together, often improving candidate ordering at higher per-pair cost. It cannot recover a document absent from the candidate pool. Check reranker input limits; long passages may be truncated.

Rewrite conversational references into standalone queries: “Does it support that version?” needs the relevant product and version from conversation state. Preserve identifiers and negation. Log original and rewritten questions to detect meaning drift.

Multi-query retrieval generates several controlled paraphrases or subquestions, searches them, then fuses and deduplicates results. It increases model calls and candidate volume; bound both. HyDE uses a hypothetical answer for retrieval, but that answer is a search aid, not evidence.

Contextual retrieval adds concise document-specific context to chunks during indexing, helping a paragraph that otherwise lacks its subject. Keep the original text and provenance separate; an incorrect generated context prefix can contaminate retrieval. Parent-child retrieval expands at query time, while contextual retrieval modifies indexed representations.

## Example

A user asks, “What changed for this release?” Rewrite using known conversation context into “Authentication changes from Product A 8.0 to Product A 9.0.” Search both release documents. If the original question never identified versions, ask for clarification instead of inventing them. Rerank the union and reserve context for evidence from both releases.

🗣️ Say it: your ~60-second answer

## Strong answer

“I would inspect failures. If relevant chunks are retrieved but ranked below the context cutoff, reranking is a good experiment. If search queries omit information from conversation history, rewriting addresses the input problem. If the candidate pool lacks relevant evidence despite a good query, I would inspect parsing, chunking and retrieval before adding either.”

⚠️ Defend it: what breaks and what it costs

## Failure modes

Rewrite drops “not.” Generated hypothetical text introduces a wrong product. Reranker truncates the exception. Extra queries overload a search backend and worsen p95 latency.

## Trade-offs

These techniques improve selected failure classes while increasing cost and debugging complexity. Start with deterministic title/heading enrichment before an extra ingestion model if that solves the ambiguity.

🧪 Self-test: answer these aloud before moving on

## Follow-up questions

Can rewriting lower recall? How do you prevent unbounded query expansion? How would you compare contextual retrieval with adding headings deterministically?

**🚧 Interview depth ends here.** You are done with this topic when you can answer the ❓ question above *aloud in about 60 seconds*: key takeaway + one example + one failure mode. Rate yourself on the recall card. Saw an unfamiliar term? Click the dotted term for a one-line definition, or press P to park it. Don't open a new tab.

**🔬 Visual cheat sheet (optional): diagram, traps and production rules**

RAG 101 Cheat Sheet · Module 08, 09 & 10 — Reranking & Query Transformations

### 💡 Mental Model: Cast a Wide Net (Bi-Encoder Top-50), Then Score with a Microscope (Cross-Encoder Top-5)

A **Bi-Encoder** compresses a 400-token chunk into a single fixed vector offline—fast enough to search millions of chunks in milliseconds, but forced to lose fine token-to-token interactions. A **Cross-Encoder Reranker** feeds `[CLS] Query [SEP] Candidate_Chunk [SEP]` into a Transformer together so every query token attends to every document token. Because Cross-Encoders are too slow to run on 1M chunks, we use a **Two-Stage Retrieval Funnel**: Hybrid Search retrieves Top-50 candidates, and the Cross-Encoder re-scores those 50 down to the Top-5 gold passages.

![Two-Stage Bi-Encoder to Cross-Encoder Reranking Funnel and Query Transformation Patterns TWO-STAGE RETRIEVAL & RERANKING FUNNEL Stage 0: Authorized Corpus (1,000,000 Chunks) Pre-filtered by tenant_id + RBAC policy + effective date Stage 1: Bi-Encoder + BM25 Hybrid (Top 50) Fast independent vectors + lexical RRF (~15–30 ms) Goal: High Recall@50 (don't miss the needle) Stage 2: Cross-Encoder Reranker (Top 5) Full joint self-attention on (Query, Passage) (~60–110 ms) Goal: High Precision@5 (promote exact exceptions) QUERY TRANSFORMATION PATTERNS (PRE-RETRIEVAL) A. RAG Fusion (Multi-Query + RRF) — See §7.11 Query → LLM generates 3-4 sub-angles → Parallel Search Fuses results via RRF. Fixes vague/underspecified user queries. B. HyDE (Hypothetical Document Embeddings) — See §7.11 Query → LLM drafts fake answer → Embed fake answer → Search Bridges question-to-document style gap (never cite fake doc!). C. Conversational Condense & Step-Back Prompting "Does it work on Linux?" → "Does Product A v9.0 support RHEL 9?" Step-Back also retrieves high-level architecture principles alongside the specific error code.](../../assets/diagrams/09-rag-reranking-and-query-transformations-1.svg)

Figure 7.7A — Bi-Encoder wide-net retrieval followed by Cross-Encoder joint-attention reranking and pre-retrieval query transformations.

| ✅ Diagnostic Symptom → Remedy | ⚠️ Reranking & Rewrite Traps | 🎯 ~4-YoE Production Rule |
| --- | --- | --- |
| **Recall@50 is high, Recall@5 is low:** Add Cross-Encoder Reranker. **Follow-up chat fails:** Add conversational query condenser. **Complex multi-part question:** Use Query Decomposition / RAG Fusion. | Cross-encoder input window (e.g. 512 tokens) silently truncating the bottom of an 800-token chunk; query rewriter stripping negation (`"not supported"`) or inventing a version number. | Rerankers cannot resurrect evidence missing from the Top-N candidate pool—always verify `Recall@N` before paying the latency and compute tax of a cross-encoder. |

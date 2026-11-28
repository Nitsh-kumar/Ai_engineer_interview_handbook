---
title: "Architecture and data contracts"
original_id: "7.1"
part: "09-rag"
priority: P0
status: todo
last_verified: ""
tags: []
---

# Architecture and data contracts

## Interview question

“Describe a RAG request from file upload to a cited answer.”

## Key takeaway

Treat ingestion, index visibility, retrieval and generation as separate contracts. Record enough provenance to reproduce an answer.

🧩 Understand it

## Concept

Separate the ingestion path from the query path. Ingestion turns source documents into searchable records. The query path obtains authorized evidence and builds an answer. A successful response needs both correct retrieval and faithful generation; a fluent model cannot repair evidence that never reached it.

## How it works

![RAG ingestion and query pathsSource documentsParse, clean, chunkVersioned indexQuestion + user identityAuthorized retrievalRank + construct contextGenerate + validate answer](../../assets/diagrams/09-rag-architecture-and-data-contracts-1.svg)

Ingestion builds the index. Each query retrieves authorized evidence before generation.

The index record should carry `tenant_id`, `document_id`, `document_version`, `chunk_id`, parent ID, source locator, page or section, content hash, parser version, embedding version, access policy, and effective date. Save normalized text separately from embeddings so that you can inspect exactly what a vector represents. Store UTC timestamps consistently, but distinguish ingestion time from the date a policy becomes effective.

A query trace links the original question, any transformation, applied authorization, retrieved IDs and ranks, final context IDs, prompt version, model version, token counts, timing, and output. Redact or restrict sensitive trace content. A trace ID alone is insufficient if nobody can reconstruct the evidence available to the model.

## Example

A manual changes from version 8 to version 9. Ingest version 9 into a staging index, validate document counts and sample questions, then switch the active corpus version. Queries already running can finish against version 8. New queries use version 9. Retain the version in answers and cache keys so that incident analysis can explain which instructions were available.

🗣️ Say it: your ~60-second answer

## Strong answer

“I would validate and store the file, then enqueue ingestion. A worker parses it, preserves source metadata, chunks it and builds searchable records. At query time I authenticate the user, apply access filters, retrieve candidates, rerank when useful and select context within a token budget. The model answers from that evidence with source IDs. I log stage timings and the evidence IDs so I can separate retrieval errors from answer errors.”

⚠️ Defend it: what breaks and what it costs

## Failure modes

An ingestion API says “uploaded” while users assume “searchable.” Partial indexing exposes incomplete procedures. Old and new versions contradict each other. Permission changes propagate to source storage but not retrieval. A document appears searchable even though parsing extracted only its footer.

## Trade-offs

Atomic corpus replacement is easier to reason about but needs temporary duplicate storage. Incremental updates reduce work but require careful version visibility. Use simple retrieval before adding loops that repeatedly rewrite and search.

🧪 Self-test: answer these aloud before moving on

## Follow-up questions

How do you replace a document without exposing half an update? What happens when embedding succeeds but indexing fails? How are deleted documents removed from caches?

**🚧 Interview depth ends here.** You are done with this topic when you can answer the ❓ question above *aloud in about 60 seconds*: key takeaway + one example + one failure mode. Rate yourself on the recall card. Saw an unfamiliar term? Click the dotted term for a one-line definition, or press P to park it. Don't open a new tab.

**🔬 Visual cheat sheet (optional): diagram, traps and production rules**

RAG 101 Cheat Sheet · Module 01 & 02 — The Big Picture & End-to-End Pipeline

### 💡 Mental Model: Giving the LLM an Open-Book Reference Briefcase

A base LLM is like a brilliant candidate taking a closed-book exam from memory—fluent, but frozen at its training cutoff and prone to confident guessing (hallucination) on private or changing facts. **Retrieval-Augmented Generation (RAG)** turns every prompt into an **open-book exam** by separating your system into two strict, versioned contracts: **Phase 1 (Offline Indexing Pipeline)** which prepares searchable, permission-tagged knowledge, and **Phase 2 (Online Query & Generation Pipeline)** which retrieves authorized evidence just-in-time and forces grounded citations.

![Dual-Phase RAG Pipeline: Offline Indexing vs Online Query & Cited Generation PHASE 1: OFFLINE / ASYNC INGESTION & INDEXING PIPELINE (WRITE PATH) 1. Raw Sources PDFs, Docs, Wiki, SQL, APIs + ACLs 2. Document Loaders Layout OCR, Table Row Serialization 3. Smart Chunking Recursive / Semantic + Parent-Child Links 4. Metadata + Embed tenant_id, version, ACL Dense + Sparse Vectors 5. Hybrid Index Store Vector Index (HNSW) + BM25 Blue/Green Corpus Alias v8 → v9 Contract Invariant: Record = {tenant_id, doc_id, doc_version, chunk_id, parent_id, content_hash, acl_principals, embed_model_v, effective_at} PHASE 2: ONLINE / REAL-TIME QUERY, RETRIEVAL & GROUNDED GENERATION (READ PATH) 1. User Query + JWT Identity + Conv State 2. Rewrite & ACL De-contextualize Server Auth Filter 3. Hybrid Search BM25 + Dense Top-50 RRF Score Fusion 4. Rerank & Pack Cross-Encoder Top-5 Parent Expand \[S1\] 5. LLM Synthesis Data Delimiters Strict Abstention 6. Verified Answer Citations \[S1..Sn\] + Audit Trace ID Golden Rule: Generation can never rescue retrieval failure — if authorized evidence is absent at Step 3, Step 5 must abstain or clarify.](../../assets/diagrams/09-rag-architecture-and-data-contracts-2.svg)

Figure 7.1A — Complete RAG 101 Dual-Phase Pipeline showing index contracts, ACL enforcement, hybrid retrieval, reranking, and cited synthesis.

| ✅ When RAG Shines | ⚠️ When RAG Struggles / Traps | 🎯 ~4-YoE Production Rule |
| --- | --- | --- |
| Dynamic or frequently updated knowledge bases; strict source attribution & citation requirements; multi-tenant RBAC/ABAC access control; reducing domain hallucinations without retraining weights. | Global corpus aggregation ("Summarize all 50,000 tickets"); multi-hop relational joins better suited to SQL/GraphRAG; teaching a brand-new output syntax or style (use SFT/Prompting); broken PDF extraction. | Never couple upload HTTP endpoints to synchronous indexing. Use immutable **blue/green corpus aliases** or versioned predicates so partial document updates never leak into live queries. |

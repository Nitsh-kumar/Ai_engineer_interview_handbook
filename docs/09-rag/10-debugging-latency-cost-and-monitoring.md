---
title: "Debugging, latency, cost and monitoring"
original_id: "7.10"
part: "09-rag"
priority: P0
status: todo
last_verified: ""
tags: []
---

# Debugging, latency, cost and monitoring

## Interview question

“Your answers are accurate, but p95 latency doubled. How do you investigate?”

## Key takeaway

Find the first stage where evidence becomes wrong or disappears. Optimize cost and latency with quality regression checks and permission-aware caches.

🧩 Understand it

## Concept

Debug RAG as a sequence of observable transformations. Optimize the measured bottleneck while protecting answer quality and access boundaries.

## How it works

Use this stage-by-stage investigation:

| Stage | Question | Evidence to inspect |
| --- | --- | --- |
| Corpus | Was the answer available and authorized? | Source/version/access policy |
| Parsing | Was it extracted correctly? | Raw page against parsed text |
| Chunking | Does a unit retain the full fact? | Chunk boundaries and parent |
| Indexing | Is the record searchable? | IDs, model version, index status |
| Retrieval | Is the fact in candidates? | Rank, filters, exact baseline |
| Reranking | Was good evidence demoted? | Before/after ranks and truncation |
| Context | Was evidence actually sent? | Final prompt and token accounting |
| Generation | Did the model use it correctly? | Claims, exceptions, citations |
| Delivery | Did the user receive the right result? | Cache key, stream, version |

An **oracle-context test** supplies the correct evidence directly. If the model still fails, generation or task specification is suspect. If it succeeds, investigate earlier stages. An exact-neighbor baseline isolates ANN errors; a lexical query for a distinctive phrase checks whether the text is indexed at all. Change one variable at a time and preserve the failing case.

Break latency into queue delay, query transformation, embedding, search, reranking, prompt assembly, model time to first token and generation duration. Track p50, p95 and p99 by tenant and query class. Parallel independent lexical and dense calls can reduce their combined wall time, but not shared backend load. Streaming improves perceived responsiveness without proving the final answer completes faster.

Cache document embeddings by content hash plus model/config version. Cache query embeddings with the same configuration discipline. Retrieval caches need corpus version and authorization scope. Final-answer caches also need prompt/model versions, freshness rules and conversation dependencies. Semantic caches risk merging questions that differ in a negation, date or product version; validate that risk before deploying them.

## Example

Illustrative budget: query embedding 80 ms, parallel lexical/dense searches 120/150 ms, reranking 100 ms and model first token 450 ms. The simplified sequential critical path is `80 + max(120,150) + 100 + 450 = 780 ms`, excluding transport and assembly. It is not `900 ms` because searches overlap. If an extra rewrite costs 500 ms and barely improves recall, it may not justify its latency.

For cost, suppose one query uses 2,000 input and 300 output tokens. At hypothetical prices of $1 and $4 per million tokens, generation costs `$0.002 + $0.0012 = $0.0032`. Add embedding, reranking, search infrastructure and transformation calls. These are invented prices to teach calculation, not current provider rates.

🗣️ Say it: your ~60-second answer

## Strong answer

“I would compare stage traces before and after the change, including queue wait and provider throttling. I would check whether candidate counts, prompt tokens, retries or rewrite calls increased. I would optimize the dominant stage and rerun quality cases. If provider latency dominates, a vector index change is unlikely to solve the problem.”

⚠️ Defend it: what breaks and what it costs

## Failure modes

Unbounded concurrency triggers provider limits. Retries multiply load during an outage. A stale answer cache hides successful reindexing. Monitoring records token counts but misses poor recall. Fallback returns an old model answer without indicating evidence limitations.

## Trade-offs

Smaller models, fewer candidates and shorter answers reduce cost but can reduce usefulness. Cache hit rate depends on workload; caching is not automatically necessary or safe. Use bounded retries and deadline budgets; see Part 2 for timeouts and Part 5 for ingestion task idempotency.

Monitor ingestion freshness, parser failures, index visibility delay, empty results, relevant-evidence recall on recurring probes, source age, abstention, citation support, access denials, provider errors, tokens, cost and latency. Review real failures with appropriately protected data. Add them to regression evaluation. User thumbs-up signals are useful but incomplete because users may not recognize an incorrect answer.

🧪 Self-test: answer these aloud before moving on

## Follow-up questions

How does permission revocation invalidate caches? What do you do during a model outage? How would you detect retrieval drift before users complain?

**🚧 Interview depth ends here.** You are done with this topic when you can answer the ❓ question above *aloud in about 60 seconds*: key takeaway + one example + one failure mode. Rate yourself on the recall card. Saw an unfamiliar term? Click the dotted term for a one-line definition, or press P to park it. Don't open a new tab.

**🔬 Visual cheat sheet (optional): diagram, traps and production rules**

RAG 101 Cheat Sheet · Module 14 & Production Ops — Diagnostic Tree, Latency & Caching

### 💡 Mental Model: Bisect with the Oracle-Context Test First, Then Trace the Critical Path

When a RAG answer is wrong in production, junior engineers randomly tweak temperature or swap embedding models. Senior engineers run an **Oracle-Context Bisection**: hand the exact golden chunk to the prompt manually. If the LLM still fails, the bug is in **Prompt/Context/Generation (Stages 7–9)**. If the LLM succeeds, the bug is upstream in **Corpus/Parsing/Chunking/Retrieval/Reranking (Stages 1–6)**.

![RAG Root-Cause Diagnostic Bisection Tree and Parallel Latency Critical Path Waterfall ROOT-CAUSE BISECTION TREE (WHEN USER REPORTS A WRONG OR MISSING ANSWER) 1. Oracle-Context Test Pass golden chunk directly If Still Fails → Generation Bug Check prompt rules, middle-loss If Succeeds → Retrieval Bug Inspect Top-50 candidate list In Top-50, Not Top-5? Fix Reranker / truncation limit Absent From Top-50? Run Exact Scan & Raw SQL grep Not in DB Text at All? Fix PDF Parser / Table OCR or ACL Filter Starvation PARALLEL CRITICAL PATH WATERFALL: 80ms + max(120ms, 150ms) + 100ms + 450ms = 780ms TTFT (NOT 900ms!) Query Embed 80 ms BM25 Lexical: 120 ms Dense HNSW: 150 ms (Max) Cross-Encoder 100 ms (Top 30) LLM Prefill → Time To First Token (TTFT) 450 ms (Stream SSE tokens immediately)](../../assets/diagrams/09-rag-debugging-latency-cost-and-monitoring-1.svg)

Figure 7.10A — 60-second production RAG failure bisection tree and overlapping async latency waterfall.

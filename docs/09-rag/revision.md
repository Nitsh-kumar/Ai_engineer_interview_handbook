## RAG — 48 rapid-practice questions

<a id="q-164"></a>1. **What does RAG add to an LLM?**

→ <a id="ans-q-164"></a>External evidence at query time; freshness, provenance and access controls; retrieval does not guarantee a faithful answer.

<a id="q-165"></a>2. **What are the two main RAG paths?**

→ <a id="ans-q-165"></a>Ingestion parses, chunks, embeds and indexes; query path authorizes, retrieves, ranks, constructs context and generates.

<a id="q-166"></a>3. **What metadata belongs on a chunk?**

→ <a id="ans-q-166"></a>Tenant, document/version, chunk/parent IDs, source locator, page/section, effective date, ACL, content hash and embedding/parser versions.

<a id="q-167"></a>4. **How do you debug information missing from a PDF?**

→ <a id="ans-q-167"></a>Compare original page with extracted text; inspect OCR, reading order, tables, boundaries and indexing status before tuning vectors.

<a id="q-168"></a>5. **How do you make ingestion retry-safe?**

→ <a id="ans-q-168"></a>Stable document/version IDs, content hashes, idempotent stage writes, explicit processing states and atomic visibility of complete versions.

<a id="q-169"></a>6. **How do you choose chunk size?**

→ <a id="ans-q-169"></a>Answer units and document structure; test recall, exceptions, prompt size and cost; no universal token size.

<a id="q-170"></a>7. **Fixed, recursive or semantic chunking?** 60-MIN CORE

→ <a id="ans-q-170"></a>Fixed is simple; recursive respects structural separators; semantic uses topic-boundary signals but adds cost and threshold sensitivity.

<a id="q-171"></a>8. **What does overlap help and hurt?**

→ <a id="ans-q-171"></a>Preserves boundary context; increases duplicate records, embedding work and repeated evidence; deduplicate during selection.

<a id="q-172"></a>9. **What is parent-child retrieval?**

→ <a id="ans-q-172"></a>Retrieve precise children, expand authorized parent context; cap token size and deduplicate parents.

<a id="q-173"></a>10. **What is an embedding?**

→ <a id="ans-q-173"></a>Model-specific vector representation; similarity signal rather than answer confidence; compatible query/document configuration required.

<a id="q-174"></a>11. **Cosine, dot product or Euclidean distance?**

→ <a id="ans-q-174"></a>Direction versus magnitude-sensitive measures; unit normalization can align rankings; match model recommendation and index operator.

<a id="q-175"></a>12. **What happens when the embedding model changes?**

→ <a id="ans-q-175"></a>Treat as a new space even with identical dimensions; re-embed, validate, version indexes and switch traffic deliberately.

<a id="q-176"></a>13. **Exact search versus ANN?**

→ <a id="ans-q-176"></a>Exact baseline for neighbors; ANN trades recall for resource use and speed; measure ANN recall separately from evidence relevance.

<a id="q-177"></a>14. **Why can filtered pgvector search return fewer than k rows?**

→ <a id="ans-q-177"></a>Candidate filtering after approximate scan; inspect plan, exact baseline and search effort; supported iterative scans can search further within limits.

<a id="q-178"></a>15. **What is dense versus sparse retrieval?**

→ <a id="ans-q-178"></a>Dense represents semantic features in vectors; sparse represents term-oriented features; lexical and learned sparse approaches differ.

<a id="q-179"></a>16. **What does BM25 do?**

→ <a id="ans-q-179"></a>Lexical ranking using term rarity, saturation and length effects; useful for identifiers; analyzer behavior still matters.

<a id="q-180"></a>17. **Why use hybrid search?** 60-MIN CORE

→ <a id="ans-q-180"></a>Complement exact-term and semantic signals; consistent authorization; union/deduplicate candidates and evaluate query slices.

<a id="q-181"></a>18. **What is RRF?**

→ <a id="ans-q-181"></a>Sum reciprocal rank contributions such as 1/(c+rank); combine lists without pretending raw scores share one scale; c is tunable.

<a id="q-182"></a>19. **What does a reranker fix?**

→ <a id="ans-q-182"></a>Candidate ordering and precision; joint query-passage relevance; cannot retrieve missing candidates; adds cost and input-limit risks.

<a id="q-183"></a>20. **When should you rewrite a query?**

→ <a id="ans-q-183"></a>Resolve conversation references or search phrasing; preserve identifiers, dates and negation; log original and rewrite; clarify unresolved ambiguity.

<a id="q-184"></a>21. **What is multi-query retrieval?**

→ <a id="ans-q-184"></a>Bounded paraphrases/subquestions, multiple searches, fusion and deduplication; improved coverage versus latency, drift and backend load.

<a id="q-185"></a>22. **What is contextual retrieval?**

→ <a id="ans-q-185"></a>Add document-specific context during indexing; preserve original evidence; compare with deterministic headings; generated prefix can be wrong.

<a id="q-186"></a>23. **How do you construct the final context?**

→ <a id="ans-q-186"></a>Token budget including output reserve; relevant diverse evidence, deduplication, source/version labels and necessary exceptions.

<a id="q-187"></a>24. **Why does RAG still hallucinate?**

→ <a id="ans-q-187"></a>Missing or misleading evidence, context truncation, ignored exceptions and model inference; oracle-context test isolates generation problems.

<a id="q-188"></a>25. **How do you validate citations?**

→ <a id="ans-q-188"></a>ID exists in supplied context, claim supported by cited span, important claims covered and user authorized to open source.

<a id="q-189"></a>26. **Precision@k versus recall@k?**

→ <a id="ans-q-189"></a>Relevant retrieved/k versus relevant retrieved/all labeled relevant; declare evidence unit, short-list handling and duplicate policy.

<a id="q-190"></a>27. **What do MRR and nDCG measure?**

→ <a id="ans-q-190"></a>First relevant rank versus quality of graded ordering; explicit gain/discount formula and representative labeled cases.

<a id="q-191"></a>28. **Groundedness versus correctness?**

→ <a id="ans-q-191"></a>Supported by supplied evidence versus matches trusted truth; stale evidence can produce grounded but wrong answers; also measure completeness and abstention.

<a id="q-192"></a>29. **How do you debug and monitor production RAG?**

→ <a id="ans-q-192"></a>Trace corpus→parse→chunk→index→retrieve→rank→context→generate→deliver; preserve failing cases; monitor freshness, quality probes, permissions, latency and cost.

<a id="q-193"></a>30. **How do you reduce latency and cost safely?**

→ <a id="ans-q-193"></a>Stage timings, bounded parallel search, tuned candidates, smaller validated models and versioned permission-aware caches; include retries, model tokens and infrastructure in cost.

<a id="q-194"></a>31. **How does RAG Fusion improve recall over single-query hybrid search?**

→ <a id="ans-q-194"></a>Generates 3–4 multi-perspective sub-queries via an LLM, runs parallel hybrid retrieval for each, and merges all candidate lists with Reciprocal Rank Fusion (RRF) so documents consistently ranked well across phrasings bubble to the top.

<a id="q-195"></a>32. **How does HyDE (Hypothetical Document Embeddings) work and when does it fail?**

→ <a id="ans-q-195"></a>Prompts an LLM to write a hypothetical answer document and embeds that document to bridge the query-to-document style gap; fails when the topic is completely unfamiliar to the LLM and it fabricates misleading domain terminology.

<a id="q-196"></a>33. **How does Corrective RAG (CRAG) prevent bad retrievals from causing hallucinations?**

→ <a id="ans-q-196"></a>A lightweight retrieval evaluator scores retrieved chunks as `Correct`, `Ambiguous`, or `Incorrect`; `Correct` chunks undergo sentence-strip refinement, while `Incorrect`/`Ambiguous` trigger query rewriting and fallback web/API search.

<a id="q-197"></a>34. **What are reflection tokens in Self-RAG?**

→ <a id="ans-q-197"></a>Special tokens (`[Retrieve]`, `[IsRel]`, `[IsSup]`, `[IsUse]`) that let the model decide dynamically whether retrieval is needed and self-critique whether each generated segment is supported by cited evidence.

<a id="q-198"></a>35. **When does GraphRAG outperform standard vector RAG?**

→ <a id="ans-q-198"></a>On global sensemaking (\"What are the top themes across all 10,000 incident reports?\") and multi-hop relational queries where answers require traversing entity-relationship edges and hierarchical Leiden community summaries.

<a id="q-199"></a>36. **What distinguishes Agentic RAG from a fixed RAG pipeline?**

→ <a id="ans-q-199"></a>An agent router plans across multiple tools (SQL DB, Vector Index, Graph, Web API), decomposes multi-hop questions, critiques whether retrieved evidence is sufficient, and reformulates queries iteratively under a step budget.

<a id="q-200"></a>37. **Compare Multi-Vector Summary Indexing vs. ColPali Late-Interaction for Multimodal PDF RAG.**

→ <a id="ans-q-200"></a>Summary indexing extracts tables/charts via a VLM into text summaries linked to raw parent assets; ColPali embeds visual page patches directly with a Vision-Language model so queries match layout/tables without brittle OCR pipelines.

<a id="q-201"></a>38. **How does HNSW work internally?**

→ <a id="ans-q-201"></a>Builds a multi-layer proximity graph where upper layers have sparse long-range skip links for fast greedy routing and Layer 0 holds all vectors with up to 2M short-range edges.

<a id="q-202"></a>39. **Why does post-filtering a global HNSW Top-K search fail in multi-tenant RAG?**

→ <a id="ans-q-202"></a>If a tenant owns 0.1% of vectors, a global Top-50 search likely returns 0 chunks for that tenant; always use pre-filtering or per-tenant partitions/namespaces.

<a id="q-203"></a>40. **Compare HNSW, IVF-Flat, and IVF-PQ on RAM, recall, and latency.**

→ <a id="ans-q-203"></a>HNSW gives highest recall and lowest latency at high RAM cost; IVF-Flat partitions space into Voronoi cells (`nlist`/`nprobe`); IVF-PQ compresses sub-vectors into 8-bit codebooks (16 × –64 × less RAM) but requires float rescoring to recover recall.

<a id="q-204"></a>41. **What are Matryoshka Representation Learning (MRL) embeddings?**

→ <a id="ans-q-204"></a>Embeddings trained with nested loss across prefix dimensions (256, 512, 1536) so you can truncate vectors to 256 dims for fast coarse filtering and rescore Top-100 with full 1536 dims.

<a id="q-205"></a>42. **Compare Bi-Encoder, Cross-Encoder, and ColBERT (Late Interaction).**

→ <a id="ans-q-205"></a>Bi-Encoder embeds query and doc independently (fast ANN); Cross-Encoder runs full cross-attention over `(query, doc)` pairs (highest accuracy, no precomputed doc vectors); ColBERT precomputes token-level doc vectors and scores via fast `MaxSim` operator.

<a id="q-206"></a>43. **What is the \"Lost in the Middle\" phenomenon and how do you mitigate it?**

→ <a id="ans-q-206"></a>LLMs attend strongest to the very beginning and very end of long contexts; cap final context to Top 5–8 reranked chunks and place the highest-scoring chunks at the edges.

<a id="q-207"></a>44. **How do you define the RAG Triad metrics mathematically?**

→ <a id="ans-q-207"></a>(1) **Context Precision/Recall** (Query ↔ Context), (2) **Faithfulness / Groundedness** = (claims supported by context) / (total claims in answer) (Context ↔ Answer), (3) **Answer Relevance** (Query ↔ Answer).

<a id="q-208"></a>45. **What causes Semantic Cache poisoning in RAG and how do you prevent it?**

→ <a id="ans-q-208"></a>High cosine similarity between opposite queries (\"revenue in Q1 2024\" vs. \"revenue in Q1 2025\") or cross-tenant hits; prevent by requiring exact match on extracted entities/dates/numbers and scoping cache keys by `(tenant_id, acl_hash, index_version)`.

<a id="q-209"></a>46. **How does Contextual Retrieval (Anthropic pattern) reduce chunk ambiguity?**

→ <a id="ans-q-209"></a>Prepends a concise 50-token document-level context header (e.g., \"This chunk is from Acme Corp's Q3 2025 10-Q filing, Section Risk Factors\") to each chunk before embedding and BM25 indexing.

<a id="q-210"></a>47. **How do you upgrade an embedding model in production with zero downtime?**

→ <a id="ans-q-210"></a>Provision a parallel shadow index (`index_v2`), backfill embeddings asynchronously, run dual-read recall evaluation, atomically swap the index alias (`prod_docs -> index_v2`), and retain `index_v1` briefly for instant rollback.

<a id="q-211"></a>48. **How do you debug whether a bad RAG answer is a Retrieval failure or a Generation failure?** 60-MIN CORE

→ <a id="ans-q-211"></a>Inspect the logged retrieved chunk IDs: if the gold evidence is missing from Top-K, fix chunking/hybrid retrieval/reranking; if the gold evidence is present in Top-K but ignored or distorted, fix prompt framing, context ordering, or model tier.

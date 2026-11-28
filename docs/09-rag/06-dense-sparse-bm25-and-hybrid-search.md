---
title: "Dense, sparse, BM25 and hybrid search"
original_id: "7.6"
part: "09-rag"
priority: P0
status: todo
last_verified: ""
tags: []
---

# Dense, sparse, BM25 and hybrid search

## Interview question

“Why use hybrid retrieval if embeddings already capture meaning?”

## Key takeaway

Use complementary retrieval signals and evaluate by question category. Fuse ranks or calibrated scores, not arbitrary raw values.

🧩 Understand it

## Concept

Dense retrieval matches vector representations. Sparse retrieval uses term-oriented representations, including classical lexical retrieval and learned sparse methods. BM25 is a lexical ranking function; hybrid search combines complementary ranked results.

## How it works

BM25 rewards query term matches while accounting for term rarity, document length and diminishing returns from repeated occurrences. It can distinguish an exact product code that dense embeddings blur. Tokenization and analyzers still matter: punctuation, stemming and hyphens can change matches. A lexical engine is not automatically an exact substring search.

Dense retrieval helps when questions and documents express the same idea differently. It can struggle with exact identifiers, numeric distinctions and negation. Neither approach dominates on every query class.

Run both retrieval paths against the authorized corpus, union candidates, deduplicate by stable chunk ID and fuse rankings. Reciprocal Rank Fusion assigns a contribution such as `1/(c + rank)` from each list. The constant `c` is a tuning parameter, not retrieval top-k. Rank fusion avoids treating incomparable raw BM25 and cosine scores as though they shared a scale. Weighted fusion is possible, but its weights need validation.

## Example

For “E104 certificate rotation failed,” lexical search finds E104 while dense search finds a troubleshooting passage describing expired credentials. With illustrative `c=60`, a chunk ranked 1 in one list and 4 in the other scores `1/61 + 1/64 ≈ 0.0320`. Another ranked 2 in both scores `2/62 ≈ 0.0323`. Agreement can outrank a single list's winner. This arithmetic is an example, not a universal optimum.

🗣️ Say it: your ~60-second answer

## Strong answer

“Semantic similarity and lexical precision cover different errors. In technical documents, a single code or version number can determine the answer. I would compare dense, lexical and hybrid retrieval on those question categories. I would fuse ranked lists rather than add raw scores blindly, and I would keep access filters identical across retrieval paths.”

⚠️ Defend it: what breaks and what it costs

## Failure modes

One path omits authorization. Duplicate chunks occupy several positions. An analyzer removes important symbols. Hybrid increases recall but passes too much irrelevant context to generation.

## Trade-offs

Hybrid adds compute and operational complexity. It often improves coverage, but only a measured workload shows whether the gain justifies the cost. PostgreSQL's built-in full-text ranking functions should not be labeled BM25 unless a BM25 implementation is actually used.

🧪 Self-test: answer these aloud before moving on

## Follow-up questions

How do you tune candidate counts? What if lexical search is empty? Why does PostgreSQL full-text search not automatically mean BM25?

**🚧 Interview depth ends here.** You are done with this topic when you can answer the ❓ question above *aloud in about 60 seconds*: key takeaway + one example + one failure mode. Rate yourself on the recall card. Saw an unfamiliar term? Click the dotted term for a one-line definition, or press P to park it. Don't open a new tab.

**🔬 Visual cheat sheet (optional): diagram, traps and production rules**

RAG 101 Cheat Sheet · Module 07A — Hybrid Search (BM25 + Dense Vectors + RRF)

### 💡 Mental Model: Combining a Sniper Rifle (BM25 Exact Keywords) with a Radar Net (Dense Semantics)

Dense vector search excels at paraphrases (*"resetting credentials" ↔ "password rotation"*), but often blurs exact identifiers like SKU numbers, error code `ERR_TLS_104`, or version `v9.2.1`. Lexical **BM25** nails exact rare tokens using Inverse Document Frequency (IDF) and length normalization. **Hybrid Search** runs both in parallel and merges their ranked lists using **Reciprocal Rank Fusion (`RRF(d) = ∑<sub>m</sub> 1 / (k + rank<sub>m</sub>(d))`, typically `k = 60`)** so you never have to calibrate incompatible raw BM25 and cosine scales.

![Parallel Lexical BM25 and Dense Vector Search Merged via Reciprocal Rank Fusion (RRF) Authorized Query "E104 cert rotation failed in v9" + tenant_id = $1 Sparse / Lexical Path (BM25 / GIN) Rank 1: Chunk #42 (has "E104", score=14.2) Rank 2: Chunk #19 (has "E104", score=11.8) Rank 3: Chunk #88 (has "v9", score=6.1) ✓ Exact identifier match ("E104") Dense Vector Path (HNSW Cosine) Rank 1: Chunk #77 ("TLS renewal", cos=0.89) Rank 2: Chunk #19 ("expired cert", cos=0.86) Rank 4: Chunk #42 ("E104 table", cos=0.81) ✓ Semantic concept match ("expired cert") Reciprocal Rank Fusion (k = 60) RRF_Score(chunk) = 1/(60 + rank_bm25) + 1/(60 + rank_dense) #1 Winner: Chunk #19 (Rank 2 in Both!) Score = 1/(60+2) + 1/(60+2) = 2/62 = 0.03226 #2 Runner-up: Chunk #42 (Rank 1 BM25, Rank 4 Dense) Score = 1/(60+1) + 1/(60+4) = 0.01639 + 0.01563 = 0.03202 #3 Third: Chunk #77 (Rank — BM25, Rank 1 Dense) Score = 0 + 1/(60+1) = 0.01639 Consensus chunks that rank near the top of BOTH lexical and semantic retrievers automatically bubble to #1.](../../assets/diagrams/09-rag-dense-sparse-bm25-and-hybrid-search-1.svg)

Figure 7.6A — Hybrid Search executing Lexical BM25 and Dense Vector retrieval in parallel, fused via RRF (`k = 60`).

Runnable Production PostgreSQL Hybrid Search Query (`pgvector` + Full-Text `tsvector` with RRF):

```sql
-- Both CTEs enforce the exact same tenant_id & active status predicates before ranking!
WITH dense_hits AS (
    SELECT chunk_id,
           ROW_NUMBER() OVER (ORDER BY embedding <=> $1::vector) AS r_dense
    FROM knowledge_chunk
    WHERE tenant_id = $2 AND status = 'active'
    ORDER BY embedding <=> $1::vector
    LIMIT 50
),
lexical_hits AS (
    SELECT chunk_id,
           ROW_NUMBER() OVER (ORDER BY ts_rank_cd(search_tsv, websearch_to_tsquery('english', $3)) DESC) AS r_lex
    FROM knowledge_chunk
    WHERE tenant_id = $2 AND status = 'active'
      AND search_tsv @@ websearch_to_tsquery('english', $3)
    ORDER BY ts_rank_cd(search_tsv, websearch_to_tsquery('english', $3)) DESC
    LIMIT 50
)
SELECT c.chunk_id, c.parent_id, c.section_path, c.body,
       COALESCE(1.0 / (60 + d.r_dense), 0.0) + COALESCE(1.0 / (60 + l.r_lex), 0.0) AS rrf_score,
       d.r_dense, l.r_lex
FROM dense_hits d
FULL OUTER JOIN lexical_hits l USING (chunk_id)
JOIN knowledge_chunk c USING (chunk_id)
ORDER BY rrf_score DESC
LIMIT 20;
```

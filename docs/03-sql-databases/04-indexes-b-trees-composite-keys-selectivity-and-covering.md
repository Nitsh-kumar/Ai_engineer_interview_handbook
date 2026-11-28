---
title: "Indexes: B-trees, composite keys, selectivity and covering"
original_id: "3.4"
part: "03-sql-databases"
priority: P0
status: todo
last_verified: ""
tags: []
---

# Indexes: B-trees, composite keys, selectivity and covering

## Interview question

“Why is PostgreSQL ignoring my index?”

## Key takeaway

Design an index for an actual filter, order and result shape. Confirm that saved read work exceeds added write and storage cost.

🧩 Understand it

## Concept

An index is an additional access structure that helps locate rows without scanning every table page. PostgreSQL B-tree indexes support equality, ranges and compatible ordering. Composite indexes order entries by several keys. Selectivity describes how much of a table a predicate excludes. A covering index includes values needed by a query beyond its search keys.

## How it works

A B-tree provides a balanced path through sorted keys to matching entries. PostgreSQL then often visits heap pages to check visibility and retrieve values. An index-only scan can avoid many heap accesses when the index contains the required columns and visibility information permits it. `INCLUDE` columns provide payload without changing the search-key order.

For `(tenant_id, created_at, id)`, tenant equality followed by a time range is a natural fit. The useful order depends on equality conditions, ranges, sorting and workload, not only the most selective column. PostgreSQL 18 can use B-tree skip scans in suitable cases, so “a composite index can never help without its first column” is too absolute. Do not depend on that optimization without inspecting the actual plan and supported version.

## Example

```sql
CREATE INDEX documents_feed_idx
ON documents (tenant_id, created_at DESC, id DESC)
INCLUDE (status);

CREATE INDEX documents_pending_idx
ON documents (tenant_id, created_at)
WHERE status = 'pending';
```

The first supports a tenant feed. The partial index is smaller because it indexes pending rows only; queries must have a predicate the planner can match to its condition.

🗣️ Say it: your ~60-second answer

## Strong answer

“I would inspect `EXPLAIN (ANALYZE, BUFFERS)` with realistic parameters. A sequential scan may be cheaper when the query returns much of a small or cached table. I would check estimates, statistics, casts or functions on indexed columns, composite-key order, sort requirements and heap fetches. I would also check whether prepared-plan behavior differs across tenants with very different data volumes.”

⚠️ Defend it: what breaks and what it costs

## Failure modes

Every index consumes storage and write work. Unused indexes increase maintenance cost. A function such as `lower(email)` generally needs a matching expression index for that expression. Low selectivity can cause many random heap reads. Index-only scan expectations fail when frequent updates prevent pages from being marked all-visible.

## Trade-offs

B-tree is a good default for scalar lookup and order. GIN fits appropriate containment and full-text operators; BRIN can fit very large naturally correlated data such as append-ordered timestamps. A wider index may improve reads while slowing ingestion. Concurrent index creation reduces write blocking but has operational restrictions and failure states.

🧪 Self-test: answer these aloud before moving on

## Follow-up questions

- Why might a Boolean column make a weak standalone index?
- What is the cost of adding five indexes to a write-heavy table?
- When do GIN or BRIN fit better than B-tree?

**🚧 Interview depth ends here.** You are done with this topic when you can answer the ❓ question above *aloud in about 60 seconds*: key takeaway + one example + one failure mode. Rate yourself on the recall card. Saw an unfamiliar term? Click the dotted term for a one-line definition, or press P to park it. Don't open a new tab.

**🔬 Visual cheat sheet (optional): diagram, traps and production rules**

VISUAL CHEAT SHEET **Phonebook Rule & Index Anatomy — B-Tree Left-Prefix, GIN & HNSW Vector Graphs**

**💡 Mental Model:** A composite B-Tree index on `(tenant_id, status, created_at)` is sorted exactly like a phonebook sorted by `(LastName, FirstName, BirthYear)`. You can jump to `LastName='Smith'` in `O(log N)`. You can find `LastName='Smith' AND FirstName='Alice'`. But if you only know `FirstName='Alice'` (skipping the leading column), the phonebook order is useless! Furthermore, once you use a range condition (`FirstName > 'B'`), any column to the right (`BirthYear`) is no longer contiguous and cannot use the index for direct lookup.

1. **Step 1 (B-Tree & Covering `INCLUDE`):** B-Tree leaf pages form a doubly-linked sorted chain for fast range scans. Adding `INCLUDE (title)` stores non-key payload in leaf pages for a zero-heap **Index-Only Scan**.
2. **Step 2 (GIN Inverted Index):** Splits JSONB keys, arrays, or `tsvector` tokens into an inverted postings list (`token -> [ctid1, ctid2]`)—essential for metadata filtering and lexical BM25/FTS.
3. **Step 3 (HNSW Vector Index):** Builds a multi-layer proximity graph for approximate nearest neighbor (`<=>` cosine distance) search in `O(log N)` hops, traded off via `m` (edges/node) and `ef_search` (beam width).

![Composite B-Tree left-prefix and equality-before-range rule alongside GIN and HNSW vector index internals](../../assets/diagrams/03-sql-databases-indexes-b-trees-composite-keys-selectivity-and-covering-1.svg)

Composite B-Tree indexes require leading column predicates and equality columns before range columns. Right: Covering/Partial B-Trees, GIN inverted lists for JSONB/lexical search, and HNSW graphs for dense embeddings.

### ✅ When It Shines

- **Equality-Before-Range Ordering:** `CREATE INDEX ON chunks (tenant_id, doc_type, created_at DESC) INCLUDE (content)` serves multi-tenant filtered feeds in sub-millisecond Index-Only Scans.
- **Partial Indexes:** `WHERE status = 'pending'` keeps job-queue indexes tiny even when 99% of historical rows are `'completed'`.

### ⚠️ When It Struggles / Traps

- Wrapping an indexed column in a function (`WHERE LOWER(email) = 'a@b.com'` or `WHERE DATE(created_at) = ...`) disables a standard B-Tree index unless you built an explicit expression index!
- Pre-filtering HNSW vector search on a selective tenant predicate can return fewer than `K` results unless `hnsw.iterative_scan = relaxed_order` (pgvector 0.8+) or partitioned tables are used.

### 🎯 ~4-YoE Production Rule

- Always order composite B-Tree columns as **(1) Exact Equality predicates (`=`) → (2) Range/Sort predicate (`>`, `ORDER BY`) → (3) `INCLUDE` payload columns**, and verify with `EXPLAIN (ANALYZE, BUFFERS)`.

---
title: "Subqueries, CTEs and window functions"
original_id: "3.3"
part: "03-sql-databases"
priority: P0
status: todo
last_verified: ""
tags: []
---

# Subqueries, CTEs and window functions

## Interview question

“How do you fetch the latest ingestion attempt per document?”

## Key takeaway

CTEs organize reasoning; windows preserve detail. Always define tie behavior and frame semantics when order matters.

🧩 Understand it

## Concept

A subquery supplies rows or a scalar value to another query. A common table expression, introduced by `WITH`, names a query step. A window function calculates over related rows while keeping each input row. Use aggregation when you want fewer rows; use a window when you want row detail plus group context.

## How it works

`PARTITION BY` defines independent window groups; window `ORDER BY` defines their sequence. `ROW_NUMBER` assigns unique positions, `RANK` leaves gaps after ties, and `DENSE_RANK` does not. Add a stable tie-breaker when only one row should win. Window results usually require a subquery or CTE before filtering. PostgreSQL can inline eligible CTEs; a CTE is not inherently an optimization fence or a guaranteed temporary table.

## Example

```sql
WITH ranked AS (
  SELECT id, tenant_id, status, created_at,
         ROW_NUMBER() OVER (
           PARTITION BY tenant_id ORDER BY created_at DESC, id DESC
         ) AS position
  FROM documents
)
SELECT id, tenant_id, status
FROM ranked
WHERE position <= 3;
```

This returns the latest three documents per tenant, including a deterministic rule for equal timestamps.

```sql
SELECT tenant_id, created_at, tokens,
       SUM(tokens) OVER (
         PARTITION BY tenant_id ORDER BY created_at, id
         ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
       ) AS cumulative_tokens
FROM llm_requests;
```

The explicit frame avoids surprises from peers sharing an ordering value. These illustrative usage records would need their own table.

🗣️ Say it: your ~60-second answer

## Strong answer

“I would partition attempts by document and order by attempt time plus a unique tie-breaker, then select row number one. A PostgreSQL `DISTINCT ON` query is another option. I would index document ID followed by the descending ordering columns if this is frequent, and check whether the query scans all attempts or can restrict to requested documents first.”

⚠️ Defend it: what breaks and what it costs

## Failure modes

Selecting a maximum timestamp and unrelated status produces an invalid or misleading query. Missing tie-breakers create unstable results. Recursive queries without termination can exhaust resources. Repeated correlated work may execute per outer row, though the planner can transform some cases. Large sorts can spill to disk.

## Trade-offs

CTEs improve readability and make complex reasoning reviewable. Materialization can avoid repeated expensive work or prevent useful predicate pushdown. PostgreSQL supports explicit materialization controls for applicable CTEs; measure rather than assuming either choice is faster. Window functions are expressive but do not automatically avoid scanning and sorting.

🧪 Self-test: answer these aloud before moving on

## Follow-up questions

- Why does `MAX(created_at)` not return the associated status safely?
- When would a correlated subquery be expensive?
- How do recursive CTEs terminate?

**🚧 Interview depth ends here.** You are done with this topic when you can answer the ❓ question above *aloud in about 60 seconds*: key takeaway + one example + one failure mode. Rate yourself on the recall card. Saw an unfamiliar term? Click the dotted term for a one-line definition, or press P to park it. Don't open a new tab.

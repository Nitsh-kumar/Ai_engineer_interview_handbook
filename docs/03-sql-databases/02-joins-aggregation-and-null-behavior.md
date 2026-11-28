---
title: "Joins, aggregation and null behavior"
original_id: "3.2"
part: "03-sql-databases"
priority: P0
status: todo
last_verified: ""
tags: []
---

# Joins, aggregation and null behavior

## Interview question

“Why did your report count each document three times?”

## Key takeaway

State the intended row grain before writing SQL: one row per document, chunk, tenant or event. Most wrong aggregate answers are wrong-grain problems.

🧩 Understand it

## Concept

A join combines rows according to a condition. An inner join returns matches. A left join preserves every left row and fills unmatched right values with null. Aggregation reduces rows into groups. SQL uses three-valued logic: true, false and unknown, so null handling changes query results.

## How it works

A one-to-many join multiplies parent rows. Joining two independent one-to-many relationships can multiply them again. `WHERE` filters rows before grouping; `HAVING` filters groups after aggregation. `COUNT(*)` counts rows; `COUNT(column)` counts non-null values. In a left join, putting a right-table filter in `WHERE` commonly removes unmatched rows, effectively defeating the preservation intended by the join.

## Example

```sql
SELECT d.id, COUNT(c.id) AS ready_chunks
FROM documents d
LEFT JOIN chunks c
  ON c.document_id = d.id AND c.status = 'ready'
WHERE d.tenant_id = 17
GROUP BY d.id
HAVING COUNT(c.id) < 5;
```

This includes documents with zero ready chunks. `COUNT(*)` would incorrectly report one joined row for such documents. The example assumes a chunks table with `id`, `document_id` and `status`.

```sql
SELECT d.id
FROM documents d
WHERE NOT EXISTS (
  SELECT 1 FROM chunks c WHERE c.document_id = d.id
);
```

`NOT EXISTS` expresses absence clearly. `NOT IN (subquery)` can unexpectedly return no qualifying rows if the subquery includes null.

🗣️ Say it: your ~60-second answer

## Strong answer

“I would inspect the cardinality of every join. A document joined to three chunks produces three rows before aggregation. If I also join tags, counts can multiply. I would aggregate each child relationship before joining, or use `EXISTS` when I only need to test membership. `DISTINCT` can hide the symptom without fixing the underlying calculation.”

⚠️ Defend it: what breaks and what it costs

## Failure modes

An omitted join predicate causes a Cartesian product. Counting nullable fields undercounts. `column = NULL` never means “is null”; use `IS NULL`. Using an inner join to find missing children removes precisely the rows you want. Aggregating after an accidental many-to-many multiplication corrupts totals.

## Trade-offs

`EXISTS` communicates a semi-join requirement without materializing child columns. Pre-aggregation can reduce join volume but must preserve the correct grouping scope. Outer joins express optional relationships; they require deliberate null semantics. Choose based on required rows, then inspect the resulting plan.

🧪 Self-test: answer these aloud before moving on

## Follow-up questions

- Where should a right-side condition go in a left join?
- How do `UNION` and `UNION ALL` differ?
- What does `SUM` return over no matching rows?

**🚧 Interview depth ends here.** You are done with this topic when you can answer the ❓ question above *aloud in about 60 seconds*: key takeaway + one example + one failure mode. Rate yourself on the recall card. Saw an unfamiliar term? Click the dotted term for a one-line definition, or press P to park it. Don't open a new tab.

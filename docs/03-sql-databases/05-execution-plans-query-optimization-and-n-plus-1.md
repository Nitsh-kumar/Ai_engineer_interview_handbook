---
title: "Execution plans, query optimization and N+1"
original_id: "3.5"
part: "03-sql-databases"
priority: P0
status: todo
last_verified: ""
tags: []
---

# Execution plans, query optimization and N+1

## Interview question

“An endpoint has low CPU but high latency. What database checks come first?”

## Key takeaway

Measure where time goes. Fix row volume, round trips and lock waits before adding speculative infrastructure.

🧩 Understand it

## Concept

A query plan describes how the database expects to execute SQL. Optimization is the process of reducing unnecessary work while preserving results. N+1 is an application access pattern: one query loads parents and then one additional query loads each parent's children.

## How it works

The optimizer estimates row counts and operation costs using statistics. It chooses scans, join order and join algorithms. Nested loops can work well for a small outer input with indexed inner lookup; hash joins can fit larger equality joins; merge joins can benefit from sorted inputs. Estimates are not elapsed milliseconds. `EXPLAIN ANALYZE` actually runs the statement and reports observed execution. Buffer counters help distinguish cache activity and physical reads.

## Example

```sql
EXPLAIN (ANALYZE, BUFFERS)
SELECT id, status FROM documents
WHERE tenant_id = 17
ORDER BY created_at DESC, id DESC
LIMIT 20;
```

Read from leaf operations upward. Compare estimated and actual rows, note loops, sort methods and rows removed by filters. A node with small per-loop time but thousands of loops can dominate. For modifying statements, `ANALYZE` performs the modification; test safely or use an explicit transaction and rollback where appropriate.

🗣️ Say it: your ~60-second answer

## Strong answer

“I would separate pool wait, query execution and application processing using timing spans. I would check slow queries, lock waits, transaction age and query count. Fifty short sequential queries can be slower than one appropriate batch. I would reproduce with representative data, inspect the plan and compare row estimates before changing indexes or pool size.”

⚠️ Defend it: what breaks and what it costs

## Failure modes

Loading child rows lazily creates N+1 round trips. Joining all children eagerly can return huge duplicate parent payloads. Stale statistics cause bad estimates. Overfetching wide JSON or embeddings wastes I/O. Long transactions and lock waits look like slow SQL even when the execution algorithm is reasonable. An index cannot fix a client that makes thousands of unnecessary requests.

## Trade-offs

Batch queries reduce round trips but large `IN` lists and result sets need limits. Precomputed summaries reduce request work but require freshness guarantees. Raising database resources can help capacity; it does not repair bad query shape. Keep performance evidence: baseline, plan, change and resulting latency.

🧪 Self-test: answer these aloud before moving on

## Follow-up questions

- Why can the same SQL be fast in development and slow in production?
- What if the largest tenant is a hundred times larger than average?
- When is eager loading worse than batching?

**🚧 Interview depth ends here.** You are done with this topic when you can answer the ❓ question above *aloud in about 60 seconds*: key takeaway + one example + one failure mode. Rate yourself on the recall card. Saw an unfamiliar term? Click the dotted term for a one-line definition, or press P to park it. Don't open a new tab.

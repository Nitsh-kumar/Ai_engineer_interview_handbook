---
title: "Partitioning, sharding and PostgreSQL maintenance"
original_id: "3.10"
part: "03-sql-databases"
priority: P2
status: todo
last_verified: ""
tags: []
---

# Partitioning, sharding and PostgreSQL maintenance

## Interview question

“The events table has 500 million rows. Would you shard it?”

## Key takeaway

Partition for pruning and data lifecycle. Shard for a proven distribution need, with an explicit routing, migration and cross-shard strategy.

🧩 Understand it

## Concept

Partitioning splits one logical table into smaller physical tables within a database. Sharding distributes data across separate database nodes or ownership units. Partitioning is often a lifecycle and pruning tool; sharding is a larger application and operational change.

## How it works

Declarative partitions route rows by range, list or hash rules. Queries that constrain partition keys can prune irrelevant partitions. Dropping an old time partition can be much cheaper than deleting individual old events. Sharding introduces a routing key and makes cross-shard joins, uniqueness and transactions harder. PostgreSQL MVCC also requires vacuum and statistics maintenance regardless of partitioning.

## Example

```sql
CREATE TABLE usage_events (
  id bigint GENERATED ALWAYS AS IDENTITY,
  tenant_id bigint NOT NULL,
  recorded_at timestamptz NOT NULL,
  tokens integer NOT NULL CHECK (tokens >= 0)
) PARTITION BY RANGE (recorded_at);

CREATE TABLE usage_events_2026_10
PARTITION OF usage_events
FOR VALUES FROM ('2026-10-01T00:00:00Z')
         TO ('2026-11-01T00:00:00Z');
```

This illustrative definition is independent of earlier examples. Production design must create future partitions before writes arrive and define uniqueness compatible with partition keys.

🗣️ Say it: your ~60-second answer

## Strong answer

“I would inspect growth, retention, query patterns and bottlenecks first. Time partitioning may simplify retention and reduce scanned data without cross-node complexity. I would check indexes, vacuum, query shape and storage throughput. I would consider sharding after identifying a primary capacity or isolation limit that simpler changes cannot meet, then choose a routing key that avoids hot tenants.”

⚠️ Defend it: what breaks and what it costs

## Failure modes

No future partition exists and inserts fail. Queries omit the partition key and scan many partitions. Excessive partitions add planning and management overhead. A time-only shard key puts all new writes on one node. Tenant sharding produces a hot shard for a large customer. Long transactions delay cleanup and cause table and index bloat.

## Trade-offs

Time partitioning fits retention but does not automatically distribute writes across machines. Tenant sharding makes ownership intuitive but complicates rebalancing and global analytics. Hash sharding spreads keys but can make locality harder. PostgreSQL JSONB, full-text search and pgvector can consolidate a moderate application, while specialized stores may help when measured requirements justify their operational cost.

🧪 Self-test: answer these aloud before moving on

## Follow-up questions

- What if one tenant owns half the data?
- How do you move a tenant between shards?
- How do you query across all shards for reporting?

**🚧 Interview depth ends here.** You are done with this topic when you can answer the ❓ question above *aloud in about 60 seconds*: key takeaway + one example + one failure mode. Rate yourself on the recall card. Saw an unfamiliar term? Click the dotted term for a one-line definition, or press P to park it. Don't open a new tab.

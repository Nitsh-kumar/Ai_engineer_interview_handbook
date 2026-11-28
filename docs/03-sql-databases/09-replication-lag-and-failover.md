---
title: "Replication, lag and failover"
original_id: "3.9"
part: "03-sql-databases"
priority: P0
status: todo
last_verified: ""
tags: []
---

# Replication, lag and failover

## Interview question

“Can we send every GET to a replica?”

## Key takeaway

Specify consistency and recovery objectives per operation. “We have a replica” does not answer how much data can be lost or how stale a read can be.

🧩 Understand it

## Concept

A primary accepts writes; replicas replay changes and may serve reads. Replication helps availability and read scale. It does not automatically preserve read-after-write consistency or provide zero data loss. Replication lag is the distance between primary progress and replica receipt or replay.

## How it works

PostgreSQL physical streaming replication transmits WAL records. A replica may have received data that it has not yet replayed. Asynchronous commit to replicas allows the primary to return before replica confirmation. Synchronous settings can wait for defined durability or replay stages, changing both latency and failure behavior. A failover mechanism must select a replacement and fence the old primary to avoid conflicting writers.

## Example

A user uploads a document. The API commits metadata on the primary, then a status request goes to a replica that has not replayed the insert. The API returns “not found,” although the upload succeeded. Route the immediate read to the primary, or use a replication-position consistency mechanism if supported and implemented. A fixed delay is a heuristic, not a guarantee.

🗣️ Say it: your ~60-second answer

## Strong answer

“I would classify reads by consistency need. Search analytics may tolerate lag; permissions, job claims and immediate upload status often should read the primary. I would monitor replay lag and failover behavior, and avoid treating replica presence as proof that a recent write is durable there. Replicas also need capacity for replay and their own queries.”

⚠️ Defend it: what breaks and what it costs

## Failure modes

A promoted replica lacks recent writes. Old-primary connections continue to accept changes without fencing. A long standby query conflicts with WAL replay or causes primary bloat under certain standby-feedback choices. A deletion or application mistake replicates promptly; replicas do not substitute for point-in-time backups. Lag-sensitive authorization reads can temporarily expose revoked access.

## Trade-offs

Synchronous replication improves chosen guarantees while adding cross-node latency and potential write unavailability. Asynchronous replication reduces coupling but accepts a data-loss window during failover. Read replicas improve read capacity; they do not increase a single primary's write capacity. Test restoration as well as failover.

🧪 Self-test: answer these aloud before moving on

## Follow-up questions

- What does synchronous replication wait for in your configuration?
- What happens to active connections during failover?
- How do you distinguish replication from backup?

**🚧 Interview depth ends here.** You are done with this topic when you can answer the ❓ question above *aloud in about 60 seconds*: key takeaway + one example + one failure mode. Rate yourself on the recall card. Saw an unfamiliar term? Click the dotted term for a one-line definition, or press P to park it. Don't open a new tab.

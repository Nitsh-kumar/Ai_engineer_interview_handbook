---
title: "Replication, clustering and failure behavior"
original_id: "4.5"
part: "04-redis-caching"
priority: unset
status: todo
last_verified: ""
tags: []
---

# Replication, clustering and failure behavior

## Interview question

“What happens to cached permissions after Redis failover?”

## Key takeaway

Plan for missing, stale and ambiguously written data. Test client behavior during failover, not just healthy-state throughput.

🧩 Understand it

## Concept

Replication creates copies for availability and read scaling. Redis Cluster distributes keys across hash slots and nodes. Replication does not make all copies immediately consistent, and clustering does not make a multi-key operation work across arbitrary nodes.

## How it works

Redis replication is generally asynchronous. A primary can acknowledge a write that a replica has not yet received; failover may lose it. Cluster assigns keys to 16,384 hash slots. Clients handle redirection to the owning node. Hash tags such as `{tenant17}` can deliberately place related keys in one slot for operations requiring colocation, but concentrating too much traffic creates a hot slot.

## Example

```text
SET session:{user42}:token abc EX 900
SET session:{user42}:permissions reader EX 900
```

The shared tag can colocate these keys. It does not make their two `SET` commands atomic. Atomic multi-key logic still needs an appropriate transaction or script and a compatible topology.

🗣️ Say it: your ~60-second answer

## Strong answer

“A recent revocation might be absent on the promoted replica if replication was asynchronous. I would avoid relying on a stale cache as the sole authority for sensitive permission decisions. I would also test client reconnects, command timeouts, topology refresh and retry behavior. A retried increment or list push can duplicate an operation if the first response was lost.”

⚠️ Defend it: what breaks and what it costs

## Failure modes

Clients read stale replicas. Failover loses recently acknowledged state. A network partition separates clients from the owner. A cross-slot script fails. One large tenant overloads one shard. Retrying non-idempotent commands after an ambiguous timeout double-counts usage. Reconnection storms add pressure during recovery.

## Trade-offs

Replicas add availability but also lag and failover cases. Cluster increases aggregate capacity but requires cluster-aware clients and slot-compatible operations. Primary-only reads simplify consistency but limit read distribution. For a disposable cache, a controlled bypass may be better than complex consistency mechanisms.

🧪 Self-test: answer these aloud before moving on

## Follow-up questions

- Does `WAIT` turn Redis into a strongly consistent database?
- What happens during resharding?
- How do you handle a network timeout after a successful write?

**🚧 Interview depth ends here.** You are done with this topic when you can answer the ❓ question above *aloud in about 60 seconds*: key takeaway + one example + one failure mode. Rate yourself on the recall card. Saw an unfamiliar term? Click the dotted term for a one-line definition, or press P to park it. Don't open a new tab.

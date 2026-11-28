---
title: "Why Redis exists and how its data structures fit"
original_id: "4.1"
part: "04-redis-caching"
priority: unset
status: todo
last_verified: ""
tags: []
---

# Why Redis exists and how its data structures fit

## Interview question

“Why use Redis if PostgreSQL already stores the data?”

## Key takeaway

Choose a Redis structure for a specific operation, and distinguish disposable acceleration from required application state.

🧩 Understand it

## Concept

Redis provides low-latency operations over in-memory data structures. It can remove repeated database work, store short-lived state and implement counters or coordination. Its value is not merely “RAM is fast”: server-side operations can update useful structures without downloading and rewriting entire objects.

## How it works

A client sends a command; Redis executes the operation and returns a response. Common command execution is serialized on a shard, so a long operation can delay unrelated requests. Redis can use threads for supporting work; “Redis has only one thread” is an oversimplification. A single command is atomic relative to other commands on that server, but a sequence of commands is not automatically atomic. Pipelining reduces network round trips; it does not make a group transactional.

## Example

| Structure | Practical use | Important property |
| --- | --- | --- |
| String | Cached JSON, counter, ownership token | `SET` supports expiry and conditional creation |
| Hash | Small object's named fields | Update fields without replacing the whole object |
| List | Ordered work or recent-item list | Efficient operations at the ends |
| Set | Unique document IDs or membership | Unordered unique members |
| Sorted set | Leaderboard or timestamp-based event window | Members ordered by numeric score |
| Stream | Append-oriented events with consumer groups | Explicit IDs and pending-delivery tracking |

```text
SET doc:17:42:v3 '{"status":"ready"}' EX 120
INCR requests:17
SADD processed:17 document-42
ZADD recent:17 1792051200 document-42
```

Streams are not interchangeable with Pub/Sub. Pub/Sub delivers live messages to currently subscribed clients; it does not provide a durable pending queue for disconnected consumers.

🗣️ Say it: your ~60-second answer

## Strong answer

“I would use it when measurements show repeated reads or short-lived shared state justify another component. PostgreSQL stays authoritative for durable business facts. Redis might cache document metadata or hold a rate-limit counter. I would define a TTL, memory budget and failure behavior first, and verify that a Redis outage does not overwhelm PostgreSQL through uncontrolled cache misses.”

⚠️ Defend it: what breaks and what it costs

## Failure modes

Large values increase network and serialization cost. An unbounded list or set consumes memory indefinitely. A slow script delays other clients. Using Pub/Sub for required ingestion jobs loses work during consumer disconnects. Sending one command per network round trip wastes latency even when server execution is fast.

## Trade-offs

Redis adds operational cost and another consistency boundary. Native structures reduce application work, but complex data manipulation can move too much logic into a shared server. Cache only data with a clear reuse pattern; embeddings or model outputs may be too large or too low-reuse to benefit.

🧪 Self-test: answer these aloud before moving on

## Follow-up questions

- Why is `GET` then `SET` unsafe for a concurrent counter?
- What is pipelining versus an atomic script?
- Which structure would support a rolling time window?

**🚧 Interview depth ends here.** You are done with this topic when you can answer the ❓ question above *aloud in about 60 seconds*: key takeaway + one example + one failure mode. Rate yourself on the recall card. Saw an unfamiliar term? Click the dotted term for a one-line definition, or press P to park it. Don't open a new tab.

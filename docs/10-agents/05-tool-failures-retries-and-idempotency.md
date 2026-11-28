---
title: "Tool failures, retries, and idempotency"
original_id: "8.5"
part: "10-agents"
priority: P0
status: todo
last_verified: ""
tags: []
---

# Tool failures, retries, and idempotency

## Interview question

“Your agent retries a tool and creates duplicate records. How do you fix it?”

## Key takeaway

Retry transport failures according to operation semantics. A timeout is missing evidence, not proof of failure.

🧩 Understand it

## Concept

Agent recovery combines ordinary distributed-systems recovery with model-directed correction. A model may repair a bad query; it cannot determine from a timeout alone whether an external action committed.

## How it works

Classify failure before deciding what to do. Invalid arguments require correction. Permission failures require a valid authorization path. Rate limits require waiting or reduced concurrency. A transient read timeout may justify retry. A mutation timeout creates an uncertain outcome: retry only under an idempotency contract or after reconciliation.

Use bounded exponential backoff with jitter, a run deadline, and provider retry hints. Coordinate retries across layers: three retries in a tool multiplied by three model retries can generate nine attempts. Store a stable application operation ID for the logical action, not a new ID per network attempt. The server should atomically claim that operation key and associate its input fingerprint and result. A repeated key with different input should be rejected.

See [Celery and Queues — Part 5](../05-queues-celery/README.md) for broker delivery and worker acknowledgements. The same duplicate-execution problem appears even when no queue is involved.

## Example

A `create_remediation_job` call times out. The client queries `get_operation(operation_id)`. If completed, it uses that job. If running, it waits within a budget. If absent and the API supports deduplication, it retries with the same key. If neither status lookup nor deduplication exists, it reports uncertainty and avoids an automatic second write.

🗣️ Say it: your ~60-second answer

## Strong answer

“I would make the logical operation idempotent at the service that owns the write. The agent would reuse one operation key across attempts. The service would store the key and result transactionally with the mutation where possible. A timeout would trigger status reconciliation. I would also cap retries and remove overlapping retry loops.”

⚠️ Defend it: what breaks and what it costs

## Failure modes

A unique key is stored after the write and a crash occurs between them. A key expires before a delayed retry. An agent modifies arguments while reusing the key. A compensation fails, leaving partial state. Cross-service recovery may require an outbox and explicit operation states rather than a single database transaction.

## Trade-offs

Automatic retries improve availability for safe operations. Aggressive retries amplify overload and duplicate effects. Compensation supports some business reversals but is not an atomic rollback across services.

🧪 Self-test: answer these aloud before moving on

## Follow-up questions

How long do you retain keys? What if the downstream service is outside your database transaction? Does a successful compensation erase the original event?

**🚧 Interview depth ends here.** You are done with this topic when you can answer the ❓ question above *aloud in about 60 seconds*: key takeaway + one example + one failure mode. Rate yourself on the recall card. Saw an unfamiliar term? Click the dotted term for a one-line definition, or press P to park it. Don't open a new tab.

**🔬 Visual cheat sheet (optional): diagram, traps and production rules**

VISUAL CHEAT SHEET**Tool Error Taxonomy — Retryable Transport vs. Model-Repairable vs. Fatal Policy Errors**

**💡 Mental Model:** Never treat all tool exceptions the same. Classify every tool failure into one of three buckets: (1) **Transient Infrastructure (`429/503/Timeout`)** → code retries with exponential backoff + jitter (only if read-only or carrying an `idempotency_key`!), (2) **Model-Repairable (`ValidationError / Invalid Filter`)** → return structured field hint to the LLM to self-correct once, (3) **Fatal Policy (`401/403/Quota`)** → abort immediately without retrying.

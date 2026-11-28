---
title: "Retry, backoff, timeouts and poison messages"
original_id: "5.3"
part: "05-queues-celery"
priority: P0
status: todo
last_verified: ""
tags: []
---

# Retry, backoff, timeouts and poison messages

## Interview question

“How do you prevent retries from taking down a recovering provider?”

## Key takeaway

Retry only a named recoverable condition, under a deadline. Poison work needs quarantine and diagnosis, not infinite optimism.

🧩 Understand it

## Concept

A retry is a controlled new attempt after failure. Backoff increases delay between attempts; jitter spreads attempts across time. A poison message repeatedly fails because its payload or processing is permanently broken. Dead-lettering moves rejected or exhausted messages to a separate handling path where the broker and topology support it.

## How it works

`self.retry` publishes another attempt, normally using the same task ID and routing context, and raises a special retry exception used by the worker. Automatic retry wraps specified exception classes. Do not retry everything: validation errors, unsupported files and permanent authorization failures usually need terminal handling. Network errors, selected 5xx responses and quota responses may be retryable, subject to deadlines and provider guidance.

```python
class TemporaryUpstreamError(Exception):
    pass

@app.task(bind=True, autoretry_for=(TemporaryUpstreamError,),
          retry_backoff=True, retry_backoff_max=300,
          retry_jitter=True, max_retries=5, acks_late=True)
def embed_document(self, job_id):
    return run_embedding_step(job_id)  # Application implementation.
```

Client connect/read timeouts constrain an individual call. Celery soft and hard time limits constrain worker execution in supported pools, but are not substitutes for I/O timeouts. A hard kill can interrupt cleanup and leave ambiguous external effects.

## Example

If an embedding provider returns 429, record enough context, respect a usable `Retry-After`, and retry with a bounded total age. If the input contains an unsupported encoding, mark the job failed with a useful reason rather than sending it around the queue five times. Keep an operator replay path after the underlying issue is fixed.

🗣️ Say it: your ~60-second answer

## Strong answer

“I would classify errors, use exponential backoff with jitter, cap attempts and total elapsed time, and limit worker concurrency against the provider. I would avoid stacking independent retries in the HTTP client, task wrapper and workflow without calculating their combined attempts. Permanent failures become terminal records or quarantined jobs with an explicit replay decision.”

⚠️ Defend it: what breaks and what it costs

## Failure modes

Retries multiply across layers. Unbounded retry hides a permanently invalid input. A failed task is assumed to reach a dead-letter queue although no exchange is configured. Requeue immediately creates a tight loop. A timeout is treated as proof that the remote operation did not complete. Crash-loop counters stored only after task execution never advance.

## Trade-offs

Short backoff improves recovery from brief blips but increases overload risk. Long backoff increases user wait and stale work. Broker dead-lettering helps inspect transport failures; a durable application job table is still useful for business failure reasons. RabbitMQ dead-lettering needs queue/exchange policy and appropriate rejection behavior; Celery does not automatically dead-letter every exception.

🧪 Self-test: answer these aloud before moving on

## Follow-up questions

- Does retrying with the same task ID prevent duplicates?
- What if publishing the retry itself fails?
- Is a Celery `FAILURE` state a RabbitMQ dead-letter message?

**🚧 Interview depth ends here.** You are done with this topic when you can answer the ❓ question above *aloud in about 60 seconds*: key takeaway + one example + one failure mode. Rate yourself on the recall card. Saw an unfamiliar term? Click the dotted term for a one-line definition, or press P to park it. Don't open a new tab.

---
title: "Why queues exist and Celery's architecture"
original_id: "5.1"
part: "05-queues-celery"
priority: P0
status: todo
last_verified: ""
tags: []
---

# Why queues exist and Celery's architecture

## Interview question

“Why not run ingestion inside the FastAPI request?”

## Key takeaway

Celery moves execution out of the request. Durable acceptance, business progress and result tracking still require explicit design.

🧩 Understand it

## Concept

A queue decouples accepting work from executing it. A producer publishes a message, a broker stores and delivers it, and a worker executes it. Celery is a Python task-processing framework that supplies routing, worker execution, retries, scheduling and optional result tracking. A broker and a result backend are distinct roles even when both use Redis.

## How it works

Calling a registered task directly runs it locally. Calling `delay` or `apply_async` serializes a task name and arguments and publishes a message. Workers know the code registered under that name; the producer does not ship Python function code with each message. A result backend can record states and results. Task IDs identify messages and result records; they do not automatically deduplicate side effects.

A typical lifecycle is publish, broker acceptance, delivery/reservation, execution, result recording and acknowledgment. Exact ordering and failure gaps depend on settings. “PENDING” in a result lookup can mean unknown or not yet recorded, not proof that the broker currently holds the task. `STARTED` tracking is optional. Your durable business job table should describe the user-facing workflow.

## Example

```python
from celery import Celery

app = Celery('ingestion', broker='redis://redis:6379/0',
             backend='redis://results:6379/0')
app.conf.update(timezone='UTC', enable_utc=True)

@app.task(name='ingestion.process_document')
def process_document(job_id):
    # Load authorized job inputs and persist durable progress.
    return {'job_id': job_id}

# Publish small identifiers, not entire documents or secrets.
# process_document.apply_async(args=[job_id], queue='ingestion')
```

Keep the real job identity in your database. Store documents in object storage, then pass their durable identity or job ID.

🗣️ Say it: your ~60-second answer

## Strong answer

“Parsing and embedding can exceed request deadlines and need independent retries and capacity. I would commit a durable job, return 202 with a status URL, and let workers execute it. Queueing buffers bursts but does not create capacity, so I would track queue age and limit admission. I would also handle the database-to-broker publication gap rather than assume returning a task ID proves the whole workflow is durable.”

⚠️ Defend it: what breaks and what it costs

## Failure modes

Unknown task names are rejected. Incompatible payload schemas break old queued tasks after deployment. A result backend outage causes missing status even if business effects completed. Secrets or large documents leak into broker payloads and monitoring. An API returns success before publication is confirmed.

## Trade-offs

Queues absorb bursts and isolate workers but introduce delay, duplicate delivery and operational state. A simple local background callback can fit expendable work, but it does not survive process loss like a properly configured durable workflow. Do not queue work whose result must be returned immediately without a latency reason.

🧪 Self-test: answer these aloud before moving on

## Follow-up questions

- What if the worker does not register the published task name?
- Can the broker be healthy while the result backend is down?
- Why pass IDs rather than a large Python object?

**🚧 Interview depth ends here.** You are done with this topic when you can answer the ❓ question above *aloud in about 60 seconds*: key takeaway + one example + one failure mode. Rate yourself on the recall card. Saw an unfamiliar term? Click the dotted term for a one-line definition, or press P to park it. Don't open a new tab.

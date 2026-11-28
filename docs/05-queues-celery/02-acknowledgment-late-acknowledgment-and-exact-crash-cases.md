---
title: "Acknowledgment, late acknowledgment and exact crash cases"
original_id: "5.2"
part: "05-queues-celery"
priority: P0
status: todo
last_verified: ""
tags: []
---

# Acknowledgment, late acknowledgment and exact crash cases

## Interview question

“Will `acks_late=True` rerun every crashed task?”

## Key takeaway

Acknowledgment governs message ownership, not business correctness. Name the failed process and the exact point of failure before predicting redelivery.

🧩 Understand it

## Concept

An acknowledgment tells the broker that a delivered message no longer needs redelivery. Early acknowledgment reduces duplicate delivery after execution begins but can lose unfinished work. Late acknowledgment delays that decision, improving recovery opportunities while allowing duplicates. Neither setting means exactly-once execution.

## How it works

Celery normally acknowledges before task execution. With `acks_late=True`, acknowledgment is deferred. However, normal task exceptions are not automatically broker retries: the `task_acks_on_failure_or_timeout` default and related version-specific settings matter. In Celery 5.6, a child process that exits abruptly can still cause the parent worker to acknowledge its task even with late acknowledgment. `task_reject_on_worker_lost=True` changes that lost-child case to permit requeueing, and can create repeated crash loops.

Whole-worker or broker-connection loss is different from the parent observing a lost child. RabbitMQ can requeue deliveries left unacknowledged when a channel or connection closes. Redis transport emulates acknowledgment with unacknowledged state and a visibility timeout; recovery timing is transport-specific. A broker may redeliver while an old execution still continues after connection loss, depending on worker cancellation configuration.

## Example

| Failure point | What can happen | Required application response |
| --- | --- | --- |
| Before publication | Broker never sees the task | Durable publication retry or outbox |
| Broker accepted, producer lost response | Producer cannot know if publication succeeded | Retry may duplicate; stable operation identity |
| Early acknowledgment, then worker dies | Broker considers task finished; work may be incomplete | Reconciliation from durable job state |
| Late acknowledgment, whole worker disappears | Unacknowledged work can be redelivered | Idempotent execution and recovery timing |
| Late acknowledgment, child killed, parent survives | Default can acknowledge lost task | Evaluate `task_reject_on_worker_lost`; do not assume redelivery |
| Effect committed, acknowledgment lost | Task may run again although effect succeeded | Durable idempotency |
| Normal exception without retry policy | Task can be failed and acknowledged | Explicit bounded retry for retryable errors |
| Connection loss, execution continues | Another worker may receive the task | Cancellation policy plus idempotent effects |

🗣️ Say it: your ~60-second answer

## Strong answer

“No. I would distinguish the executing child dying from the whole worker losing its broker connection. Celery can acknowledge an abruptly lost child by default even with late acknowledgment. `task_reject_on_worker_lost` changes that behavior but risks loops for a task that always crashes. I would test our broker and worker configuration, make the effect idempotent and reconcile unfinished business jobs.”

⚠️ Defend it: what breaks and what it costs

## Failure modes

Calling all these cases “worker crash” hides materially different outcomes. Assuming late acknowledgment is a retry policy leaves ordinary failures unhandled. Requeueing a task that always exhausts memory can repeatedly kill workers. A shutdown grace period shorter than task duration turns deployments into repeated redelivery events.

## Trade-offs

Early acknowledgment can fit noncritical, recoverable or externally reconciled work. Late acknowledgment suits idempotent tasks requiring recovery after loss. Requeue-on-worker-loss increases recovery but must be paired with attempt limits or quarantine outside a process that dies before updating its own counter.

🧪 Self-test: answer these aloud before moving on

## Follow-up questions

- What if the database committed before the worker died?
- What if a task fails normally rather than crashing the process?
- What happens when the broker connection fails but the task keeps running?

**🚧 Interview depth ends here.** You are done with this topic when you can answer the ❓ question above *aloud in about 60 seconds*: key takeaway + one example + one failure mode. Rate yourself on the recall card. Saw an unfamiliar term? Click the dotted term for a one-line definition, or press P to park it. Don't open a new tab.

**🔬 Visual cheat sheet (optional): diagram, traps and production rules**

VISUAL CHEAT SHEET **The Three Crash Traps — Early Ack Loss, `prefetch=4` Head-of-Line Blocking & Visibility Timeout**

**💡 Mental Model:** By default, Celery configures workers for high-throughput 5ms web tasks (`acks_late=False`, `worker_prefetch_multiplier=4`)—which is **catastrophic for 30-second AI/RAG jobs**! First, with `acks_late=False` (Early Ack), the worker tells the broker "Delete this message!" the millisecond it pops the job off the queue; if the pod gets OOMKilled (`SIGKILL`) 5 seconds later, the job is permanently lost. Second, with `prefetch=4`, one worker grabs 4 heavy PDF jobs at once and hoards 3 of them in local RAM while idle sibling pods sit starving. Third, when using Redis/SQS with `acks_late=True`, if a job takes 40 minutes and exceeds the broker's 30-minute `visibility_timeout`, the broker assumes the worker died and hands a **second copy** of the job to another worker while the first is still running!

1. **Step 1 (`task_acks_late=True` + `task_reject_on_worker_lost=True`):** Defer broker `ACK` until the function finishes (or re-queue if the child process crashes with `SIGKILL`).
2. **Step 2 (`worker_prefetch_multiplier=1`):** Ensure each worker slot pulls only 1 task at a time so slow LLM/indexing tasks never block fast tasks behind them.
3. **Step 3 (`visibility_timeout` > `task_time_limit`):** Set broker visibility timeout to at least `2x–3x` your hard task timeout so living tasks are never redelivered early.

![Celery early ack message loss versus late ack and visibility timeout duplicate redelivery timeline](../../assets/diagrams/05-queues-celery-acknowledgment-late-acknowledgment-and-exact-crash-cases-1.svg)

Timeline of Celery delivery semantics: (1) Early ack loses tasks on worker crash, (2) Late ack + `prefetch=1` enables crash redelivery without hoarding, and (3) under Redis/SQS brokers, a task whose runtime exceeds `visibility_timeout` while its message is still unacknowledged risks concurrent redelivery (causing duplicate execution, duplicate billing, and duplicate side effects unless guarded by an idempotent lease).

### ✅ When It Shines

- Combining `task_acks_late=True`, `task_reject_on_worker_lost=True`, and `worker_prefetch_multiplier=1` on dedicated GPU/LLM queues.
- Pair `SoftTimeLimitExceeded` (`soft_time_limit=120`) to save partial checkpoints cleanly before `time_limit=135` sends `SIGKILL`.

### ⚠️ When It Struggles / Traps

- **Infinite Poison-Pill Loop:** If a malformed PDF deterministically segfaults C-extensions (OOM / `SIGSEGV`), `task_reject_on_worker_lost=True` will re-queue it forever and crash every worker in your cluster unless you track attempt counts in DB/Redis and route to a Dead-Letter Queue (DLQ)!

### 🎯 ~4-YoE Production Rule

- Because network drops or worker crashes between "side effect succeeded" and "broker received ACK" are physically unavoidable, **At-Least-Once delivery + Idempotent task execution** is the only reliable distributed systems contract.

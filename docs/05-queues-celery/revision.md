## Redis / Celery — 12 questions

<a id="q-107"></a>6. **What does late acknowledgment guarantee?** 60-MIN CORE

→ <a id="ans-q-107"></a>Deferred ownership release; duplicates possible; child loss can still acknowledge by default; worker-loss setting and transport matter.

<a id="q-108"></a>7. **What happens after Redis visibility timeout?**

→ <a id="ans-q-108"></a>Unacknowledged message can redeliver while original runs; long timeout delays real crash recovery; bounded stages and version-correct configuration.

<a id="q-109"></a>8. **How should Celery retry work?**

→ <a id="ans-q-109"></a>Classify transient errors; bounded attempts and total age; backoff/jitter; I/O timeouts; poison quarantine; ordinary failure is not automatic broker retry.

<a id="q-110"></a>9. **How do you close the database-to-broker gap?**

→ <a id="ans-q-110"></a>Transactional outbox; relay can republish after ambiguous success; durable business key; atomically deduplicate database-local effects.

<a id="q-111"></a>10. **How do you scale and schedule Celery safely?**

→ <a id="ans-q-111"></a>Separate queues/capacity; prefetch and pool behavior; provider/DB limits; single coordinated beat; UTC and nonoverlap; priority does not preempt running work.

<a id="q-113"></a>12. **What happens if a Celery LLM task takes 4 minutes on a Redis broker whose `visibility_timeout` is 3 minutes while the message is still unacknowledged?** 60-MIN CORE

→ <a id="ans-q-113"></a>Because the message remains unacknowledged (e.g., with `acks_late=True`) past the Redis `visibility_timeout`, the broker can redeliver a duplicate message to a second worker while the first is still executing—risking duplicate execution, duplicate LLM billing, and duplicate business side effects unless guarded by a DB lease or idempotency check.

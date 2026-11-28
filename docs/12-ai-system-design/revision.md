## System Design and Deployment — 42 Revision Questions

<a id="q-252"></a>1. **Where do you start a GenAI system design?**

→ <a id="ans-q-252"></a>Users/actions, data access, peak load, freshness, latency, availability, cost; explicit assumptions before components.

<a id="q-253"></a>2. **How do you estimate in-flight requests?**

→ <a id="ans-q-253"></a>Stable arrival rate × mean system time; Little's Law; not p95 multiplication or a safe capacity guarantee.

<a id="q-254"></a>3. **Why do extra API replicas fail to fix model throttling?**

→ <a id="ans-q-254"></a>Shared RPM/TPM capacity; per-replica limits multiply demand; coordinate admission.

<a id="q-255"></a>4. **What belongs in a production RAG service?**

→ <a id="ans-q-255"></a>Authorized retrieval, versioned evidence, bounded context, model call, validated citations, ingestion, quality evaluation.

<a id="q-256"></a>5. **Why separate ingestion from query serving?**

→ <a id="ans-q-256"></a>Long CPU/OCR/embedding work; durable recovery; independent scaling; preserve interactive quota and pools.

<a id="q-257"></a>6. **When is PostgreSQL plus pgvector enough?**

→ <a id="ans-q-257"></a>Measured corpus/query/filter needs fit; relational consistency and fewer systems; benchmark recall and latency before splitting.

<a id="q-258"></a>7. **How do you publish a replacement document safely?**

→ <a id="ans-q-258"></a>Candidate version, stable chunk IDs, completed validation, active-version cutover, old-version retention/cleanup.

<a id="q-259"></a>8. **What makes an enterprise assistant different?**

→ <a id="ans-q-259"></a>Source identity, ACL freshness, incremental connectors, revocations, audit, lineage, secure citations.

<a id="q-260"></a>9. **What belongs in a safe answer-cache key?**

→ <a id="ans-q-260"></a>Tenant/access scope, query, corpus version, prompt/model configuration; expiry and revocation policy.

<a id="q-261"></a>10. **How do you recover a crashed agent step?**

→ <a id="ans-q-261"></a>Durable checkpoint, stable action ID, reconcile unknown external result, idempotent effect, bounded resume.

<a id="q-262"></a>11. **Why is checkpointing not exactly-once execution?**

→ <a id="ans-q-262"></a>Database and remote effect are separate transactions; crash between effect and result persistence creates ambiguity.

<a id="q-263"></a>12. **Where must tenant isolation be enforced?**

→ <a id="ans-q-263"></a>API identity, SQL, search, object references, caches, queues, tools, logs and billing.

<a id="q-264"></a>13. **How do you prevent a noisy tenant?**

→ <a id="ans-q-264"></a>Tenant request/token/concurrency/spend limits; fair queues; separate batch and interactive budgets.

<a id="q-265"></a>14. **How do deadlines differ from individual timeouts?**

→ <a id="ans-q-265"></a>End-to-end remaining budget; connect/read/pool limits; retries cannot exceed overall deadline.

<a id="q-266"></a>15. **When do retries worsen an outage?** 60-MIN CORE

→ <a id="ans-q-266"></a>Dependency saturation, nested retry multiplication across SDK/orchestrator/worker layers, missing jitter, and unknown write outcomes; prevent retry storms with shared Redis token-bucket admission control (RPM + TPM), single-layer jittered backoff, and pre-first-token failover.

<a id="q-267"></a>16. **What is a circuit breaker for?**

→ <a id="ans-q-267"></a>Fail fast during sustained dependency failure; closed/open/half-open; scope by actual failure boundary.

<a id="q-268"></a>17. **Can a partial stream be retried transparently?**

→ <a id="ans-q-268"></a>Emitted text cannot be recalled; duplication/contradiction risk; explicit terminal state and deliberate client recovery.

<a id="q-269"></a>18. **How do you size ingestion workers?**

→ <a id="ans-q-269"></a>Arrival rate × mean processing time, per-stage bottlenecks, variance/headroom, model quota, queue age.

<a id="q-282"></a>31. **Why must GenAI observability alert separately on TTFT (Time-To-First-Token) and TPOT (Time-Per-Output-Token)?**

→ <a id="ans-q-282"></a>High TTFT points to retrieval, reranker, or prefill queue saturation; high TPOT points to GPU decode memory-bandwidth saturation or oversized batch sizes.

<a id="q-283"></a>32. **What are the core OpenTelemetry (`gen_ai.*`) semantic attributes to record on every LLM span?**

→ <a id="ans-q-283"></a>`gen_ai.system`, `gen_ai.request.model`, `gen_ai.response.model`, `gen_ai.usage.input_tokens`, `gen_ai.usage.output_tokens`, `gen_ai.response.finish_reasons`, plus `tenant_id`, `prompt_version`, and `ttft_ms`.

<a id="q-284"></a>33. **How do you size concurrent connection capacity for a streaming LLM service using Little's Law?**

→ <a id="ans-q-284"></a>L = λ × W: multiply peak arrival RPS (λ) by average full stream duration *W* = TTFT + (*T*<sub>out</sub> / TPS<sub>decode</sub>); size connection pools, worker semaphores, and file descriptors for at least 1.5 × L.

<a id="q-285"></a>34. **How do you architect Azure OpenAI PTU (Provisioned Throughput) with PAYG spillover?**

→ <a id="ans-q-285"></a>Place Azure API Management (APIM) or a custom LLM Gateway in front of the PTU deployment as Priority 1; on HTTP 429 or elevated latency, fail over pre-first-token requests to a Pay-As-You-Go deployment.

<a id="q-286"></a>35. **Why is automatic mid-stream failover to a backup LLM unsafe once SSE tokens have been sent to the user?**

→ <a id="ans-q-286"></a>Switching models mid-sentence produces incoherent stitched text or broken JSON; only fail over transparently before token 1 is emitted, or send an explicit `stream_interrupted` SSE event with resume state.

<a id="q-287"></a>36. **How do you prevent a single tenant's bulk document upload from starving interactive chat users?**

→ <a id="ans-q-287"></a>Separate interactive and batch queues, use separate TPM pools/deployments, and enforce per-tenant weighted fair queuing and token-bucket rate limits at ingress.

<a id="q-288"></a>37. **How do you design zero-downtime document re-indexing when a 300-page policy PDF is updated?**

→ <a id="ans-q-288"></a>Ingest and embed the new chunks under `doc_version = v+1` in staging while queries continue reading `active_version = v`; atomically flip the document's `active_version` pointer once all `v+1` chunks commit, then garbage-collect `v`.

<a id="q-289"></a>38. **How do you cut embedding costs by 90%+ when large documents receive minor edits?**

→ <a id="ans-q-289"></a>Compute `sha256(normalized_chunk_text)` for each chunk and look up existing vectors in a content-addressed embedding cache `(embedding_model_id, chunk_sha256)` so only modified paragraphs hit the Embedding API.

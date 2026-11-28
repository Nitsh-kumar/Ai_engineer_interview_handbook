---
title: "Interview walkthrough and incident drill"
original_id: "10.9"
part: "12-ai-system-design"
priority: P0
status: todo
last_verified: ""
tags: []
---

# Interview walkthrough and incident drill

The shared controls in §10.2 apply to all six architectures. Make their concrete placement explicit when explaining any one design:

| Architecture | Retry, timeout and breaker boundary | Quality, security and cost evidence |
| --- | --- | --- |
| RAG service | Bound retrieval/reranker/model calls within answer deadline; breaker per failing dependency; ingestion retries outside interactive path | Recall and grounded citations; tenant/ACL filters before context; tokens and latency per successful answer |
| Enterprise assistant | Connector fetch deadlines/backoff; isolate one failing repository; reconcile stalled source cursors | Permission-revocation tests and source freshness; prompt-injection resistance; scan/OCR/reembedding cost and answer delay |
| Agentic workflow | Tool-specific deadlines; bounded step retries; breaker per tool; reconcile unknown writes | End-to-end task completion and action correctness; scoped tools/approval; steps/tokens/cost and approval versus execution latency |
| Multi-tenant application | Tenant-aware admission plus dependency breakers; retries consume the originating tenant's budget | Cross-tenant leakage tests; scoped storage/search/caches; per-tenant spend and p95 latency under noisy-neighbor load |
| High-volume LLM API | Shared RPM/TPM admission; short bounded waits; no transparent replay of emitted streams | Output-contract regression tests; authenticated quotas and approved routing; cost per successful request, TTFT and total latency |
| Ingestion pipeline | Stage deadlines; retry transient batch failures; quarantine poison files; breaker for sustained embedding failure | Extraction coverage and retrieval regression; file sandboxing/ACL/tombstones; cost per document and time-to-searchable |

Use this sequence in a 35–45 minute design discussion: clarify requirements; calculate peak demand; draw one happy-path request; add persistent state; add ingestion or long-running work; discuss the highest-risk failure; explain scaling limits; finish with quality, security and cost evidence. Do not spend the whole interview enumerating cloud products.

For an incident, first identify the user-visible symptom and contain the unsafe behavior. Compare current traces with a healthy interval. Separate queue waiting, pool waiting, retrieval, model admission and generation. Check deployment/configuration changes and data freshness. Form one hypothesis, select a discriminating metric or trace, then change one control. After recovery, replay affected durable jobs safely and add a regression test or alert that would have caught the failure.

Example: “Answers got slower after the last release.” A longer prompt may have increased token demand, triggered throttles, caused SDK retries and filled API connection slots. Evidence would include token growth, 429s, retry spans and pool wait. Merely increasing API replicas can intensify the same bottleneck. A concrete mitigation is reverting the prompt, reducing admission, or disabling an optional model stage while preserving authorization and answer-grounding requirements.

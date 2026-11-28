---
title: "Production Inference Basics"
original_id: "6.14"
part: "08-llmops-and-safety"
priority: unset
status: todo
last_verified: ""
tags: []
---

# Production Inference Basics

## Interview question

“Latency and 429 errors increase after adding API replicas. What do you investigate?”

## Key takeaway

Measure the full request path and manage the actual constrained resource. API replicas, model capacity, and provider quota are separate scaling dimensions.

🧩 Understand it

## Concept

Inference performance is a queueing and capacity problem as well as a model problem. Distinguish how quickly work begins, how quickly tokens arrive, and how many requests the system completes while meeting its latency objective.

## How it works

**Time to first token (TTFT)** measures delay until the first generated token, with the measurement boundary stated. Client-observed TTFT can include network, application, retrieval, provider queueing, and prompt processing. **Generation latency** covers token production; **tokens per second** depends on whether measured per stream or across the deployment. **End-to-end latency** includes every stage until a usable result is delivered. For structured output, the first token may not be actionable until the complete object is validated.

Streaming improves perceived responsiveness by delivering incremental output. It does not necessarily reduce total compute or time to completion. Handle disconnects and cancellation, distinguish partial from final results, and avoid treating an unfinished tool argument object as executable. Connect streaming delivery and cancellation to [Part 2 — Backend](../02-backend-fastapi/README.md).

Batching processes several sequences together to improve resource utilization. Dynamic batching groups arrivals over a scheduling window. Continuous batching can insert new sequences as others finish during generation; implementations and scheduling policies differ. Longer batching waits may improve throughput while worsening individual latency. Managed providers control their own internal scheduling; an application's asynchronous fan-out is not the same as GPU batching.

Concurrency is the number of requests in progress, not completed requests per second. Under a stable workload, Little's Law gives average in-flight work approximately equal to arrival rate multiplied by average time in system. This is a sizing relationship, not a guarantee under overload. If arrivals exceed sustainable completions, queues and latency grow.

Provider quotas commonly include requests per minute and tokens per minute, with scope and accounting rules dependent on provider, deployment, region, and offering. Token admission may use estimates or reservations rather than only final billed usage. Inspect the actual deployment's documentation, responses, and metrics; do not infer available quota solely from yesterday's token bill.

## Example

Suppose a deployment permits an illustrative 120,000 tokens/minute and 600 requests/minute. A representative request consumes 3,000 total tokens. A rough token-based bound is 40 requests/minute before headroom, while the request-count limit is much higher. Real enforcement may reserve tokens differently, so load-test and observe actual rate-limit behavior.

Scaling FastAPI from 5 to 30 replicas does not increase the external model deployment's quota. It may create six times as many simultaneous callers and more 429 responses. Use a shared limiter at the scope of the constrained deployment, with per-tenant fairness and bounded queues. Local per-process limits alone multiply when replicas scale.

Admission control asks whether a request can reasonably complete within its deadline and capacity budget before accepting costly work. Interactive requests may receive a clear retry response when saturated. Offline jobs can enter a durable queue with an explicit completion expectation. Bound queue depth or age; an infinite queue merely hides overload until deadlines expire.

Retry transient failures selectively, with exponential backoff, jitter, server guidance where available, a maximum attempt budget, and one overall deadline. Do not retry invalid requests as if they were transient. Avoid nested retries in HTTP clients, SDKs, workers, and agent loops that multiply attempts. A timed-out generation may already have incurred cost; a timed-out tool mutation may already have executed, requiring idempotency and reconciliation.

Fallback requires a tested equivalent contract. On overload, a validated alternate deployment may serve a degraded answer or a queued workflow. Switching to an untested model that ignores required schema or residency constraints is not resilience. Keep the fallback's evidence, output validation, and policy checks equivalent.

🗣️ Say it: your ~60-second answer

## Strong answer

“I check the model deployment's request and token limits, provider latency, and shared in-flight demand. More API replicas can increase callers without adding model capacity. I measure queue time, TTFT, generation time, output length, and retries separately. I apply shared rate limiting and admission control, bound retries, and consider verified quota increases, provisioned capacity, or a tested fallback.”

⚠️ Defend it: what breaks and what it costs

## Failure modes

Unbounded concurrency causes overload. Unbounded queues turn rejection into timeouts. Retry storms consume capacity needed by fresh requests. Long outputs hold slots longer. A fallback can violate a hidden requirement. An apparently healthy API CPU graph says little about a saturated external dependency.

## Trade-offs

Larger batches favor throughput but may hurt interactive latency. Lower concurrency can improve tail latency while leaving some capacity unused. Reserved capacity can improve predictability but introduces commitments and sizing work. Queueing suits asynchronous workloads better than short-deadline interactive calls. See [Part 10 — AI System Design](../12-ai-system-design/README.md) for backpressure, dependency isolation, and capacity planning.

🧪 Self-test: answer these aloud before moving on

## Follow-up questions

- How do RPM and TPM differ?
- Why can higher concurrency reduce useful throughput?
- When should a request queue rather than fail quickly?
- Does streaming solve a slow-generation problem?

**🚧 Interview depth ends here.** You are done with this topic when you can answer the ❓ question above *aloud in about 60 seconds*: key takeaway + one example + one failure mode. Rate yourself on the recall card. Saw an unfamiliar term? Click the dotted term for a one-line definition, or press P to park it. Don't open a new tab.

## Sources and verification limits for 6.9–6.14

Official documentation checked on 2026-10-15. The examples, thresholds, budgets, and workload counts above are illustrative engineering designs, not measured provider benchmarks. No claim is made about the user's project implementation.

- [OpenAI prompt engineering](https://developers.openai.com/api/docs/guides/prompt-engineering): message construction and explicit task/context design.
- [OpenAI structured outputs](https://developers.openai.com/api/docs/guides/structured-outputs): schema-oriented response and function-call interfaces; verify model and API support.
- [OpenAI model optimization](https://developers.openai.com/api/docs/guides/model-optimization): evaluation, prompting, and training as an iterative workflow.
- [OpenAI prompt caching](https://developers.openai.com/api/docs/guides/prompt-caching): supported caching behavior; eligibility and retention are provider-specific.
- [OpenAI latency optimization](https://developers.openai.com/api/docs/guides/latency-optimization): latency must be considered across the request pipeline.
- [OWASP prompt injection prevention](https://cheatsheetseries.owasp.org/cheatsheets/LLM_Prompt_Injection_Prevention_Cheat_Sheet.html): direct/indirect injection and layered defenses.
- [Azure OpenAI quotas and limits](https://learn.microsoft.com/en-us/azure/foundry/openai/quotas-limits) and [quota management](https://learn.microsoft.com/en-us/azure/foundry/openai/how-to/quota): deployment capacity and scoped limits.
- [vLLM documentation](https://docs.vllm.ai/): inference serving and continuous batching.

Exact prices, model rankings, guaranteed throughput, cache durations, regional availability, schema support matrices, and quota values are deliberately not hardcoded. Verify them for the selected deployment before implementation. A provider's privacy and residency suitability requires checking that deployment's current contractual and technical configuration; this chapter does not establish compliance.

<a id="llm-versions"></a>

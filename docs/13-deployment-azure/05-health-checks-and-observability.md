---
title: "Health checks and observability"
original_id: "11.5"
part: "13-deployment-azure"
priority: P0
status: todo
last_verified: ""
tags: []
---

# Health checks and observability

```python
# OpenTelemetry (OTel) GenAI Span Instrumentation for Streaming LLM Calls
import time
from opentelemetry import trace

tracer = trace.get_tracer("ai.platform.gateway")

async def traced_stream_completion(llm_client, model: str, messages: list[dict], tenant_id: str):
    with tracer.start_as_current_span("gen_ai.chat") as span:
        span.set_attribute("gen_ai.system", "azure_openai")
        span.set_attribute("gen_ai.request.model", model)
        span.set_attribute("app.tenant_id", tenant_id)
        t0 = time.perf_counter()
        first_token_time = None
        output_tokens = 0

        async for chunk in llm_client.stream(model=model, messages=messages):
            if first_token_time is None and chunk.delta_text:
                first_token_time = time.perf_counter()
                span.set_attribute("gen_ai.latency.ttft_ms", round((first_token_time - t0) * 1000, 2))
            if chunk.delta_text:
                output_tokens += 1
                yield chunk.delta_text

        total_ms = (time.perf_counter() - t0) * 1000
        span.set_attribute("gen_ai.usage.output_tokens", output_tokens)
        span.set_attribute("gen_ai.latency.total_ms", round(total_ms, 2))
```

## Interview question

“Should liveness fail when PostgreSQL is unavailable?”

## Key takeaway

Use probes to make lifecycle decisions and telemetry to explain behavior. Add evaluation because infrastructure health is not answer correctness.

🧩 Understand it

## Concept

Health checks control process lifecycle and traffic routing. Observability explains what users experience and why. Neither alone proves the application produces correct AI answers.

## How it works

**Liveness** asks whether the process is alive enough that restarting it is useful. **Readiness** asks whether this instance should receive traffic. **Startup** allows slow initialization before other probes take effect where the platform supports it. Configure thresholds and grace periods for actual startup behavior.

Keep liveness local and cheap. Putting an external model call in liveness can restart every replica during a model outage, adding cold starts without fixing the dependency. Readiness may depend on essential local initialization and selected critical dependencies, but avoid withdrawing the entire fleet for a shared transient failure when controlled application errors are more appropriate. A dependency health dashboard and a traffic-routing probe serve different purposes.

Use structured logs for events, metrics for trends and traces for per-request paths. Application Insights integrates application telemetry with Azure Monitor; Azure Monitor's OpenTelemetry tooling can collect traces and related telemetry for supported languages. Propagate correlation context into queued jobs. Keep trace sampling deliberate: high-volume systems cannot retain everything indefinitely, while rare failures need enough detail for diagnosis.

Track HTTP errors, p50/p95/p99 latency, active requests, pool wait, queue age, task attempts, retrieval latency, model time-to-first-token, total generation time, token usage and spend. Add quality measures: retrieval misses, unsupported claims, citation validity, permission failures and user feedback. Alert on actionable symptoms and sustained deviations rather than every individual transient exception.

## Example

An API remains live during model throttling and returns controlled overload responses. Readiness stays true if the instance itself can serve and the policy is to expose that failure through the application. An operator sees quota-wait and 429 metrics rise while CPU stays normal. They reduce admission or increase approved capacity instead of restarting replicas.

🗣️ Say it: your ~60-second answer

## Strong answer

“Usually not just because an external dependency is down. Restarting every API process does not recover PostgreSQL and can add connection pressure. Liveness should detect a process that needs restart. I would decide readiness based on what the API can still serve and use dependency metrics and controlled errors for the database outage.”

⚠️ Defend it: what breaks and what it costs

## Failure modes

Expensive probes overload dependencies. An overly strict probe creates a restart loop. Raw prompts in logs expose sensitive data. Unbounded metric labels create high telemetry volume. Trace IDs stop at the broker boundary. A healthy HTTP dashboard hides deteriorating retrieval quality or permission freshness.

## Trade-offs

Detailed telemetry improves diagnosis and increases retention cost and privacy requirements. Frequent probes detect failure faster but risk noisy transitions. Sampling lowers costs but may miss rare events unless errors and important workflow transitions are preserved deliberately.

🧪 Self-test: answer these aloud before moving on

## Follow-up questions

How do you trace an API request into Celery? What do you sample? Which metrics detect stale ingestion? How would you distinguish slow generation from slow admission?

**🚧 Interview depth ends here.** You are done with this topic when you can answer the ❓ question above *aloud in about 60 seconds*: key takeaway + one example + one failure mode. Rate yourself on the recall card. Saw an unfamiliar term? Click the dotted term for a one-line definition, or press P to park it. Don't open a new tab.

**🔬 Visual cheat sheet (optional): diagram, traps and production rules**

VISUAL CHEAT SHEET**OpenTelemetry (OTel) GenAI Distributed Tracing & Decoupled SLOs**

**💡 Mental Model:** Traditional APM metrics (HTTP 200 OK + average latency) are blind to GenAI failures because a request can return `200 OK` while hallucinating, burning 40,000 tokens in a retry loop, or taking 14 seconds due to a slow reranker. Instrument every request as a hierarchical **OpenTelemetry Trace Tree** using the `gen_ai.*` semantic conventions and alert separately on **TTFT** (prefill/retrieval bottleneck) vs. **TPOT** (decode saturation).

![OpenTelemetry GenAI Trace Tree](../../assets/diagrams/13-deployment-azure-health-checks-and-observability-1.svg)

Figure 11.1 — OpenTelemetry GenAI trace tree showing parent-child span hierarchy and standardized `gen_ai.*` attributes.

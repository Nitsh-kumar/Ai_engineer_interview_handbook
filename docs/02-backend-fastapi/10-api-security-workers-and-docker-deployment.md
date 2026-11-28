---
title: "API security, workers and Docker deployment"
original_id: "2.10"
part: "02-backend-fastapi"
priority: P0
status: todo
last_verified: ""
tags: []
---

# API security, workers and Docker deployment

## Interview question

Why can adding API workers make a system fail faster?

## Key takeaway

Scale the whole capacity budget, not just process count. Keep shared state external and verify the deployment command against pinned versions.

🧩 Understand it

## Concept

A production API needs both application security and deployment capacity. Worker processes isolate interpreters and use cores. Containers package runtime dependencies but do not automatically provide orchestration, durability or secure configuration.

## How it works

A load balancer distributes requests to replicas; each replica may run one or more Uvicorn workers. Workers have independent Python memory, caches, connection pools and startup resources. Uvicorn can manage multiple workers itself. Gunicorn is a process manager with worker choices; when using Uvicorn integration, the older `uvicorn.workers` module is deprecated in favor of the separate `uvicorn-worker` package. Check installed versions before copying launch commands. A single process per container is a common orchestration pattern, not a universal rule.

## Example

```dockerfile
FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
RUN useradd --create-home appuser
COPY --chown=appuser:appuser app/ ./app/
USER appuser
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

Pin dependencies and production base images through your release policy. Supply secrets through the runtime secret mechanism, not a committed file or image layer. The service must shut down gracefully and expose readiness and liveness checks; see Part 11 for deployment choices.

🗣️ Say it: your ~60-second answer

## Strong answer

Each worker creates its own pools and memory footprint. Increasing workers can exceed database connections, provider rate limits or RAM, even if API CPU was available. I would size workers together with dependency capacity, measure queueing and tail latency, and use shared limits where necessary. I would also keep durable state outside worker memory so requests can move between replicas.

⚠️ Defend it: what breaks and what it costs

## Failure modes

Trusting arbitrary proxy headers spoofs client identity or scheme. User-supplied URLs access internal metadata endpoints; DNS and redirect behavior must be considered in SSRF defense. Missing object-level authorization exposes another tenant's files. Unbounded body size exhausts resources. A root container with unnecessary capabilities increases impact. Memory-only sessions vanish or differ across workers. A liveness check that depends on a failing database causes restart loops.

## Trade-offs

More workers improve capacity only within memory and dependency budgets. A slim image reduces footprint but may need native parser libraries. Security controls should match real boundaries: input size, authentication, authorization, network access, secrets and audit events.

🧪 Self-test: answer these aloud before moving on

## Follow-up questions

What happens to in-flight requests during shutdown? Why avoid development reload in production? How do forwarded headers affect security? What is SSRF in a document-fetch endpoint?

**🚧 Interview depth ends here.** You are done with this topic when you can answer the ❓ question above *aloud in about 60 seconds*: key takeaway + one example + one failure mode. Rate yourself on the recall card. Saw an unfamiliar term? Click the dotted term for a one-line definition, or press P to park it. Don't open a new tab.

<a id="backend-orm"></a>

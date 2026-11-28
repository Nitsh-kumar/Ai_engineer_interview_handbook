## System Design and Deployment — 42 Revision Questions

<a id="q-270"></a>19. **What should a container retain locally?**

→ <a id="ans-q-270"></a>Disposable temporary data only; durable files/state external; bounded memory; cleanup and shutdown handling.

<a id="q-271"></a>20. **What makes a FastAPI container unreachable?**

→ <a id="ans-q-271"></a>Startup/import failure, localhost binding, wrong ingress port, readiness, networking, missing configuration.

<a id="q-272"></a>21. **Why use managed identity and Key Vault?**

→ <a id="ans-q-272"></a>Scoped workload tokens where supported; controlled remaining secrets; audit, rotation; no keys in code/images/logs.

<a id="q-273"></a>22. **What should CI/CD promote?**

→ <a id="ans-q-273"></a>Same immutable tested image; compatible migrations; versioned prompts/models/indexes; staged/canary verification and rollback criteria.

<a id="q-274"></a>23. **How do readiness and liveness differ?**

→ <a id="ans-q-274"></a>Route traffic versus restart process; startup grace; avoid dependency-driven restart storms.

<a id="q-275"></a>24. **When choose App Service or Container Apps?**

→ <a id="ans-q-275"></a>Conventional managed web hosting versus independently scaled container services/workers/jobs; verify runtime/network/cold-start needs.

<a id="q-276"></a>25. **When choose AKS or Functions?**

→ <a id="ans-q-276"></a>Kubernetes control/platform ownership versus event-triggered handlers; hosting-plan duration and concurrency constraints.

<a id="q-277"></a>26. **What limits horizontal scaling?**

→ <a id="ans-q-277"></a>Database pools, model quotas, shared state, downstream throughput, startup delay and connection draining.

<a id="q-278"></a>27. **Why can Service Bus deliver a job again?**

→ <a id="ans-q-278"></a>Lock expiry, worker failure or completion failure after success; durable idempotency and reconciliation.

<a id="q-279"></a>28. **What is the Azure Redis naming/retirement issue?**

→ <a id="ans-q-279"></a>Existing Azure Cache for Redis has announced retirement; evaluate Azure Managed Redis; verify current tier dates and compatibility.

<a id="q-280"></a>29. **What should AI observability measure?**

→ <a id="ans-q-280"></a>Stage traces, pool/queue wait, model TTFT/total time, 429s, retries, tokens/cost, retrieval/citation/permission quality.

<a id="q-281"></a>30. **What should you verify about a Foundry/Azure OpenAI deployment?**

→ <a id="ans-q-281"></a>Actual model/version, endpoint/client surface, region/deployment type, RPM/TPM, approved data handling, evaluated fallback behavior.

<a id="q-290"></a>39. **Why is Kubernetes CPU-based Horizontal Pod Autoscaling (HPA) ineffective for FastAPI LLM gateways?**

→ <a id="ans-q-290"></a>Async LLM proxy pods spend 98% of their time awaiting network I/O (~5% CPU) even when saturated with 500 open streams; scale on KEDA active concurrent requests or queue depth instead.

<a id="q-291"></a>40. **How do you prevent rolling Kubernetes/ACA deployments from dropping active 30-second SSE streams?**

→ <a id="ans-q-291"></a>Set `terminationGracePeriodSeconds` (e.g., 60s) longer than max stream duration, fail readiness probes immediately on `SIGTERM` so load balancers stop sending new requests, and drain in-flight streams before process exit.

<a id="q-292"></a>41. **How do you eliminate static API keys across an Azure GenAI deployment?**

→ <a id="ans-q-292"></a>Assign a User-Assigned Managed Identity to Container Apps/AKS pods, grant least-privilege RBAC roles (`Cognitive Services OpenAI User`, `Search Index Data Reader`, `Key Vault Secrets User`), and authenticate via `DefaultAzureCredential`.

<a id="q-293"></a>42. **What is your 4-step production runbook when RAG latency suddenly spikes from 1.2s to 9s?** 60-MIN CORE

→ <a id="ans-q-293"></a>(1) Check OTel waterfall spans to isolate Retrieval vs. Reranker vs. LLM TTFT, (2) Check provider 429 retry loops and PTU saturation, (3) Trip circuit breaker on Reranker or fail over LLM to secondary region/PAYG, (4) Enable stricter token budgets and cache TTLs while investigating root cause.

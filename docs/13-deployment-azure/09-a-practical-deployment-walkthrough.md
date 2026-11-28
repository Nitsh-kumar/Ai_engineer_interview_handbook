---
title: "A practical deployment walkthrough"
original_id: "11.9"
part: "13-deployment-azure"
priority: unset
status: todo
last_verified: ""
tags: []
---

# A practical deployment walkthrough

Start with a local container whose startup, readiness and shutdown work. Provision distinct application resources through reviewed infrastructure configuration. Create workload identities and least-privilege access. Put authoritative metadata in managed PostgreSQL and files in Blob Storage. Select App Service or Container Apps according to execution needs, then deploy API and worker commands independently. Configure a model deployment, explicit quotas and bounded concurrency. If using Celery, select a verified broker/transport; if using Service Bus consumers, design lock renewal and settlement explicitly.

Build and promote a versioned image through CI/CD. Run compatible migrations once. Test one upload through publication and one authenticated query through citations. Restart a worker during ingestion and verify safe replay. Test a dependency timeout, rate-limit response, restricted document and deleted document. Configure alerts for queue age, model throttles, API tail latency and ingestion failures. Document backup/restore, rollback and who owns the response.

Only then broaden scaling. Load test the real request mix, including long prompts, slow streams and large files. Increase replicas while observing connection counts and model admission. If scale does not improve throughput, identify the saturated dependency instead of adding more application compute. Keep a measured capacity note with limits and the conditions under which they were tested.

# Part 11 — Deployment and Azure

## About this part

This chapter explains how to operate the designs in Part 10 on Azure. Product names, plans, quotas, regional availability and retirement dates are time-sensitive. Naming and retirement notes below were checked against official documentation on 15 October 2026. Examples are preparation material, not claims about your deployment history.

## Topics

- [Docker and containerizing FastAPI](01-docker-and-containerizing-fastapi.md) — Build reproducible images and keep runtime state external. The server port, identity, configuration and shutdown path are part of deployment correctness. 🧩 Understand it
- [Configuration, secrets and identity](02-configuration-secrets-and-identity.md) — Treat configuration, identity and authorization separately. Avoid long-lived secrets when a scoped workload identity can do the job. 🧩 Understand it
- [CI/CD and safe releases](03-ci-cd-and-safe-releases.md) — Promote a known artifact and deploy compatible changes. AI configuration and searchable data versions deserve the same release discipline as code. 🧩 Understand it
- [Scaling, load balancing and Kubernetes basics](04-scaling-load-balancing-and-kubernetes-basics.md) — Scale the bottleneck and preserve downstream limits. Horizontal scaling is safe only when state and shared-resource capacity are accounted for. 🧩 Understand it
- [Health checks and observability](05-health-checks-and-observability.md) — Use probes to make lifecycle decisions and telemetry to explain behavior. Add evaluation because infrastructure health is not answer correctness. 🧩 Understand it
- [Choosing Azure compute](06-choosing-azure-compute.md) — Choose by execution shape and team capability. App Service, Container Apps, AKS and Functions solve overlapping but different operating problems. 🧩 Understand it
- [Azure data and messaging services](07-azure-data-and-messaging-services.md) — Use PostgreSQL for authoritative application state, object storage for files, messaging for durable handoff and Redis for explicitly defined cache/coordination roles. Verify Redis migration and broker compatibility details. 🧩 Understand it
- [Model services, Azure OpenAI and Microsoft Foundry](08-model-services-azure-openai-and-microsoft-foundry.md) — Model deployment is a capacity and behavior contract. Version it, limit it and evaluate it like a critical external dependency. 🧩 Understand it
- [A practical deployment walkthrough](09-a-practical-deployment-walkthrough.md)

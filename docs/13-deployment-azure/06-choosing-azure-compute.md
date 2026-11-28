---
title: "Choosing Azure compute"
original_id: "11.6"
part: "13-deployment-azure"
priority: unset
status: todo
last_verified: ""
tags: []
---

# Choosing Azure compute

## Interview question

“When would you choose Functions instead of Container Apps?”

## Key takeaway

Choose by execution shape and team capability. App Service, Container Apps, AKS and Functions solve overlapping but different operating problems.

🧩 Understand it

## Concept

Choose the simplest compute platform that meets the workload's execution, scaling, networking and operational needs. The following are practical selection heuristics, not universal capability boundaries.

## How it works

| Service | Good starting use | Why choose it | Questions before choosing |
| --- | --- | --- | --- |
| Azure App Service | Conventional web/API application | Managed web hosting and deployment workflow | Is its app/plan scaling and runtime model suitable? How will independent workers run? |
| Azure Container Apps | Containerized API, workers, event-driven services or jobs | Managed container operation, revisions and scaling without operating a Kubernetes cluster | What are cold-start, ingress, networking and workload-profile needs? |
| Azure Kubernetes Service (AKS) | Workloads needing Kubernetes API/control or an established Kubernetes platform | Scheduling and platform customization | Who owns upgrades, policies, networking, capacity and incidents? |
| Azure Functions | Trigger-driven event handlers and bounded integrations | Bindings and event-oriented execution/scaling | What does the chosen hosting plan permit for duration, networking, concurrency and cold starts? |

App Service fits a straightforward FastAPI API when its hosting behavior fits the product. Container Apps is a strong candidate when the API and containerized workers scale independently. Container Apps Jobs fit finite executions; continuously consuming workers are a different execution shape. AKS is useful when you need its control and have operating capacity. Functions can respond to storage/queue events, but “serverless” does not mean unlimited duration or instantaneous startup. Hosting-plan details must be checked rather than quoting one timeout for every Functions deployment.

Load balancing, authentication integration and networking differ by service and plan. Confirm actual support for streaming, private access, deployment slots/revisions, minimum replicas and required dependencies. The Azure service decision should follow the lifecycle of the workload, not the programming language alone.

## Example

For a small RAG service: a FastAPI container on Container Apps, separately scaled ingestion workers, managed PostgreSQL, object storage and a model endpoint may suffice. If the organization already has an App Service API platform, use it unless separate container worker requirements create a clear gap. Do not move to AKS merely to claim a more advanced architecture.

🗣️ Say it: your ~60-second answer

## Strong answer

“For a small event-triggered handler, Functions can reduce integration work through its trigger model. For an existing containerized service or a continuously running worker with custom dependencies, I would evaluate Container Apps. I would check duration, concurrency, networking and cold-start requirements against the specific plans before deciding.”

⚠️ Defend it: what breaks and what it costs

## Failure modes

Choosing a plan without checking its runtime constraints breaks long jobs. Scaling to zero violates a strict first-request objective. An API and worker in one scaling unit compete for resources. AKS adopted without ownership accumulates operational risk. Assuming every Azure region offers the same features causes deployment surprises.

## Trade-offs

Managed platforms trade control for reduced operating work. Always-on capacity trades idle cost for predictable response. A platform already supported by your team can be more valuable than a theoretically ideal unfamiliar service.

🧪 Self-test: answer these aloud before moving on

## Follow-up questions

What if OCR runs for 20 minutes? What if your organization mandates Kubernetes? What if the API must never scale to zero? Can API and workers use different compute choices?

**🚧 Interview depth ends here.** You are done with this topic when you can answer the ❓ question above *aloud in about 60 seconds*: key takeaway + one example + one failure mode. Rate yourself on the recall card. Saw an unfamiliar term? Click the dotted term for a one-line definition, or press P to park it. Don't open a new tab.

**🔬 Visual cheat sheet (optional): diagram, traps and production rules**

VISUAL CHEAT SHEET**Azure GenAI Production Reference Topology — ACA/AKS, APIM, Service Bus & Foundry**

**💡 Mental Model:** When asked how you deploy a production AI system on Azure, present this clean 4-tier topology:

1. **Edge & AI Gateway Tier:** **Azure Front Door + WAF** → **Azure API Management (APIM)** enforcing JWT validation, per-tenant token-rate policies (`azure-openai-token-limit`), and automatic spillover from **PTU (Provisioned Throughput)** to **PAYG** deployments.
2. **Compute Tier:** **Azure Container Apps (ACA)** with KEDA HTTP/Queue autoscaling (`minReplicas >= 2` for zero cold-start on API) or **AKS** when custom GPU node pools / service meshes are required.
3. **Async & State Tier:** **Azure Service Bus** (durable queues with lock renewal + DLQ) + **Azure Database for PostgreSQL Flexible Server** + **Azure Managed Redis**.
4. **AI & Security Tier:** **Microsoft Foundry / Azure OpenAI** + **Azure AI Search** (hybrid vector + BM25 + semantic ranker) + **Key Vault** accessed exclusively via **Managed Identity (`DefaultAzureCredential`)** over Private Endpoints.

![Azure GenAI Production Reference Architecture](../../assets/diagrams/13-deployment-azure-choosing-azure-compute-1.svg)

Figure 11.2 — Azure GenAI reference architecture using APIM for token governance/PTU-spillover, Container Apps for KEDA autoscaling, and Managed Identity across all data/model planes.

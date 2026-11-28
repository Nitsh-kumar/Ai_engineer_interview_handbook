---
title: "Scaling, load balancing and Kubernetes basics"
original_id: "11.4"
part: "13-deployment-azure"
priority: P0
status: todo
last_verified: ""
tags: []
---

# Scaling, load balancing and Kubernetes basics

## Interview question

“Would you use AKS for a two-service AI application?”

## Key takeaway

Scale the bottleneck and preserve downstream limits. Horizontal scaling is safe only when state and shared-resource capacity are accounted for.

🧩 Understand it

## Concept

Horizontal scaling adds replicas. Load balancing distributes requests across healthy replicas. Kubernetes schedules and maintains containerized workloads; it does not remove the need to understand application bottlenecks.

## How it works

Keep API replicas stateless with shared durable stores. A load balancer or ingress routes connections; a long-lived SSE/WebSocket connection remains attached to a serving instance for that connection's life. Store resumable state outside process memory when reconnects must survive replacement. Configure proxy streaming/timeouts and graceful draining.

In Kubernetes, a Pod is the scheduling unit; a Deployment maintains replicas and rollout state. A Service gives stable discovery/routing to selected Pods. An Ingress or gateway handles incoming HTTP routing according to the installed implementation. ConfigMaps hold non-secret configuration; Secrets require correct access controls and storage configuration, not an assumption that the name alone guarantees security. PersistentVolumes support persistent storage when needed, but managed databases are often a simpler starting point for application teams.

Resource requests guide scheduling; limits constrain resource use. Insufficient CPU can slow execution; excessive memory use can cause termination. Autoscaling can use CPU or external/custom signals. For an I/O-heavy API, active requests and wait time may be more useful than CPU alone. Workers often need queue age and backlog measurements. Cap maximum replicas according to database connections and provider capacity.

If each of 10 replicas has a database pool of 10 connections, the application can consume 100 connections before overflow and other processes. Scaling to 30 replicas changes that to 300. The database has not automatically gained capacity. See Connection Pooling in Part 3.

## Example

Run API replicas separately from CPU-heavy OCR workers. Autoscale API replicas on tested request capacity and workers on queue delay. Keep an upper bound on embedding concurrency because the provider's quota is shared. A tenfold queue backlog should not trigger tenfold worker growth when the embedding service is already saturated.

🗣️ Say it: your ~60-second answer

## Strong answer

“I would first check whether we need Kubernetes APIs or platform features. For an API and workers, Container Apps may provide sufficient container hosting and scaling with less operational work. AKS makes sense if the organization already operates it well or the workload needs its control. I would not choose it only because traffic might grow.”

⚠️ Defend it: what breaks and what it costs

## Failure modes

Scaling based only on CPU misses dependency waits. Too many replicas exhaust database pools or model quota. Readiness misconfiguration sends traffic to starting instances. Autoscaling from zero adds cold-start delay. An application storing sessions in memory loses them on replacement. One enormous task prevents timely worker draining.

## Trade-offs

Minimum replicas improve responsiveness at idle cost. More replicas improve resilience but increase connection and coordination overhead. Kubernetes offers flexibility and a larger operating surface. Managed container platforms reduce that burden with less low-level control.

🧪 Self-test: answer these aloud before moving on

## Follow-up questions

What is the difference between a Pod and a Deployment? What limits autoscaling? How do you avoid losing a streamed answer during rollout? Does adding replicas improve provider quota?

**🚧 Interview depth ends here.** You are done with this topic when you can answer the ❓ question above *aloud in about 60 seconds*: key takeaway + one example + one failure mode. Rate yourself on the recall card. Saw an unfamiliar term? Click the dotted term for a one-line definition, or press P to park it. Don't open a new tab.

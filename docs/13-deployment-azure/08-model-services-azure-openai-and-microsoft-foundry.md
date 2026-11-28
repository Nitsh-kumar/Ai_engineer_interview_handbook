---
title: "Model services, Azure OpenAI and Microsoft Foundry"
original_id: "11.8"
part: "13-deployment-azure"
priority: unset
status: todo
last_verified: ""
tags: []
---

# Model services, Azure OpenAI and Microsoft Foundry

## Interview question

“You doubled API replicas but Azure model throttling increased. Why?”

## Key takeaway

Model deployment is a capacity and behavior contract. Version it, limit it and evaluate it like a critical external dependency.

🧩 Understand it

## Concept

Azure model services supply inference capacity; the application still owns request control, user authorization, evaluation and failure recovery. Older learning material uses Azure AI Studio or Azure AI Foundry. Current official documentation uses **Microsoft Foundry**, including Azure OpenAI in Foundry Models.

## How it works

Treat a model deployment as a configured dependency with a particular model/version, capability set, region/deployment type and quota allocation. A deployment name is not necessarily the public model identifier. Keep endpoint, deployment and supported API/client configuration explicit. Different Foundry resource generations and SDK surfaces exist; choose one supported combination rather than mixing sample code from unrelated documentation versions.

Check tokens/minute, requests/minute and any model/deployment-specific concurrency limits. Quota is not a promise that every burst will be accepted. Rate enforcement and estimated request demand may differ from actual billed token counts. Reserve output responsibly and test the request mix. Handle 429s with bounded backoff and admission control. Keep interactive generation and batch embeddings from contending blindly.

Use managed identity/Entra access when supported, secure endpoints and approved data handling. Review region/deployment-type data processing requirements; do not assume every deployment is geographically constrained in the same way. Never send retrieved text to a fallback provider or region unless that route is approved for the data.

Record model and prompt version with evaluations. Test a model update on actual tasks, including structured outputs, citation behavior, refusal and tool calls. The platform does not automatically know whether a generated answer is appropriate for your application. Use Application Insights/traces for performance and a separate quality dataset for correctness.

## Example

A simple route uses one small model for classification and an approved stronger model for difficult grounded answers. A routing change should be evaluated for accuracy, latency and total cost. If classification makes every request pay for an extra model call while almost none are routed differently, it may add complexity without useful savings.

🗣️ Say it: your ~60-second answer

## Strong answer

“The replicas share deployment capacity. Each may have its own local concurrency limit, so scaling multiplied downstream demand. I would check the deployment's actual request and token quotas, coordinate admission across replicas and reduce unnecessary tokens or calls. More compute does not automatically increase model capacity.”

⚠️ Defend it: what breaks and what it costs

## Failure modes

An unsupported API parameter fails after deployment. A model version change alters tool output or quality. High output reservations reduce useful admission. A fallback violates data-location policy. SDK retries obscure the original throttle. A leaked model key enables expensive unauthorized use. Shared quotas make ingestion interfere with users.

## Trade-offs

A managed model endpoint avoids self-hosting work but adds provider constraints and network latency. Multiple deployments can improve isolation or approved failover while increasing configuration and evaluation work. A larger model may improve some tasks, but cost and latency must be evaluated against the actual quality gain.

🧪 Self-test: answer these aloud before moving on

## Follow-up questions

What is the difference between model and deployment name? How do you validate a model upgrade? What can a fallback change? Why might a large output limit cause earlier throttling?

**🚧 Interview depth ends here.** You are done with this topic when you can answer the ❓ question above *aloud in about 60 seconds*: key takeaway + one example + one failure mode. Rate yourself on the recall card. Saw an unfamiliar term? Click the dotted term for a one-line definition, or press P to park it. Don't open a new tab.

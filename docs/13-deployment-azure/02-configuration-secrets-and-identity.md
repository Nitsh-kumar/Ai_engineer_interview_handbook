---
title: "Configuration, secrets and identity"
original_id: "11.2"
part: "13-deployment-azure"
priority: P0
status: todo
last_verified: ""
tags: []
---

# Configuration, secrets and identity

## Interview question

“Why use Key Vault if environment variables already exist?”

## Key takeaway

Treat configuration, identity and authorization separately. Avoid long-lived secrets when a scoped workload identity can do the job.

🧩 Understand it

## Concept

Configuration changes application behavior by environment. Secrets are sensitive configuration requiring stricter access, audit and rotation. Azure managed identity lets a workload obtain service tokens without embedding a long-lived client secret.

## How it works

Read typed configuration at startup and validate required fields. Separate environments with distinct resources or strong access boundaries; a development workload should not obtain production credentials. Non-secret values include log level, queue names, feature flags and model deployment names. Passwords, API keys and signing material belong in an appropriate secret store.

Key Vault stores secrets, keys and certificates with controlled access. Prefer managed identity and Microsoft Entra authorization where the target service supports them. Grant the workload only the resource-level operations it needs. A workload identity proves who the process is; application authorization still decides what the end user may do. Network restrictions and private access can reduce exposure but do not replace identity checks.

Cache retrieved secrets/tokens according to their lifecycle rather than fetching them for every request. Plan rotation: a secret reference or cached value may not refresh instantly, and clients/pools may retain old credentials. Log configuration versions and resource identifiers, not secret values. CI/CD should use federated or short-lived credentials where supported rather than a permanently stored owner-level key.

## Example

An ingestion worker's identity can read its assigned storage container and send/read its queue, while the API identity can create job records and accept uploads. The model client obtains a token for the model service if that authentication path is supported. Neither identity needs permission to change Azure role assignments.

🗣️ Say it: your ~60-second answer

## Strong answer

“Environment variables are a configuration delivery method. Key Vault provides controlled secret storage, access auditing and rotation support. I would prefer managed identity for supported Azure services and use Key Vault for remaining secrets. I would also keep secrets out of the image, repository and logs.”

⚠️ Defend it: what breaks and what it costs

## Failure modes

Overbroad roles turn one compromised worker into a wider incident. Missing role assignment or incorrect token audience causes authorization failures. Logging full settings exposes secrets. Fetching secrets synchronously on every request adds latency and an unnecessary failure dependency. Rotation without client refresh can break a healthy application.

## Trade-offs

Managed identities reduce credential handling but require platform-specific access configuration. Startup secret loading simplifies requests but needs a refresh strategy. Private networking improves control while increasing DNS, routing and troubleshooting complexity.

🧪 Self-test: answer these aloud before moving on

## Follow-up questions

What happens during rotation? How does local development authenticate? What if Key Vault is temporarily unavailable? Which identity belongs to the user versus the service?

**🚧 Interview depth ends here.** You are done with this topic when you can answer the ❓ question above *aloud in about 60 seconds*: key takeaway + one example + one failure mode. Rate yourself on the recall card. Saw an unfamiliar term? Click the dotted term for a one-line definition, or press P to park it. Don't open a new tab.

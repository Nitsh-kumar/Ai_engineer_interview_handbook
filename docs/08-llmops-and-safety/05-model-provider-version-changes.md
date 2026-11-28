---
title: "Model Provider Version Changes"
original_id: "6.18"
part: "08-llmops-and-safety"
priority: P2
status: todo
last_verified: ""
tags: []
---

# Model Provider Version Changes

## Interview question

“Is pinning the model enough to protect production from provider changes?”

## Key takeaway

Treat a provider model change as a dependency migration with behavior tests and a retirement plan.

🧩 Understand it

## Concept

A provider alias is a convenient name that may point to a changing model. A pinned snapshot identifies a more specific model version where supported. A deployment is an operational resource whose model and upgrade policy must also be inspected. None of these means the provider promises indefinite availability or identical output on every call.

## How it works

Provider documentation distinguishes API compatibility, model availability and model behavior. An API can accept the same JSON request while the chosen model responds differently. OpenAI’s API overview recommends pinned model versions and application evaluations because prompting behavior can differ across snapshots. Its deprecation page separately publishes removals and replacements. Check the actual API/model contract rather than infer stability from a familiar model family name. [Official API overview](https://developers.openai.com/api/reference/overview/) · [Deprecations](https://developers.openai.com/api/docs/deprecations).

For Azure-hosted deployments, inspect the concrete model version, deployment type, region and configured upgrade policy in the current management API or portal. Upgrade and retirement behavior depends on the offering and deployment configuration; a stable deployment name is not proof of a fixed model. Microsoft’s migration and lifecycle documentation describes available paths and policy-dependent retirement behavior. Do not copy an upgrade setting from another deployment type without checking applicability. [Migration guide](https://learn.microsoft.com/en-us/azure/foundry/foundry-models/concepts/model-migration) · [Lifecycle policy](https://learn.microsoft.com/en-us/azure/foundry/openai/concepts/model-retirements).

Maintain an inventory with owner, environment, model/deployment version, region, upgrade policy, notification channel, tested replacement and retirement action. Read provider notices and validate control-plane configuration periodically. Plan replacement before retirement; pinning buys change control, not permanent exemption from retirement. Emergency changes may require a faster path than the normal release calendar.

A migration checklist should inspect input and output token limits separately, context accounting, tokenizer effects, supported roles and parameters, tool/schema support, refusal and finish signals, usage reporting, latency, throughput, quotas, regional availability, privacy terms and price. Re-evaluate prompts and validators against the candidate. A longer nominal context window does not guarantee better long-document answers. A lower per-token price does not guarantee a lower request cost if output length or retry rates increase.

## Example

An application sends an unchanged schema to a replacement model. JSON remains valid, but the replacement chooses a different enum for ambiguous inputs. HTTP and schema success remain stable while task accuracy declines. A migration gate therefore needs labeled ambiguous cases and business-rule checks, not merely a successful test request. Conversely, a new model might improve accuracy while breaking a parameter accepted by the old deployment; integration tests must cover that contract too.

🗣️ Say it: your ~60-second answer

## Strong answer

“Pinning reduces one source of unexpected behavior where the provider supports it, but I would also record the deployment configuration, monitor retirement notices and evaluate replacements. API compatibility does not prove task equivalence, and snapshots can eventually retire. I would test task quality, schemas, limits, tools, privacy, cost and performance, then deploy a separate candidate where possible and canary it with a validated fallback.”

⚠️ Defend it: what breaks and what it costs

## Failure modes

Assuming “latest” is immutable causes unreviewed upgrades. Assuming a pinned model cannot retire causes outages. Reusing a deployment name obscures migration history. Treating the SDK version as the model version confuses separate dependencies. Testing only one region misses availability or quota differences. Copying pricing or context figures into long-lived code comments creates stale assumptions.

## Trade-offs

Aliases reduce management effort and may receive improvements, but weaken release control. Explicit versions improve attribution but require migration ownership. Parallel deployments improve comparison and rollback but can require additional quota and spend. Provider abstraction reduces coupling, yet cannot erase semantic differences in tools, safety behavior or output limits. See [AI System Design](../12-ai-system-design/README.md) and [Deployment / Azure](../13-deployment-azure/README.md).

🧪 Self-test: answer these aloud before moving on

## Follow-up questions

- What is the difference between an API version and a model version?
- How do you discover that an alias changed?
- What happens if rollback targets a retired snapshot?
- How would you compare migration cost honestly?

**🚧 Interview depth ends here.** You are done with this topic when you can answer the ❓ question above *aloud in about 60 seconds*: key takeaway + one example + one failure mode. Rate yourself on the recall card. Saw an unfamiliar term? Click the dotted term for a one-line definition, or press P to park it. Don't open a new tab.

<a id="llm-failures"></a>

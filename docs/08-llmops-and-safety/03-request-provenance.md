---
title: "Request Provenance"
original_id: "6.16"
part: "08-llmops-and-safety"
priority: unset
status: todo
last_verified: ""
tags: []
---

# Request Provenance

## Interview question

“How would you log an LLM request so you can investigate it without leaking customer data?”

## Key takeaway

Capture enough lineage to distinguish causes. Capture sensitive contents only with a clear need and boundary.

🧩 Understand it

## Concept

Provenance connects one user-visible result to the release, evidence, tools and execution conditions that produced it. It supports investigation and comparison. It does not guarantee that a hosted probabilistic model will emit identical text during replay.

## How it works

Assign a request ID at ingress and use a trace for nested model, retrieval and tool calls. Capture structured metadata at each stage. Separate operational metadata from sensitive content; full prompt logging should be an intentional, access-controlled decision with a retention policy.

An illustrative record follows. Use UTC timestamps; store a provider request identifier when available so a provider can investigate its own side. A returned model identifier may help resolve an alias, but do not assume every provider returns the exact underlying snapshot.

```json
{
  "request_id": "req-example-739",
  "timestamp": "2026-10-15T08:30:00Z",
  "release_version": "support-r17",
  "application_version": "a8c21f",
  "prompt_version": "answer-v6",
  "system_prompt_version": "policy-v3",
  "model_provider": "provider-example",
  "model_deployment": "support-primary",
  "model_version_requested": "provider-version-A",
  "model_version_reported": "provider-version-A",
  "model_parameters": {"temperature": 0, "max_output_tokens": 600},
  "embedding_version": "encoder-v2",
  "parser_version": "parse-v3",
  "chunking_version": "chunk-v4",
  "retrieval_config_version": "hybrid-v4",
  "reranker_version": "rank-v2",
  "index_version": "kb-build-42b",
  "corpus_version": "kb-snapshot-42",
  "tool_versions": {"ticket_lookup": "v5"},
  "policy_version": "policy-config-7",
  "evaluation_release": "eval-set-9",
  "provider_request_id": "provider-example-id",
  "status": "completed",
  "finish_reason": "stop",
  "input_tokens": 1400,
  "output_tokens": 180,
  "duration_ms": 2100
}
```

Production records can also capture selected document/chunk IDs and immutable source versions, retrieval scores, filter configuration references, tool call IDs, attempt numbers, timeouts, validation outcomes, refusal indicators and routing decisions. Scores are diagnostic signals, not universal measures of relevance across different retrievers. Retain the order of retrieved evidence because order can affect generation.

For tools, record proposed action, authorization outcome and execution result separately. A model proposing an action does not establish that it executed. For side effects, store an idempotency or operation identifier in the application’s action ledger, with suitable access controls. Model traces are insufficient as the authoritative financial or workflow audit log. Follow the boundaries in [Agents](../10-agents/README.md), [MCP](../11-mcp/README.md), and [AI System Design](../12-ai-system-design/README.md).

Content hashes can detect whether retained artifacts differ, but a hash cannot reconstruct missing content. Simple hashes of predictable sensitive values may also leak information through guessing. Use references to protected stores and suitable keyed fingerprints where needed. Even document IDs and tenant identifiers can reveal sensitive relationships; minimize and restrict metadata too.

## Example

A user reports a wrong entitlement answer. The trace shows the correct policy document was retrieved but an older revision was selected. Other requests on the same model and prompt are healthy. Investigation focuses on ingestion watermarks, source version selection and filters rather than rewriting the system prompt. If the trace contained only final text and model name, those causes would be difficult to separate.

🗣️ Say it: your ~60-second answer

## Strong answer

“I would log request and trace IDs, UTC times, the immutable release, resolved model/deployment, parameters, stage timings, usage, status, validation and safe references to retrieved evidence and tool operations. I would avoid storing raw prompts and documents by default. Any sampled content would have redaction, restricted access, retention and an explicit purpose. Provenance supports investigation; it cannot guarantee byte-identical hosted-model replay.”

⚠️ Defend it: what breaks and what it costs

## Failure modes

Logging only successful calls hides retries and overload. Logging only the requested alias hides provider changes. Unbounded tool-output capture leaks secrets. A shared trace without tenant isolation leaks business data. Retaining full documents indefinitely creates a second uncontrolled data store. Traces that omit evidence order cannot explain some prompt sensitivity.

## Trade-offs

More detailed traces improve debugging but increase cost and privacy exposure. Sample successful requests while retaining essential metadata and appropriate failure diagnostics. Sampling must not remove required security/action audit events. Restricted content replay environments reduce exposure but require separate operational work. See [Deployment / Azure](../13-deployment-azure/README.md) for deployment and observability context.

🧪 Self-test: answer these aloud before moving on

## Follow-up questions

- How do you investigate a request after its source document is deleted?
- Is a document hash sufficient for replay?
- How do you separate a proposed tool call from an executed action?
- What can you learn from provider request IDs?

**🚧 Interview depth ends here.** You are done with this topic when you can answer the ❓ question above *aloud in about 60 seconds*: key takeaway + one example + one failure mode. Rate yourself on the recall card. Saw an unfamiliar term? Click the dotted term for a one-line definition, or press P to park it. Don't open a new tab.

<a id="llm-release"></a>

---
title: "GenAI Version Management"
original_id: "6.15"
part: "08-llmops-and-safety"
priority: unset
status: todo
last_verified: ""
tags: []
---

# GenAI Version Management

## Interview question

“What would you version in a RAG application besides its prompt and model?”

## Key takeaway

Version the whole decision pipeline. A model version alone does not describe an AI release.

🧩 Understand it

## Concept

A production AI feature is a pipeline of independently changing components. The model is only one dependency. A release is an immutable description of the compatible versions that ran together. Without that description, “the same prompt gave a worse answer” is an observation with many possible causes.

Versioning means identifying behavior-affecting artifacts, retaining their definitions, and recording the selected versions per request. A timestamp or a mutable label such as `production` is insufficient: it says when or where something ran, but may not identify what ran.

## How it works

Use one release manifest that refers to immutable artifacts. Treat mutable pointers as routing controls, resolved once when a request starts. The following is a practical minimum, not a requirement to purchase a registry platform.

| Component | What the version identifies | Why it matters |
| --- | --- | --- |
| Application | Git commit/container digest and dependency lock | Changes orchestration, validation, defaults and serialization |
| Prompt | Task template and examples | Changes task interpretation and output behavior |
| System prompt | Stable application instructions | Changes scope, refusal and tool-use policy |
| Model | Provider, model family and explicit version where exposed | Changes capabilities, tokenizer, limits and behavior |
| Deployment | Endpoint/resource, region, deployment identifier and upgrade policy | A deployment name can remain stable while its model changes |
| Inference configuration | Temperature, sampling controls, output cap, reasoning settings where supported | Changes output distribution, latency and budget |
| Embedding model | Exact model/version, dimensionality and preprocessing | Defines the vector space used by retrieval |
| Parser | Document extraction and normalization implementation | A parser update can lose tables or reorder content |
| Chunking | Boundaries, overlap, size rules and metadata propagation | Changes what evidence can be retrieved |
| Retrieval | Filters, candidate counts, hybrid weights and query transformation | Changes which evidence reaches generation |
| Reranker | Model/version and configuration | Changes evidence ordering and selection |
| Vector index | Concrete index build, schema and search parameters | Identifies the searchable vector snapshot and behavior |
| Corpus | Source snapshot plus ingestion watermark | Separates a model regression from changed business facts |
| Tool schema | Names, argument schemas and result schemas | Changes the contract presented to the model |
| MCP tools | Server implementation/configuration and tool definition versions | Protocol compatibility does not guarantee identical tool behavior |
| Evaluation data | Frozen test set, rubric and evaluator configuration | Makes release comparisons meaningful |
| Policy configuration | Authorization rules, filters and approval requirements | Changes allowable actions and returned content |

An embedding upgrade illustrates compatibility. New vectors may have the same dimension as old vectors and still occupy a different semantic space. Do not assume dimension equality makes them interchangeable. Build a new index from the retained corpus using the new model and preprocessing. Query it with the corresponding query encoder. Evaluate retrieval and downstream answers before switching the index pointer. Keep the former encoder/index pair together for rollback. See [RAG](../09-rag/README.md).

Other dependencies are less obvious. Changing the tool schema may require a prompt update and adapter support. Changing the parser may require re-ingestion, because rerunning generation cannot recover text that never entered the index. Updating the evaluation set changes the measurement instrument: keep a stable comparison set and report new coverage separately. An application release that changes authorization filters must be evaluated for isolation as well as answer quality.

Resolve one release for the entire request or agent run, including retries and queued work when feasible. If every stage reads a mutable “latest” value independently, a single run can mix an old prompt with a new schema or a new query encoder with an old index. Record any deliberate transition rather than silently mixing versions. See [Agents](../10-agents/README.md) and [MCP](../11-mcp/README.md).

## Example

An illustrative support release `support-r17` pins application `a8c21f`, prompt `answer-v6`, system prompt `policy-v3`, model deployment `support-primary`, resolved model version `provider-version-A`, retrieval `hybrid-v4`, corpus `kb-snapshot-42`, index `kb-build-42b`, and tools `support-tools-v5`. The next release changes only reranking. This lets the team attribute quality differences to that change, assuming traffic and evaluation conditions are comparable. These names are examples, not real provider model identifiers.

🗣️ Say it: your ~60-second answer

## Strong answer

“I would capture the complete behavior-affecting release: application and dependencies, system/task templates, inference settings, parser and chunking, corpus snapshot, embedding model, concrete index, retrieval and reranker settings, tools, policy rules, and evaluation set. I would put compatible versions in one immutable manifest and record that release on each request. For an embedding change, I would rebuild and evaluate a matching index rather than mix vector spaces.”

⚠️ Defend it: what breaks and what it costs

## Failure modes

Mutable deployment names hide upgrades. An index alias hides a rebuild. A changed grading model makes a release appear better without better user outcomes. A tool server changes behavior without changing its advertised schema. A prompt is copied manually into production and no longer matches Git. Each breaks attribution even if the application still returns HTTP 200.

## Trade-offs

Versioning every incidental runtime detail creates noise. Start with inputs that can alter task behavior, security, cost or reproducibility. Immutable corpus/index snapshots consume storage; use retention tied to rollback and investigation needs. Replaying an old release may be impossible after provider retirement or legal deletion. Record those limits rather than promising exact reproduction.

🧪 Self-test: answer these aloud before moving on

## Follow-up questions

- How do you roll back after documents have changed?
- Can two embedding models share an index if their dimensions match?
- Which changes require re-ingestion rather than a prompt release?
- How do background jobs retain their intended release?

**🚧 Interview depth ends here.** You are done with this topic when you can answer the ❓ question above *aloud in about 60 seconds*: key takeaway + one example + one failure mode. Rate yourself on the recall card. Saw an unfamiliar term? Click the dotted term for a one-line definition, or press P to park it. Don't open a new tab.

<a id="llm-provenance"></a>

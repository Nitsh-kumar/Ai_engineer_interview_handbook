---
title: "Consolidated LLM Failure Modes"
original_id: "6.19"
part: "08-llmops-and-safety"
priority: unset
status: todo
last_verified: ""
tags: []
---

# Consolidated LLM Failure Modes

## Interview question

“How do you debug a wrong answer without immediately changing the prompt?”

## Key takeaway

Detect failure at its layer, then choose the smallest effective mitigation and measure its cost.

🧩 Understand it

## Concept

A fluent answer can fail the task. Separate semantic failures, evidence failures, contract failures and capacity failures so the remedy targets the actual layer. The following table is an operational diagnosis guide, not a guarantee that a mitigation eliminates failure.

## How it works

Start from a trace and classify the failed stage. Test the smallest useful hypothesis: Was evidence available? Was it retrieved? Was it authorized? Did generation use it correctly? Did a tool execute? Did output validation pass? Did the request exceed a budget or deadline? Preserve failure examples in the regression set.

| Failure | Typical cause | Detection | Mitigation | Trade-off |
| --- | --- | --- | --- | --- |
| Hallucination | Plausible generation without adequate supporting evidence | Check factual claims against retained sources; human or calibrated grounding review | Retrieve relevant evidence, require traceable citations, abstain or ask when evidence is absent | Retrieval/review adds latency and still needs evidence-quality checks |
| Incorrect reasoning | Model applies wrong steps despite having facts | Executable checks, counterexamples, task-specific tests and expert review | Decompose the task; use calculators, SQL or verified code for exact operations; route harder cases | More calls/tools add cost and additional failure points |
| Prompt sensitivity | Wording, examples or evidence order changes interpretation | Paraphrase and evidence-order perturbation tests | Clear contracts, representative examples and robust evaluation | More test coverage and prompt maintenance |
| Nondeterminism | Sampling and runtime/model variation | Repeat cases and measure failure distribution, not one sample | Reduce sampling variance where supported; validate outcomes and tolerate equivalent correct forms | Less variation can reduce creativity; repeatability remains imperfect |
| Context loss | Truncation, missing history or weak use of long context | Inspect assembled token budget, retained history and evidence positions | Reserve output space, retrieve selectively and summarize with provenance | Summaries can omit critical details; retrieval can miss evidence |
| Stale knowledge | Model training knowledge or source corpus is outdated | Check source timestamps/version and compare authoritative current records | Retrieve current sources, refresh ingestion and expose effective dates | Freshness requires ingestion cost and explicit stale-data handling |
| Contradictory context | Sources conflict by time, authority or applicability | Detect inconsistent facts; inspect revisions and source scope | Prefer explicit authority/version rules; disclose unresolved conflict or ask | More abstention and domain-specific policy work |
| Tool hallucination | Model invents tool names, arguments or claimed results | Validate proposed tool against allowlist/schema; match claimed action to execution ledger | Dispatch only registered tools, validate arguments and require real results before claiming completion | Strict checks reject some recoverable proposals; repair adds latency |
| Malformed structured output | Unsupported schema, truncation, refusal or contract misunderstanding | Parse, validate schema, inspect finish/refusal status and business invariants | Supported constrained output mode, simpler schema, output budget and bounded repair | Syntax constraints do not establish factual or semantic correctness |
| Refusal when answer is available | Overbroad safety prompt, ambiguous task or misclassification | Evaluate benign edge cases; inspect available evidence and refusal signals | Clarify task/scope, improve examples, route legitimate cases for review | Relaxing refusal rules can increase unsafe compliance if done carelessly |
| Failure to refuse with insufficient evidence | Pressure to always answer; absent uncertainty criteria | Unanswerable evaluation cases and unsupported-claim checks | Explicit evidence threshold, missing-data state and application validation | Higher abstention can reduce apparent completion rate |
| Latency spikes | Queueing, long prefill/output, slow tools or provider overload | Stage spans, queue depth, TTFT and p95/p99 completion latency | Bound context/output, limit concurrency, set deadlines, stream and route selectively | Admission control rejects or delays work; fallbacks can reduce quality |
| Rate-limit failure | Shared RPM/TPM quota exhausted; retry amplification | Provider status/headers, usage and retry-attempt metrics | Shared rate budget, bounded exponential backoff with jitter, admission control and eligible fallback | Queueing increases waiting; extra app replicas do not raise external quota |
| Token-limit failure | Input plus reserved output exceed supported limits, or output cap truncates result | Target-tokenizer budget, API error and finish status | Reduce/select context, split work, reserve output and validate completeness | Splitting loses global context and adds orchestration cost |

For injection and hostile retrieved/tool text, use the boundaries in [Agents](../10-agents/README.md) and [MCP](../11-mcp/README.md): prompts help clarify intent, but authorization and action restrictions must be enforced by application code. For evidence failures use [RAG](../09-rag/README.md); for capacity failures use [AI System Design](../12-ai-system-design/README.md).

## Example

A JSON answer contains a correct-looking account balance. Parsing succeeds, but no balance lookup appears in the trace. This is a tool-result and evidence failure, not a formatting failure. Enforce the required read operation and validate that the answer refers to its authorized result. Merely demanding “valid JSON” cannot fix the missing source.

🗣️ Say it: your ~60-second answer

## Strong answer

“I would identify whether it is an evidence, reasoning, tool, validation or serving failure. I would inspect the request release, context budget, selected documents and tool execution trace, then reproduce the relevant case with components held fixed. The correction belongs at the failed layer: stale ingestion, retrieval, authorization, exact computation, schema validation or capacity control may need changes. I would add the case to regression evaluation and measure both improvement and new failures.”

⚠️ Defend it: what breaks and what it costs

## Failure modes

Choosing a stronger model before checking missing evidence wastes cost. Retrying semantic errors repeats bad assumptions. Retrying every 429 without a shared budget amplifies overload. Lowering temperature does not create missing facts. Broad prompt changes can fix one sample while degrading other cohorts. A dashboard showing only HTTP success misses nearly all semantic failures.

## Trade-offs

Combine strict deterministic checks for enforceable contracts with probabilistic quality measurement. A single binary “AI success” metric hides useful distinctions. Fine-grained monitoring costs more, but stage-level failure rates and a small curated regression suite often provide more value than collecting every possible score.

🧪 Self-test: answer these aloud before moving on

## Follow-up questions

- Can a valid JSON response still hallucinate?
- How do you test unanswerable questions?
- When does retrying make a failure worse?
- Why can streaming improve perceived latency without improving total completion time?

**🚧 Interview depth ends here.** You are done with this topic when you can answer the ❓ question above *aloud in about 60 seconds*: key takeaway + one example + one failure mode. Rate yourself on the recall card. Saw an unfamiliar term? Click the dotted term for a one-line definition, or press P to park it. Don't open a new tab.

## Sources and verification notes

- [OpenAI API overview](https://developers.openai.com/api/reference/overview/): snapshot behavior, model variation and pinned versions; checked 2026-10-15.
- [OpenAI deprecations](https://developers.openai.com/api/docs/deprecations): model/API retirement notices; checked 2026-10-15. No retirement dates are copied into this chapter.
- [Microsoft Foundry model migration](https://learn.microsoft.com/en-us/azure/foundry/foundry-models/concepts/model-migration): migration approaches and deployment-policy considerations; checked 2026-10-15.
- [Microsoft Foundry lifecycle policy](https://learn.microsoft.com/en-us/azure/foundry/openai/concepts/model-retirements): lifecycle and retirement behavior; checked 2026-10-15. Actual settings must be checked for the selected offering and deployment type.
- Release manifests, diagnostic tables, rollout gates and example fields are engineering guidance derived from the described dependency boundaries; they are illustrative application design, not claims that a provider automatically supplies these controls.

<a id="llm-drill"></a>

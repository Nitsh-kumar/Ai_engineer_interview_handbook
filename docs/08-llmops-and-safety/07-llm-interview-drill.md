---
title: "LLM Interview Drill"
original_id: "6.20"
part: "08-llmops-and-safety"
priority: unset
status: todo
last_verified: ""
tags: []
---

# LLM Interview Drill

## 1. What happens after I send a prompt to an LLM?

**Question:** What happens after I send a prompt to an LLM?

**Strong answer:** The service assembles messages and tool definitions, tokenizes them, checks budgets and performs a prompt-processing pass through the model. The final position produces next-token logits. A decoding rule selects a token; generation appends it and repeats until a stop condition or limit. Serving may reuse cached keys and values. The application still has to validate output and authorize actions.

**Likely follow-up questions:** Where do prefill and decode differ? What does streaming expose?

## 2. What is a token, and why is it not a word?

**Question:** What is a token, and why is it not a word?

**Strong answer:** A token is an element of a model tokenizer vocabulary, represented by an ID. Subword schemes split or combine character sequences according to the vocabulary and encoding rules. One word can require several tokens, while whitespace or punctuation can form part of tokens. Different tokenizers produce different counts, especially for code, numbers and multilingual text.

**Likely follow-up questions:** How would you count tokens for a budget? Why can IDs tokenize badly?

## 3. How do internal token embeddings differ from RAG embeddings?

**Question:** How do internal token embeddings differ from RAG embeddings?

**Strong answer:** Internal embeddings map token IDs to vectors used inside a language model, with positional information added or incorporated through the architecture. A retrieval encoder produces a representation intended for comparing queries and documents. Their purposes, training and interfaces differ. I would not take an arbitrary internal token vector and assume it is a compatible document-search embedding.

**Likely follow-up questions:** Can two retrieval models share a vector index? What does dimension mean?

## 4. Walk through a transformer block.

**Question:** Walk through a transformer block.

**Strong answer:** In a typical decoder block, normalization, causal self-attention and a feed-forward network transform token representations, with residual paths around the main sublayers. Attention lets a position combine information from permitted positions; the feed-forward network transforms each position. Repeating blocks builds contextual representations. Exact normalization order and architectural details vary by model, so I would identify the architecture before claiming one universal order.

**Likely follow-up questions:** What does the residual path do? Why have a feed-forward network?

## 5. Explain self-attention.

**Question:** Explain self-attention.

**Strong answer:** Self-attention produces queries, keys and values from representations in the same sequence. For a given position, query-key similarity scores determine how much weight to assign to each permitted value. Scaled scores pass through softmax, and the weighted values form the attention output. A causal mask prevents a decoder position attending to future tokens.

**Likely follow-up questions:** Why scale dot products? What is multi-head attention?

## 6. What are Query, Key and Value?

**Question:** What are Query, Key and Value?

**Strong answer:** They are learned projections of token representations. A query represents what a position is matching, keys provide features for matching, and values carry the information mixed into the output. The lookup analogy is useful but approximate: these are differentiable vector computations, not a dictionary containing stored facts. Different attention heads can learn different relationships.

**Likely follow-up questions:** Are Q/K/V stored facts? How does the KV cache relate?

## 7. Why do transformers need positional information?

**Question:** Why do transformers need positional information?

**Strong answer:** Attention similarity by itself does not establish word order. Position information lets the model distinguish sequences such as “dog bites man” and “man bites dog.” Architectures can use learned positional embeddings or relative/rotary approaches that incorporate position into attention. Practical consequences include position sensitivity and limits on reliable extrapolation beyond the lengths used and supported by the model.

**Likely follow-up questions:** What is rotary position encoding conceptually? Does a bigger window ensure quality?

## 8. Why are generative LLMs often decoder-only?

**Question:** Why are generative LLMs often decoder-only?

**Strong answer:** A decoder-only model is trained to predict the next token using preceding tokens under a causal mask. This aligns naturally with extending prompts and conversations autoregressively. Encoder models instead commonly build representations using bidirectional input context, and encoder-decoder models separate input encoding from output generation. Decoder-only is common for general generation, but it is not the only useful architecture.

**Likely follow-up questions:** Can a decoder see future generated tokens? How does training parallelize?

## 9. What exactly does temperature change?

**Question:** What exactly does temperature change?

**Strong answer:** Temperature rescales logits before sampling, commonly by dividing logits by a positive temperature. Lower values concentrate probability on higher-scoring tokens; higher values flatten the distribution. It changes the selection distribution, not the truth of the underlying candidates. Supported ranges and whether the parameter exists vary by model. Near-zero or greedy selection can still confidently choose a wrong token.

**Likely follow-up questions:** How is this different from top-p? Does zero ensure determinism?

## 10. How do top-k and top-p differ?

**Question:** How do top-k and top-p differ?

**Strong answer:** Top-k retains a fixed number of highest-probability candidates before renormalization. Top-p retains a probability-mass-based candidate set, whose size changes with the distribution. Both restrict sampling choices rather than add knowledge or verify facts. I would start from provider defaults and change one relevant setting against evaluation cases instead of tuning several knobs without a hypothesis.

**Likely follow-up questions:** Can either remove the correct token? How does temperature interact?

## 11. Why does temperature zero still hallucinate?

**Question:** Why does temperature zero still hallucinate?

**Strong answer:** Selecting the highest-scoring token does not establish factual truth. If evidence is missing or the model assigns a wrong continuation the highest score, greedy decoding selects it consistently. Runtime and provider details may also prevent byte-identical repeatability. To reduce unsupported answers I would improve evidence, define missing-data behavior and validate important claims, rather than use temperature as a correctness control.

**Likely follow-up questions:** How would you test repeatability? What can grounding verify?

## 12. What is the context window?

**Question:** What is the context window?

**Strong answer:** It is the model-supported token capacity relevant to a request, subject to separate input/output and provider-specific accounting rules. Instructions, conversation, schemas, retrieved evidence and tool outputs all consume input space, and generation needs an output allowance. I would budget the assembled request with the target tokenizer and reserve output capacity rather than count only the user message.

**Likely follow-up questions:** What happens on truncation? Do reasoning tokens affect limits?

## 13. Why is a larger context window not automatically better?

**Question:** Why is a larger context window not automatically better?

**Strong answer:** More capacity can include more evidence but also irrelevant or conflicting material. Models may not reliably use every position in a long input, and long inputs increase processing and memory requirements. I would select relevant evidence, preserve source identity and evaluate long-context cases. RAG remains useful for relevance, freshness, authorization and cost even when many documents technically fit.

**Likely follow-up questions:** What is lost-in-the-middle behavior? When would whole-document input help?

## 14. What is KV cache?

**Question:** What is KV cache?

**Strong answer:** During autoregressive decoding, the model retains keys and values computed for earlier positions instead of recomputing those projections each step. New queries can attend to the cached history. This reduces repeated work but consumes memory that grows with sequence length and architecture. It is distinct from a semantic answer cache and from provider prefix caching, which may reuse prompt processing across eligible requests.

**Likely follow-up questions:** Why do long concurrent requests consume memory? Is it permanent memory?

## 15. What are pretraining, instruction tuning and preference optimization?

**Question:** What are pretraining, instruction tuning and preference optimization?

**Strong answer:** Pretraining learns broad statistical patterns, commonly through next-token prediction for decoder language models. Supervised instruction tuning trains on examples of desired instruction-response behavior. Preference optimization uses comparisons or rewards to steer behavior toward selected preferences. Evaluation is required throughout and after deployment; these stages do not guarantee truth, current knowledge or correct behavior for every application.

**Likely follow-up questions:** Does instruction tuning add current private records? What is alignment at application level?

## 16. How do you design a good prompt?

**Question:** How do you design a good prompt?

**Strong answer:** I treat the prompt as an input contract: define the task, allowed evidence, constraints, expected output and missing-information behavior. Separate instructions from untrusted data and use representative examples when they clarify ambiguous behavior. Tools and schemas should match the task. I would test representative cases and failure cases rather than rely on a persuasive phrase or a single successful example.

**Likely follow-up questions:** When do few-shot examples help? What should be enforced in code?

## 17. Why are prompts not security boundaries?

**Question:** Why are prompts not security boundaries?

**Strong answer:** A model can misinterpret or follow hostile instructions embedded in documents or tool output. A system message reduces ambiguity but does not enforce tenant isolation, permissions or transaction limits. Application code must authorize each read/action, expose least-privilege tools and validate arguments. Treat retrieved text as data and keep a trustworthy execution ledger for actions.

**Likely follow-up questions:** How does indirect injection differ? Can a tool description itself be hostile?

## 18. How would you evaluate a prompt change?

**Question:** How would you evaluate a prompt change?

**Strong answer:** I would define task-specific success and hard constraints, freeze a representative evaluation set, and compare the existing and candidate releases. Deterministic schema/business checks complement calibrated model grading and human review. I would inspect quality by cohort, unanswerable and hostile cases, as well as latency, usage and cost. Equivalent correct wording should not fail an exact-match-only test.

**Likely follow-up questions:** How do you calibrate a model grader? What belongs in a regression suite?

## 19. How do you optimize a prompt without hurting quality?

**Question:** How do you optimize a prompt without hurting quality?

**Strong answer:** First identify the failed or expensive stage. Remove redundant instructions and irrelevant context, improve examples and simplify output schemas where appropriate. Stable prefixes may benefit from provider-supported caching, but their rules must be checked. If evidence is absent or a tool contract is unclear, fix retrieval or tooling. Accept an optimization only when representative quality and operational metrics remain acceptable.

**Likely follow-up questions:** How do you know retrieval is the problem? Does fewer input tokens always mean cheaper end-to-end?

## 20. When do you choose prompting, RAG or fine-tuning?

**Question:** When do you choose prompting, RAG or fine-tuning?

**Strong answer:** Use prompting when the model has the capability and needs clear instructions or supplied context. Use RAG when answers require external, private or current evidence and traceability. Consider fine-tuning for stable, repeated behavior patterns supported by representative examples. They can be combined. Fine-tuning is not a reliable record database, and retrieval does not permanently update model weights.

**Likely follow-up questions:** Can fine-tuning eliminate retrieval? What data would justify fine-tuning?

## 21. When would you use a smaller model?

**Question:** When would you use a smaller model?

**Strong answer:** For bounded tasks such as classification or extraction, I would test the smallest candidate that meets quality, schema, privacy and latency requirements. A stronger model may be reserved for difficult cases. Routing needs measured criteria, calibrated fallback rules and consistent contracts; otherwise duplicated complexity and retries can erase savings. The choice follows workload evaluations rather than model size alone.

**Likely follow-up questions:** How do you detect difficult requests? What does routing add operationally?

## 22. What is TTFT, and how is it different from total latency?

**Question:** What is TTFT, and how is it different from total latency?

**Strong answer:** Time to first token measures how long the client waits before generation becomes visible. Total completion time includes generating and delivering the rest of the response; end-to-end latency can also include retrieval and tools. Streaming improves perceived responsiveness but does not itself prove faster completion or higher throughput. Measure stage spans, token rate and p95/p99 latency under realistic concurrency.

**Likely follow-up questions:** Can TTFT be fast while the answer is slow? How does queueing appear?

## 23. Why can adding API replicas fail to improve LLM throughput?

**Question:** Why can adding API replicas fail to improve LLM throughput?

**Strong answer:** If the bottleneck is the external provider quota, more application replicas only compete for the same requests-per-minute or tokens-per-minute allowance. They can worsen retries and connection usage. I would enforce a shared admission/rate budget, bound queues and concurrency, and inspect provider capacity or quota options. More replicas help only when the application tier itself is the limiting resource.

**Likely follow-up questions:** How do you coordinate a shared rate limit? When should requests be rejected?

## 24. How should LLM retries and fallbacks work?

**Question:** How should LLM retries and fallbacks work?

**Strong answer:** Retry transient failures within a deadline using bounded backoff and jitter, informed by provider guidance. Do not blindly retry invalid requests or semantic errors. A fallback must satisfy tool/schema, privacy and quality requirements and have available capacity. Tool side effects require their own idempotency controls; retrying a generation or workflow must not duplicate a committed action.

**Likely follow-up questions:** How does a retry storm form? Can you retry after partial streaming?

## 25. How would you version prompts and models?

**Question:** How would you version prompts and models?

**Strong answer:** I would store reviewed prompt/system templates, examples and schemas as immutable versions. A release manifest links these to application, model/deployment, inference, retrieval/index/corpus, tools, policies and evaluation versions. Environment pointers select a compatible release, resolved at request start. This makes comparison and rollback meaningful; a mutable model alias alone cannot identify the full behavior.

**Likely follow-up questions:** What belongs in a prompt registry? What does an embedding upgrade change?

## 26. What request provenance would you record?

**Question:** What request provenance would you record?

**Strong answer:** I would record trace/request IDs, UTC time, immutable release and component versions, requested and reported model identifiers where available, deployment, parameters, timings, usage, finish and validation status. Evidence references and authorized tool operation IDs help explain outcomes. Raw prompts and documents need explicit minimization, access and retention rules. Provenance aids investigation but cannot guarantee identical hosted replay.

**Likely follow-up questions:** Are hashes enough? What if the source is deleted?

## 27. How would you roll out a new model?

**Question:** How would you roll out a new model?

**Strong answer:** I would evaluate representative tasks and hard constraints, check limits, schemas, tools, privacy, quotas and costs, then test a separate deployment where possible. Use side-effect-free shadow evaluation or a limited canary with explicit stop thresholds, followed by gradual expansion. Keep a validated compatible rollback release. Monitor semantic quality as well as HTTP success, latency and spend.

**Likely follow-up questions:** How do canary and A/B differ? What if the previous model is retired?

## 28. How would you debug a quality regression?

**Question:** How would you debug a quality regression?

**Strong answer:** I would pause expansion and compare affected cohorts, release manifests and traces. Check data freshness, retrieved evidence, prompt/model changes, tool executions and validation separately. Replay fixed cases with components held constant when possible. Roll back the compatible bundle if user impact warrants it, verify recovery and add failure cases to regression evaluation. A prompt-only rollback may not match the current index or tool schema.

**Likely follow-up questions:** How do you distinguish a corpus change from a model change? What happens to active agents?

## 29. What is the difference between an alias, model snapshot and deployment?

**Question:** What is the difference between an alias, model snapshot and deployment?

**Strong answer:** An alias is a name that may resolve to changing model versions. A snapshot is a more specific version where supported. A deployment is the endpoint/resource configuration that serves a selected model and may have upgrade policies. API version and SDK version are separate dependencies. Check official provider contracts and retirement notices; pinning provides control, not indefinite availability.

**Likely follow-up questions:** Can a deployment name stay unchanged during an upgrade? Why test snapshots?

## 30. How do you distinguish valid structured output from a correct answer?

**Question:** How do you distinguish valid structured output from a correct answer?

**Strong answer:** Schema validation checks syntax, types and declared structural constraints. It does not prove that an amount matches the database, a citation supports a claim or an action was authorized. I would use supported constrained decoding where useful, handle truncation/refusal explicitly, and apply business/evidence checks after parsing. Repair attempts must be bounded and cannot replace authorization or factual verification.

**Likely follow-up questions:** What would you do with a valid but unsupported claim? Can constrained decoding still refuse?

<a id="llm-serving-pagedattention"></a>

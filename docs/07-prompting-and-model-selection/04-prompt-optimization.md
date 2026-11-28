---
title: "Prompt Optimization"
original_id: "6.12"
part: "07-prompting-and-model-selection"
priority: P0
status: todo
last_verified: ""
tags: []
---

# Prompt Optimization

## Interview question

“A team keeps rewriting prompts, but RAG answers are still wrong. What do you do?”

## Key takeaway

Improve the weakest stage, then measure the complete workflow. Prompt work cannot compensate indefinitely for missing evidence or poorly designed tools. References: [prompt caching](https://developers.openai.com/api/docs/guides/prompt-caching), [latency optimization](https://developers.openai.com/api/docs/guides/latency-optimization).

🧩 Understand it

## Concept

Optimization improves task quality within a cost and latency budget. It starts by identifying the failing component. A missing document, vague tool schema, or slow database query is not primarily a prompt-wording problem.

## How it works

Start with a measurable baseline. Classify failures into instruction misunderstanding, insufficient evidence, bad evidence, capability limits, output validation, and infrastructure. Change one meaningful factor at a time when diagnosing causality; later evaluate the full combination.

Remove duplicate rules and contradictory examples. Replace vague instructions such as “be accurate” with operational behavior: “use null when the source lacks the field.” Improve examples at decision boundaries rather than adding more obvious successes. Reduce irrelevant context and preserve source IDs. Keep schemas expressive enough for uncertainty, partial results, and status.

For supported provider caching, stable shared instructions and tool definitions can form a reusable prefix, with request-specific material later. Cache eligibility, matching rules, retention, pricing, and isolation depend on the provider and deployment. Measure actual hits rather than assuming that a repeated template always receives a discount. Prefix caching reuses prompt processing; it is different from returning a previously generated answer without a new model call.

Shorter outputs often reduce generation work, but an arbitrary short limit can harm task success. Shorter inputs may help cost and sometimes latency; the latency effect depends on prefill, caching, output length, and serving conditions. Do not promise that halving prompt tokens halves response time.

## Example

An invoice extractor produces wrong totals. Inspect failures before changing the prompt. If OCR drops the last page, fix extraction. If the correct page is omitted by retrieval, fix retrieval. If the source contains both subtotal and amount due and the model selects subtotal, add a field definition and a boundary example. If the output is correct but the parser rejects `18,500`, fix the output schema or parser contract.

After the quality fix, remove unrelated legal text, keep the relevant source region and evidence identifiers, and compare latency and cost on the same cases. Do not reduce context until exceptions disappear unnoticed. A document's credit-note clause may determine whether the amount should be negative.

🗣️ Say it: your ~60-second answer

## Strong answer

“I trace failures through retrieval and generation. I first check whether the correct authorized evidence reached the model and whether it was readable and current. I then test generation against fixed evidence. That distinguishes retrieval, context construction, and instruction failures. I optimize the responsible stage and compare quality, latency, and cost against a frozen baseline.”

⚠️ Defend it: what breaks and what it costs

## Failure modes

Optimizing average tokens while increasing retries can raise total cost. Compressing away uncertainty creates confident errors. Adding repeated emphatic instructions can make conflicts worse. A smaller schema can also remove information the application needs to detect failure.

## Trade-offs

A longer, clearer prompt may cost less overall if it prevents retries and manual review. A staged pipeline can improve validation but slow interactive responses. Optimize cost per successful task and user-visible latency, not a single request's token count.

🧪 Self-test: answer these aloud before moving on

## Follow-up questions

- When is a second model call justified?
- How do you distinguish prefix caching from answer caching?
- Can removing examples improve quality?

**🚧 Interview depth ends here.** You are done with this topic when you can answer the ❓ question above *aloud in about 60 seconds*: key takeaway + one example + one failure mode. Rate yourself on the recall card. Saw an unfamiliar term? Click the dotted term for a one-line definition, or press P to park it. Don't open a new tab.

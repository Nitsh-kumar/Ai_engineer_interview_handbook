---
title: "Choosing an LLM"
original_id: "6.13"
part: "07-prompting-and-model-selection"
priority: P0
status: todo
last_verified: ""
tags: []
---

# Choosing an LLM

## Interview question

“Why not use the strongest model for every request?”

## Key takeaway

Select the complete model deployment using workload evidence and hard constraints. Re-evaluate actual compatibility rather than treating a model name as an API contract.

🧩 Understand it

## Concept

Select a model for a workload and deployment constraints. General benchmark strength is evidence to investigate, not proof that the model meets a particular task's quality, latency, privacy, and cost requirements. The largest model everywhere can waste budget and still violate the service objective.

## How it works

Build a representative task evaluation and list hard constraints before comparing candidates.

| Dimension | Concrete question |
| --- | --- |
| Capability | Does it succeed on the actual extraction, coding, reasoning, or conversation task? |
| Latency | Are first-token and full-result p95 acceptable under realistic load? |
| Limits | Do input, output, context, and request limits fit expected cases? |
| Cost | What is the total cost per successful workflow, including retries and tools? |
| Structured output | Does the deployed interface support the needed schema, and how does it fail? |
| Tool calling | Are tool selection and argument accuracy acceptable on ambiguous cases? |
| Languages | Does it work on the actual languages, scripts, and mixed-language inputs? |
| Safety | Does it refuse prohibited actions and answer legitimate requests appropriately? |
| Privacy | Do retention, residency, processing, and contractual controls satisfy requirements? |
| Availability | Is the model available in the required provider, region, and deployment type? |
| Capacity | Can allocated requests/tokens and observed throughput support peak demand? |

Treat privacy, region, and availability as hard gates when required. Do not assume that the same model name exposes identical features across every provider or region. Verify the deployed endpoint's actual support. Long context also needs evaluation: accepting a document does not establish reliable use of every relevant passage.

Routing can assign stable, easy tasks to a cheaper model and difficult cases to a stronger one. Prefer observable routing signals such as task type, document complexity, unsupported schema, or validation failures. A model's self-reported confidence is not a calibrated probability of correctness.

## Example

A support service needs classification and a sourced troubleshooting answer. Evaluate a smaller model for the stable category decision and a stronger candidate for multi-document diagnosis. Route incomplete or conflicting evidence to a clarification path rather than assuming a larger model will resolve absent facts.

Measure the total routed workflow: router latency, incorrect routing, escalation rate, duplicate calls, and final success. If 70% of requests escalate after already paying for the first model, the routing system may be slower and more expensive than one well-chosen default. These percentages are illustrative, not benchmark claims.

For a Hindi-English support workload, include mixed-script and transliterated queries, names, amounts, and domain terms. An English-only benchmark does not test that requirement.

🗣️ Say it: your ~60-second answer

## Strong answer

“Different tasks have different minimum capability needs. I benchmark candidates on our workload and choose the least costly deployment that meets quality, latency, privacy, and capacity requirements. A smaller model may handle stable classification well, while difficult diagnosis needs a stronger one. Routing is useful only if the savings exceed its extra latency, errors, and operational complexity.”

⚠️ Defend it: what breaks and what it costs

## Failure modes

Selecting by leaderboard alone, ignoring regional feature differences, measuring average rather than tail latency, and evaluating only easy examples create poor production choices. A fallback model may interpret the prompt differently or lack a required schema feature. Test it as a separate supported configuration.

## Trade-offs

Routing lowers some request costs but adds versions, dashboards, evaluation slices, and rollback combinations. A single capable default can be simpler. Capability, safety, speed, and cost do not form one universal ordering; choose against explicit requirements.

🧪 Self-test: answer these aloud before moving on

## Follow-up questions

- What would trigger escalation to a stronger model?
- How do you evaluate multilingual capability?
- What do you re-test when changing providers?

**🚧 Interview depth ends here.** You are done with this topic when you can answer the ❓ question above *aloud in about 60 seconds*: key takeaway + one example + one failure mode. Rate yourself on the recall card. Saw an unfamiliar term? Click the dotted term for a one-line definition, or press P to park it. Don't open a new tab.

<a id="llm-inference"></a>

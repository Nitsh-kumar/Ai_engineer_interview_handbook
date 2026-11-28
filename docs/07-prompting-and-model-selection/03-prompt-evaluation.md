---
title: "Prompt Evaluation"
original_id: "6.11"
part: "07-prompting-and-model-selection"
priority: P0
status: todo
last_verified: ""
tags: []
---

# Prompt Evaluation

## Interview question

“How would you evaluate a prompt change before production?”

## Key takeaway

A release decision needs a dataset, explicit rubric, controlled comparison, and operational evidence. Evaluation is an ongoing feedback loop, not a final screenshot. Reference: [OpenAI model optimization](https://developers.openai.com/api/docs/guides/model-optimization).

🧩 Understand it

## Concept

A prompt change is a software change with probabilistic outcomes. Evaluate whether it improves the intended task without causing unacceptable regressions in other cases, cost, or latency. A pleasing response to one example is not release evidence.

## How it works

Define expected behavior before editing the prompt. Build an evaluation dataset with ordinary inputs, difficult boundaries, missing information, long inputs, malformed documents, multilingual cases relevant to users, and hostile content. A golden dataset contains reviewed references or rubrics; a “gold” answer may allow several valid formulations. Keep tuning examples separate from held-out evaluation cases.

Use several checks rather than a single judge score:

| Check | Suitable measurement | Limitation |
| --- | --- | --- |
| Deterministic validation | Schema, required fields, allowed labels, numeric invariants | Correct shape does not imply correct meaning |
| Reference-based grading | Field accuracy, label precision/recall, accepted evidence spans | References can be incomplete or wrong |
| Grounding | Claim supported by supplied evidence; citations point to relevant passages | Citation presence alone proves little |
| Task success | Correct record found or authorized workflow completed | Must define end state and side effects |
| Model grading | Rubric-scored summaries or pairwise comparisons | Judge bias and instability require calibration |
| Human review | Expert assessment of ambiguity and impact | Cost and reviewer disagreement |
| Operations | End-to-end p50/p95 latency, errors, token use, cost | Offline tests may underrepresent production load |

Exact match works for stable labels or canonical IDs. It is usually too strict for a summary with several equivalent phrasings. Conversely, semantic similarity can reward an answer that resembles the reference while reversing a critical fact. For extraction, normalize legitimate formatting differences without erasing important distinctions such as currency or date ambiguity.

Model graders need a precise rubric and examples calibrated against human judgments. Ask the grader for a decision and concise evidence, not an unbounded reasoning transcript. When comparing two outputs, conceal the variant identity and vary ordering to reduce position bias. Treat the grader as a measurement instrument with known failure modes.

## Example

Consider 200 reviewed support requests: 120 straightforward, 40 ambiguous, 20 missing critical information, and 20 adversarial. These counts are illustrative. For each request, save the expected label, permitted action, required evidence, and abstention conditions.

Run the old and new prompt on the same frozen inputs using the same model and inference configuration. Measure classification performance per label, unsafe tool proposals, false abstentions, schema validity, cost per successful request, and latency. Repeat selected unstable cases to estimate variability. A large overall improvement can conceal deterioration on the minority refund class, so inspect slices rather than only the average.

For illustration, a new prompt raises overall label accuracy from 90% to 93% but doubles unauthorized refund proposals. That is not a good release for a refund agent. Specify release gates before seeing results: no unauthorized execution, bounded false-action proposals, acceptable label accuracy, and a latency budget. The actual thresholds depend on the business impact and dataset uncertainty.

If retrieval also changes, run two views: fixed evidence tests isolate generation behavior; end-to-end tests include retrieval and measure the user-visible result. Otherwise, a generator may be blamed for a source passage it never received.

🗣️ Say it: your ~60-second answer

## Strong answer

“I freeze a representative dataset, expected behaviors, and the existing configuration. I compare old and new prompts with schema checks, task-specific correctness, grounding, and safety cases, using calibrated human or model review where answers vary. I examine difficult slices and operational cost, then canary a versioned release with monitoring and rollback. I do not tune repeatedly against the held-out set.”

⚠️ Defend it: what breaks and what it costs

## Failure modes

Tuning on the evaluation set, checking only successful cases, grading with an unrelated generic rubric, and ignoring minority-case regressions create misleading confidence. Small datasets have uncertainty; one extra failure may materially change a rate. Production feedback can also be biased because satisfied or dissatisfied users do not report uniformly.

## Trade-offs

Large evaluations cost time and tokens. Use cheap deterministic checks broadly and deeper review on consequential or ambiguous cases. Repeated samples reveal variability but increase expense. Favor checks that match business failure costs instead of maximizing a convenient benchmark score.

🧪 Self-test: answer these aloud before moving on

## Follow-up questions

- How do you evaluate a summary without an exact answer?
- What should you do when human reviewers disagree?
- How do you isolate prompting from retrieval quality?
- How many examples are enough to justify a release?

**🚧 Interview depth ends here.** You are done with this topic when you can answer the ❓ question above *aloud in about 60 seconds*: key takeaway + one example + one failure mode. Rate yourself on the recall card. Saw an unfamiliar term? Click the dotted term for a one-line definition, or press P to park it. Don't open a new tab.

<a id="llm-optimization"></a>

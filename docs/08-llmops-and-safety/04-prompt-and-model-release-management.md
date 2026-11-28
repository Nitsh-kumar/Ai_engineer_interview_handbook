---
title: "Prompt and Model Release Management"
original_id: "6.17"
part: "08-llmops-and-safety"
priority: unset
status: todo
last_verified: ""
tags: []
---

# Prompt and Model Release Management

## Interview question

“A prompt or model update reduces answer quality. How do you determine what changed and roll back safely?”

## Key takeaway

Release a measured, compatible bundle and retain a workable reversal path before expanding exposure.

🧩 Understand it

## Concept

A prompt or model change is a software release because it changes product behavior. Review, measure, promote, monitor and roll it back using an immutable release bundle. Git can be the first registry: a managed prompt platform is optional.

## How it works

Store templates, examples, schemas, configuration and evaluation definitions under review. A registry maps an immutable prompt version to its text, variable schema, ownership and evaluation results. Keep environment pointers separate from artifact identity. Promote the same reviewed artifact from development to staging and production rather than editing text independently in each environment.

Before release, state the change hypothesis and acceptance gates. For example: increase evidence-supported answers on difficult policy queries, with no authorization regression, within an agreed p95 latency and cost envelope. Evaluate on representative, versioned cases, including missing evidence, conflicting documents, multilingual inputs, injection attempts and tool failures. Use deterministic schema and authorization checks alongside human or calibrated model grading. Average quality alone can conceal a severe failure on an important user segment.

Use rollout methods for different questions:

| Method | Question answered | Important boundary |
| --- | --- | --- |
| Offline replay | Does the candidate improve fixed known cases? | Retained inputs may not reflect fresh production traffic |
| Shadow evaluation | How does it behave on representative live inputs? | Suppress side effects; apply privacy and capacity controls |
| Canary | Is it safe on a limited amount of real traffic? | Define abort thresholds and a quick routing rollback |
| A/B experiment | Does it improve a specified outcome against control? | Use stable assignment and account for sample size/mix |
| Gradual rollout | Does behavior remain acceptable as exposure grows? | Increase exposure only after sufficient observations |

A shadow agent must not send duplicate messages, create duplicate tickets or mutate records. Replace action execution with a dry-run adapter or replay recorded results when appropriate; note that simulated results limit how well the shadow represents real operations. Canary requests may execute real actions, so idempotency, authorization and audit controls remain mandatory.

Feature flags route requests to releases, with stable assignment when conversation consistency matters. Pin an active conversation or workflow to a compatible release where feasible. Otherwise an agent resumed after a rollout may interpret its stored state differently. Rollback should switch the full compatible bundle, not only the model name. Keep the previous deployment warm or verify restoration time against the service objective.

## Example

After a prompt update, groundedness drops for long policy queries while schema success stays high. First stop further rollout. Compare cohort metrics, release manifests and individual traces. Hold corpus and retrieval fixed in a replay to isolate the prompt change. Restore the former release pointer and verify that new requests resolve it. Already emitted answers do not disappear, and completed side effects require separate correction. Monitor after rollback to confirm recovery.

🗣️ Say it: your ~60-second answer

## Strong answer

“I would pause rollout, compare the affected and control releases, and inspect traces for model, prompt, retrieval, data and tool differences. I would compare the same evaluation cases and examine failed cohorts rather than rely on an aggregate score. I would route new requests to the last validated compatible bundle, retain evidence for investigation, and confirm recovery. For stateful runs and completed tool actions, I would use explicit compatibility and compensation rules rather than assume a configuration rollback undoes them.”

⚠️ Defend it: what breaks and what it costs

## Failure modes

A canary receives only simple internal traffic and misses customer failures. A/B cohorts differ by region or document mix. A rollback restores a prompt that no longer matches the tool schema. A release succeeds offline but exceeds production quota. A fallback silently changes privacy geography. A quality evaluator changes during the experiment. Prevent these with comparable cohorts, fixed measurement definitions, compatibility checks and deployment-aware routing.

## Trade-offs

One-change-at-a-time experiments improve attribution but slow delivery. Joint changes can be necessary; evaluate and version them as one candidate and use targeted ablations when diagnosing failures. A warm fallback costs capacity. Human review improves judgment but limits throughput. Monitoring real business outcomes is valuable, although they may arrive later than latency and schema checks.

🧪 Self-test: answer these aloud before moving on

## Follow-up questions

- When is shadow evaluation unsafe?
- What do you do if the previous model is retired?
- How do you avoid changing both the model and prompt at once?
- Which metrics should stop a rollout automatically?

**🚧 Interview depth ends here.** You are done with this topic when you can answer the ❓ question above *aloud in about 60 seconds*: key takeaway + one example + one failure mode. Rate yourself on the recall card. Saw an unfamiliar term? Click the dotted term for a one-line definition, or press P to park it. Don't open a new tab.

<a id="llm-provider-changes"></a>

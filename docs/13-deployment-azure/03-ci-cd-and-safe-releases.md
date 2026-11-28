---
title: "CI/CD and safe releases"
original_id: "11.3"
part: "13-deployment-azure"
priority: P0
status: todo
last_verified: ""
tags: []
---

# CI/CD and safe releases

## Interview question

“How would you deploy a change that renames a database column?”

## Key takeaway

Promote a known artifact and deploy compatible changes. AI configuration and searchable data versions deserve the same release discipline as code.

🧩 Understand it

## Concept

CI checks a proposed change; CD promotes a verified artifact into an environment. A release includes application code, schema, prompt/model configuration and retrieval changes that can alter behavior.

## How it works

Use a pipeline that validates code, runs relevant tests, builds an image, scans dependencies/image, pushes it to a registry and records the immutable image identifier. Deploy the same artifact to staging and production with different configuration. Rebuilding independently for production can introduce unnoticed dependency drift.

For a GenAI service, add a small fixed evaluation set covering grounding, refusal/abstention, citations and access boundaries. Run broader evaluations when the risk warrants them. Separate nondeterministic quality checks from deterministic API/schema tests. A model answer's wording may vary; evaluate the property you need, not an exact phrase unless exactness is required.

Run schema migrations as a coordinated step. Prefer expand-and-contract: add a compatible field, deploy code that can work with both forms, backfill, then remove obsolete fields in a later release. A database rollback is not automatically safe because application traffic may have already written new data. Prompt versions, embedding models and active index versions also need recorded provenance.

Use gradual traffic shifting or a deployment slot/revision where supported. Compare error rate, latency, model throttling and quality samples against the existing version. Keep rollback criteria explicit. Staging cannot reproduce all production behavior, so a canary observes limited real traffic under controlled exposure.

## Example

A reranker change passes unit tests but doubles model-stage requests and pushes the quota into throttling. A small canary shows rising 429s and tail latency before the whole service is affected. Roll back the deployment/configuration pair, then adjust the design and evaluation dataset.

🗣️ Say it: your ~60-second answer

## Strong answer

“I would avoid a breaking rename while old replicas still run. I would introduce the new field compatibly, deploy code that handles the transition, backfill and verify, then remove the old field in a later release. I would run migrations once through a controlled step and check rollback compatibility.”

⚠️ Defend it: what breaks and what it costs

## Failure modes

Concurrent migrations race. A canary changes the schema in a way old code cannot use. A model deployment name stays constant while its underlying behavior changes. A successful container health check misses an authorization or retrieval regression. Broad CI credentials expose production unnecessarily.

## Trade-offs

More release gates improve confidence but slow changes and can be flaky if they assert unstable model wording. Canary releases limit exposure but require enough traffic and useful metrics. Feature flags decouple activation from deploys but need ownership and cleanup.

🧪 Self-test: answer these aloud before moving on

## Follow-up questions

How do you deploy a new embedding model? What causes automatic rollback? What if the migration succeeds but deployment fails? How do you version prompts?

**🚧 Interview depth ends here.** You are done with this topic when you can answer the ❓ question above *aloud in about 60 seconds*: key takeaway + one example + one failure mode. Rate yourself on the recall card. Saw an unfamiliar term? Click the dotted term for a one-line definition, or press P to park it. Don't open a new tab.

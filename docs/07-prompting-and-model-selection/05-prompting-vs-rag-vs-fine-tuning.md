---
title: "Prompting vs RAG vs Fine-Tuning"
original_id: "6.12.1"
part: "07-prompting-and-model-selection"
priority: P0
status: todo
last_verified: ""
tags: []
---

# Prompting vs RAG vs Fine-Tuning

## Interview question

“When would you fine-tune rather than use RAG?”

## Key takeaway

Use instructions for the contract, retrieval for evidence, and tuning for demonstrably persistent behavior. Keep authoritative changing facts in systems that can be updated and audited. See [Part 7 — RAG](../09-rag/README.md) for retrieval implementation.

🧩 Understand it

## Concept

Choose the mechanism by the source of the problem. Prompting specifies behavior at request time. RAG supplies selected external evidence at request time. Fine-tuning adapts model behavior using training examples. They can be combined; none automatically guarantees factual accuracy or safe execution.

## How it works

Ask three questions in order. Does the model already have the capability but need clearer instructions? Does it lack the required current, private, or traceable evidence? Does it repeatedly fail a stable behavioral pattern despite good instructions and context? These point toward prompting, retrieval, and possibly fine-tuning respectively.

| Problem | Prompting | RAG | Fine-tuning |
| --- | --- | --- | --- |
| Extract a familiar invoice schema | Start here with explicit fields and null behavior | Useful when extraction needs additional reference records | Consider for repeated stable errors at sufficient volume |
| Answer the latest internal leave policy | Define grounding and abstention | Primary source of current authorized policy evidence | Unsuitable as the authoritative policy database |
| Produce a consistent support tone | Usually sufficient initially | Supply product facts when required | Useful if a stable style repeatedly resists prompting |
| Cite contractual exceptions | Require evidence-based claims | Retrieve versioned contracts with access checks | Cannot substitute for source citations |
| Route into a specialized stable taxonomy | Define labels and representative examples | Retrieve taxonomy descriptions if large or changing | Consider with high-quality repeated labeled examples |
| Compute an exact customer balance | Request the appropriate tool | Retrieve authorized records if needed | Neither memorization nor tuning replaces database calculation |
| Execute an authorized refund | Specify tool prerequisites | Supply policy evidence | No method replaces executor authorization and idempotency |

Fine-tuning is not a database: training does not provide row-level updates, exact lookup guarantees, access control, or reliable deletion semantics. It may encode information, but memorized responses are not a dependable system of record. RAG does not permanently train the model on retrieved passages; those passages normally influence the current inference request. Prompting cannot reliably recover an exact private fact absent from both accessible evidence and prior knowledge.

## Example

An HR assistant must answer a policy revised yesterday. Retrieve the active policy and identify its effective date; a more elaborate prompt cannot know a withheld revision. If the assistant has the policy but omits eligibility exceptions, improve task definitions and test evidence coverage. If thousands of stable outputs must follow a specialized classification convention and prompting remains inadequate, evaluate fine-tuning against a held-out set. Continue using RAG for changing policy facts even if the classifier is fine-tuned.

For an ERP support assistant, distinguish “explain this supplied error” from “what is the current state of production transport T123?” The second requires an authorized system lookup. No prompt or tuned model can make a stale guessed state authoritative.

🗣️ Say it: your ~60-second answer

## Strong answer

“I use RAG when the missing ingredient is current or private evidence, particularly when citations and access control matter. I consider fine-tuning for stable repeated behavior, format, or task patterns when a strong prompt baseline remains insufficient and representative training data is available. I validate the gain against training and operating costs. A tuned model can still use RAG for changing facts.”

⚠️ Defend it: what breaks and what it costs

## Failure modes

Training on changing facts creates maintenance problems. Adding retrieval to a task that only needs a clear label definition adds needless complexity. Fine-tuning on unreviewed model outputs can reinforce existing errors. A training set that leaks held-out questions makes the evaluation untrustworthy.

## Trade-offs

Prompting is easy to iterate but repeats instructions in requests. RAG introduces ingestion, retrieval, permissions, and freshness work. Fine-tuning adds data preparation, training, evaluation, versioning, and migration obligations. Compare the complete operational lifecycle, not only apparent output quality.

🧪 Self-test: answer these aloud before moving on

## Follow-up questions

- Can fine-tuning and RAG be used together?
- How would you prove that the issue is behavior rather than retrieval?
- What happens when a fine-tuned policy fact changes?

**🚧 Interview depth ends here.** You are done with this topic when you can answer the ❓ question above *aloud in about 60 seconds*: key takeaway + one example + one failure mode. Rate yourself on the recall card. Saw an unfamiliar term? Click the dotted term for a one-line definition, or press P to park it. Don't open a new tab.

**🔬 Visual cheat sheet (optional): diagram, traps and production rules**

VISUAL CHEAT SHEET **Adaptation Escalation Ladder — Prompting vs Context Caching vs RAG vs Fine-Tuning**

**💡 Mental Model:** Imagine preparing an analyst for a high-stakes client exam:   
• **Prompt Engineering + Few-Shot** is giving them a **1-page exam rubric** right before the test (changes behavior immediately, zero training).   
• **Long-Context Prefix Caching** is taping a **50-page static reference manual** to their desk (great when the corpus is small and static across all queries).   
• **RAG** is giving them a **searchable library index** with live citations and row-level ACLs (essential when documents update hourly or span millions of records).   
• **Fine-Tuning (LoRA / DPO)** is sending them to **6 months of medical school**—it rewires their internal reflexes and compresses 2,000-token instructions into a 7B model, but cannot keep up with today's stock price.

![Decision Flowchart comparing Prompt Engineering, Prefix Caching, RAG, and Fine-Tuning](../../assets/diagrams/07-prompting-and-model-selection-prompting-vs-rag-vs-fine-tuning-1.svg)

Figure 6.7: The production escalation ladder and architectural trade-off matrix across Prompting, Prefix Caching, RAG, and Fine-Tuning.

### ✅ When It Shines

- **Prompting + Prefix Caching:** Zero-ETL deployment when a single shared policy manual (<64k tokens) applies to every user equally.
- **RAG + Fine-Tuning Together (RAFT):** Fine-tuning teaches the model *how* to read domain tables and cite evidence; RAG supplies the *live evidence* at runtime.

### ⚠️ When It Struggles / Traps

- **Premature Fine-Tuning:** Fine-tuning before building an automated eval harness and golden dataset locks you into maintaining custom GPU deployments blindly.
- **Baking Tenant Data into Weights:** Training on multi-tenant customer records violates GDPR "right to be forgotten" and risks cross-tenant memorization leaks.

### 🎯 ~4-YoE Production Rule

- **Follow the 3-Gate Rule:** (1) Ship with Frontier Model + Prompt + Eval Suite → (2) Add Hybrid RAG for dynamic facts/ACLs → (3) Distill logged production traces into a LoRA 8B model only to cut cost/latency.

<a id="llm-selection"></a>

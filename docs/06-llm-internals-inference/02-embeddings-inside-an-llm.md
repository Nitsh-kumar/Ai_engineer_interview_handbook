---
title: "Embeddings Inside an LLM"
original_id: "6.2"
part: "06-llm-internals-inference"
priority: P0
status: todo
last_verified: ""
tags: []
---

# Embeddings Inside an LLM

## Interview question

“Can I use the LLM's token embeddings directly as my RAG embeddings?”

## Key takeaway

Token embeddings start the LLM's computation; retrieval embeddings support search. Keep those roles, dimensions, versions, and limits separate.

🧩 Understand it

## Concept

An LLM converts each token ID into a learned vector using an embedding table. If the vocabulary has V entries and the hidden width is d, the table has approximately V × d values. A token embedding is a starting representation, not a complete understanding of a word in its sentence. Transformer layers produce context-dependent representations from it.

**LLM internal embeddings are not document embeddings used for vector retrieval.** A retrieval model produces vectors designed for comparing queries and documents. An LLM's input table provides representations for its own computation. You cannot assume the two vector spaces are compatible merely because both contain floating-point numbers.

## How it works

An embedding lookup selects a row from the table; it does not run a database similarity search. Hidden width describes the number of vector coordinates, not the number of facts remembered or the maximum context length. A 4,096-dimensional hidden state and a 32,000-token context window describe different axes.

Order also matters: “customer pays supplier” and “supplier pays customer” contain the same words but describe different transactions. Transformer systems represent position through architecture-specific mechanisms. Some add learned position vectors; some use relative position biases; rotary approaches transform queries and keys according to token position. RoPE makes their attention interactions depend on relative position. This is not the same as adding a document timestamp or a vector-database metadata field. [RoFormer paper](https://arxiv.org/abs/2104.09864).

Position handling is one reason a model's supported context cannot be extended safely by changing an API integer. The architecture, training distribution, and serving configuration must support the intended length. A model accepting an input does not establish that it uses every position reliably.

## Example

Imagine the token `bank` in “the river bank flooded” and “the bank approved credit.” Its initial token lookup can be the same when the tokenizer assigns the same ID, but its later hidden states differ because surrounding tokens differ. For document search, an embedding endpoint might instead return one fixed-length vector for the entire sentence, with training intended to place related meanings near one another.

A practical retrieval pipeline has two explicit contracts: `document → retrieval embedding → index`, and `retrieved text → generation tokenizer → LLM`. Persist the retrieval model version with the index. Switching the generation model does not automatically require rebuilding retrieval vectors; switching the retrieval embedding model usually does require rebuilding or maintaining a separate compatible index.

🗣️ Say it: your ~60-second answer

## Strong answer

“Not as a drop-in replacement. Token embeddings are internal input representations tied to the model vocabulary. Retrieval embeddings represent queries or documents in a space trained for similarity search. I would use an embedding model appropriate to the retrieval task, keep document and query vectors compatible, and evaluate retrieval quality. Extracting hidden states and pooling them is possible experimentally, but pooling alone does not establish good semantic retrieval.”

⚠️ Defend it: what breaks and what it costs

## Failure modes

Confusing hidden width with context capacity leads to incorrect sizing explanations. Averaging input embeddings can discard word order and contextual meaning. Mixing retrieval vectors from incompatible versions can silently destroy ranking even when dimensions match. Assuming token embeddings are individually interpretable encourages claims such as “dimension 12 represents finance,” which are generally unjustified.

## Trade-offs

Wider internal representations increase capacity and compute requirements but do not remove the need for good training. Position mechanisms have different extrapolation and implementation properties. For a hosted-model consumer, the actionable choice is to evaluate supported context lengths and task performance, rather than select a position algorithm in isolation.

🧪 Self-test: answer these aloud before moving on

## Follow-up questions

- Does a larger embedding dimension guarantee better retrieval? No; training objective, data, domain match, and evaluation matter.
- Is cosine similarity between vectors from unrelated models meaningful? Usually not without an explicit alignment method.
- Why is order represented separately? A set of token identities cannot distinguish swapped relationships reliably.
- Does RoPE remove long-context limits? No; it is a position mechanism, not a quality guarantee at arbitrary lengths.

**🚧 Interview depth ends here.** You are done with this topic when you can answer the ❓ question above *aloud in about 60 seconds*: key takeaway + one example + one failure mode. Rate yourself on the recall card. Saw an unfamiliar term? Click the dotted term for a one-line definition, or press P to park it. Don't open a new tab.

<a id="llm-transformer"></a>

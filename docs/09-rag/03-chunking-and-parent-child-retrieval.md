---
title: "Chunking and parent-child retrieval"
original_id: "7.3"
part: "09-rag"
priority: P0
status: todo
last_verified: ""
tags: []
---

# Chunking and parent-child retrieval

## Interview question

“How would you decide chunk size and overlap?”

## Key takeaway

Choose chunks around answerable units. Evaluate boundary errors and deduplicate overlapping evidence.

🧩 Understand it

## Concept

A chunk is the unit being retrieved, not necessarily the unit shown to the model. Chunking balances a precise search target against enough context to interpret it.

## How it works

**Fixed-size chunking** splits by a measured budget, preferably tokens when model limits matter. Overlap preserves some boundary context, but creates duplicates and extra embedding/storage work. Character count is only an approximation of tokens.

**Recursive chunking** tries larger structural separators first—section, paragraph, sentence—and falls back to smaller units when a section exceeds the budget. It is a practical baseline because it respects structure without requiring another model.

**Semantic chunking** proposes boundaries based on changes in meaning, often using adjacent sentence embeddings. It can help mixed-topic prose, but thresholds vary by corpus and short sentences can produce unstable boundaries. “Semantic” is not a quality guarantee.

**Parent-child retrieval** indexes smaller child units and expands matches into larger parent units for generation. Retrieval stays focused while the model receives definitions, exceptions and nearby steps. Deduplicate parent expansions and cap their combined token size. Sometimes adjacent chunks are enough; retrieving an entire 30-page parent defeats the purpose.

Track content position so that you can restore document order after selection. Tables and code blocks may need specialized splitting; repeating a table header on each chunk is often more valuable than arbitrary overlap.

## Example

A policy paragraph says “Approval is required above this limit,” but the limit is in the preceding paragraph. A small child matches the approval question. Expand to the parent subsection containing the threshold, approval role and exception. Cite the original subsection rather than presenting generated metadata as evidence.

For a first experiment, compare several chunk budgets on the same labeled questions. Hold the embedding model and retriever constant. Measure retrieval recall, prompt size and answer support. Select based on outcomes rather than a rule such as “500 tokens is always best.”

🗣️ Say it: your ~60-second answer

## Strong answer

“I would inspect document structure and the typical answer unit first. I would start with structure-aware recursive chunks and modest overlap, preserve headings, then evaluate several settings on representative questions. Small chunks can miss exceptions; large chunks can dilute retrieval and waste context. If small chunks retrieve well but answers lack context, parent-child expansion is a more targeted fix than making every chunk large.”

⚠️ Defend it: what breaks and what it costs

## Failure modes

A warning is separated from the instruction it qualifies. A code block loses indentation. Many overlapping chunks consume all top-k slots. Parent expansion exhausts the prompt budget. Changing chunking without reindexing leaves inconsistent records.

## Trade-offs

Smaller chunks increase record count and can improve localization. Larger chunks reduce records but mix topics. Semantic splitting adds ingestion cost. Parent-child retrieval adds fetches and more metadata management.

🧪 Self-test: answer these aloud before moving on

## Follow-up questions

What happens to recall when chunks overlap heavily? How do you split a table? How do you avoid counting duplicate evidence as several relevant hits?

**🚧 Interview depth ends here.** You are done with this topic when you can answer the ❓ question above *aloud in about 60 seconds*: key takeaway + one example + one failure mode. Rate yourself on the recall card. Saw an unfamiliar term? Click the dotted term for a one-line definition, or press P to park it. Don't open a new tab.

**🔬 Visual cheat sheet (optional): diagram, traps and production rules**

RAG 101 Cheat Sheet · Module 05 — Chunking & Context Expansion

### 💡 Mental Model: The Art of Cutting Knowledge at the Right Seams

Chunking resolves a fundamental tension: **embedding models need small, focused passages** so a single topic dominates the vector direction, while **LLMs need broad surrounding context** (definitions, thresholds, exceptions, table headers) to answer accurately. Cutting blindly by character count is like sawing through a blueprint every 10 inches—you sever rules from their exceptions. Modern production RAG decouples the *search unit* from the *generation unit*.

![Comparison of 5 Chunking Strategies: Fixed-Size, Recursive, Semantic, Parent-Child, and Contextual Retrieval 1. Fixed-Size + Overlap Hard token window (e.g. 512t, 64t overlap) Chunk 1 \[Tokens 1..512\] Chunk 2 \[448..960\] ⚠️ Fast & simple, but cuts sentences/tables mid-clause and duplicates overlap vectors. 2. Recursive Structure-Aware Splits by \["\\n## ", "\\n\\n", "\\n", ". "\] §4.1 Heading + Para §4.2 Code Block Intact ✅ Best default baseline: respects markdown, paragraphs & code fences with zero LLM cost. 3. Semantic Embedding Shift Cuts when cos_dist(sent_i, sent_i+1) > τ Topic A (S1..S4) ⚡ Δcos > τ Topic B (S5..S9) ⚠️ Good for unformatted transcripts, but adds embedding cost at ingest & threshold drift. 4. Parent-Child (Small-to-Big) Search 150t child → Fetch 800t parent Child C2 (150t) Parent Section (800t) Includes C1 (Limit) + C2 + C3 (Exception Clause) ✅ High search precision + complete context. Deduplicate parent_id on multi-child hits! 5. Contextual Retrieval Prefix Prepend doc/section breadcrumb before embed \[Context: Manual v9 > §6 TLS > Limit=$50k\] "Approval is required above this limit..." ✅ Solves dangling pronouns ("it", "this limit") in both BM25 and Dense Vector indexes.](../../assets/diagrams/09-rag-chunking-and-parent-child-retrieval-1.svg)

Figure 7.3A — Five canonical chunking architectures from the RAG 101 Cheat Sheet compared by boundary handling and context preservation.

| ✅ When It Shines | ⚠️ When It Struggles / Traps | 🎯 ~4-YoE Production Rule |
| --- | --- | --- |
| **Recursive + Breadcrumb Header Prefix** + **Parent-Child Expansion** provides a strong default baseline for structured enterprise documents without LLM ingestion cost; benchmark chunk sizes and recall on your target corpus. | Heavy overlap (>25%) causes 3 near-identical chunks from the same paragraph to hog top-5 slots; parent expansion without deduplication blows up token budgets. | Always prepend deterministic `[Doc Title > H1 > H2]` breadcrumbs to every chunk before embedding and BM25 indexing, and deduplicate expanded parents by `parent_id`. |

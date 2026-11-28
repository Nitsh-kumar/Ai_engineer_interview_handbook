---
title: "Self-RAG & Corrective RAG (CRAG) — self-reflective & fallback loops"
original_id: "7.12"
part: "09-rag"
priority: P1
status: todo
last_verified: ""
tags: []
---

# Self-RAG & Corrective RAG (CRAG) — self-reflective & fallback loops

**📌 Priority P1 / Optional Specialist Depth:** Master the P0 core foundations first. Study the full internals below when interviewing for roles involving self-hosted GPU serving, fine-tuning, voice/vision pipelines, or advanced multi-hop RAG architectures; otherwise focus on the high-level trade-offs and when-to-use boundaries.

## Interview question

“Why is Corrective RAG's decision to discard low-scoring chunks so effective at reducing hallucinations?”

## Key takeaway

Never feed known-bad retrieval results into generation; grade candidate quality first, strip distractors, and cap corrective retries to a single bounded pass.

🧩 Understand it

## Concept

**Corrective RAG (CRAG)** (Yan et al., 2024) addresses what happens when initial retrieval returns poor or noisy candidates. Instead of passing irrelevant chunks to the generator, a retrieval evaluator classifies the candidate set into `Correct`, `Ambiguous`, or `Incorrect`. **Self-RAG** (Asai et al., 2023) introduces on-demand retrieval and self-reflection critiques (`Retrieve`, `IsRel`, `IsSup`, `IsUse`) so the system decides whether retrieval is needed and verifies whether every generated claim is entailed by the passage.

## How it works

In production engineering, we rarely deploy a custom-trained Self-RAG weight checkpoint; instead, we implement the **CRAG + Self-Reflection state machine** using calibrated cross-encoder scores and structured outputs:

1. **Evaluate Retrieval Quality:** Score retrieved candidates with a cross-encoder reranker or fast classifier.
2. **Branch Routing:**
  
  - **`Correct` (top candidates exceed upper confidence threshold `τ<sub>high</sub>`):** Apply sentence-level knowledge refinement (filter out unrelated boilerplate paragraphs) and synthesize the answer.
  - **`Ambiguous` (scores fall between `τ<sub>low</sub>` and `τ<sub>high</sub>`):** Keep the partial hits AND trigger a targeted query rewrite / broader metadata search to fill the missing gap.
  - **`Incorrect` (all candidates fall below `τ<sub>low</sub>`):** **Purge all noisy chunks from context** so they cannot mislead the LLM, run one rewritten fallback search (or authorized external search if policy permits), and abstain cleanly if still unsupported.

## Example

```python
from enum import Enum

class RetrievalGrade(str, Enum):
    CORRECT = "correct"
    AMBIGUOUS = "ambiguous"
    INCORRECT = "incorrect"

def classify_crag_route(rerank_scores: list[float], tau_high: float = 0.72, tau_low: float = 0.35) -> RetrievalGrade:
    if not rerank_scores or max(rerank_scores) < tau_low:
        return RetrievalGrade.INCORRECT
    if max(rerank_scores) >= tau_high:
        return RetrievalGrade.CORRECT
    return RetrievalGrade.AMBIGUOUS
```

🗣️ Say it: your ~60-second answer

## Strong answer

“LLMs are highly susceptible to distractor passages that share superficial vocabulary with the question—for example, a chunk about version 8 certificate renewal when the user asked about version 9. When irrelevant chunks are left in the prompt, the model often blends them with parametric memory or misattributes them. CRAG explicitly gates context admission: when the evaluator grades retrieval as `Incorrect`, it strips those distractor chunks before generation and either performs a bounded query rewrite or abstains. That turns a silent fabrication into a controlled fallback.”

⚠️ Defend it: what breaks and what it costs

## Failure modes

Web fallback leaks confidential enterprise terminology in the search query to a third-party search engine. Miscalibrated thresholds reject valid niche chunks. Unbounded retry loops cause 15-second timeouts.

## Trade-offs

CRAG improves precision and abstention reliability at the cost of extra evaluator scoring and conditional retry latency on low-confidence queries.

🧪 Self-test: answer these aloud before moving on

## Follow-up questions

Can an enterprise assistant safely fall back to public web search on an `Incorrect` grade? How do you calibrate `τ<sub>low</sub>` and `τ<sub>high</sub>`? How do you cap tail latency when a fallback loop triggers?

**🚧 Interview depth ends here.** You are done with this topic when you can answer the ❓ question above *aloud in about 60 seconds*: key takeaway + one example + one failure mode. Rate yourself on the recall card. Saw an unfamiliar term? Click the dotted term for a one-line definition, or press P to park it. Don't open a new tab.

**🔬 Visual cheat sheet (optional): diagram, traps and production rules**

RAG 101 Cheat Sheet · Module 11 & 12 — Self-RAG & Corrective RAG (CRAG)

### 💡 Mental Model: Giving Your Pipeline a Fact-Checker & Emergency Fallback Before Speaking

Standard naive RAG is "fire-and-forget": whatever Top-5 chunks come back from the vector store are blindly stuffed into the prompt, even if all 5 chunks are irrelevant garbage. **Corrective RAG (CRAG)** places a lightweight **Retrieval Evaluator** right after retrieval to grade candidate relevance into three routing branches (`Correct`, `Ambiguous`, `Incorrect`) and triggers query rewriting or external fallback search before generation. **Self-RAG** extends critique into generation itself, scoring every generated segment for `IsRel` (relevant), `IsSup` (supported by evidence), and `IsUse` (useful).

![Corrective RAG (CRAG) 3-Way Evaluator Router and Self-RAG Reflection Loop 1. Initial Retrieve Hybrid Top-K Internal Corpus 2. CRAG Evaluator Cross-Encoder / Judge Grades each chunk against Query Q ✅ CORRECT (High Confidence) Decompose-then-Recompose: Strip irrelevant sentences; keep facts ⚠️ AMBIGUOUS (Partial Match) Refine Partial Internal Chunks + Broadened Rewrite / Secondary Search 🚫 INCORRECT (Zero Relevant Hits) Discard Noisy Chunks Completely! Rewrite Query → Approved Fallback / Abstain 3. Self-RAG Reflection Gate \[IsRel\] Does passage fit Q? \[IsSup\] Fully / Partially / No \[IsUse\] Completeness Rubric Hard Budget Invariant: max_corrective_retries = 1 (Never allow unbounded rewrite loops in request path!)](../../assets/diagrams/09-rag-self-rag-and-corrective-rag-crag-self-reflective-and-fallback-loops-1.svg)

Figure 7.12A — Corrective RAG (CRAG) 3-way evaluator routing combined with Self-RAG support reflection.

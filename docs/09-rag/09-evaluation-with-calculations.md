---
title: "Evaluation with calculations"
original_id: "7.9"
part: "09-rag"
priority: P0
status: todo
last_verified: ""
tags: []
---

# Evaluation with calculations

## Interview question

“How would you show that a new retrieval strategy is better?”

## Key takeaway

Measure the layer you changed and the end result. Preserve difficult slices and critical failures instead of collapsing everything into one score.

🧩 Understand it

## Concept

Evaluate retrieval, generation and end-to-end usefulness separately. A score is meaningful only with a defined unit, denominator, dataset and annotation policy.

## How it works

Build representative cases with questions, authorized corpus/version, relevant evidence, expected answer points and whether abstention is correct. Include exact codes, paraphrases, multi-document questions, stale policies, unanswerable questions and malicious source content. Split by source or time when possible to avoid testing near-duplicates of tuning examples.

For retrieval, label the evaluation unit: chunk, document or evidence fact. Overlapping chunks should not inflate success. **Precision@k** measures relevant retrieved units divided by k when k slots are returned; declare handling of short lists. **Recall@k** measures retrieved relevant units divided by all labeled relevant units. **MRR** averages reciprocal rank of the first relevant result. **nDCG** rewards ranking highly useful evidence near the top, with an explicitly declared gain formula.

For generation, **groundedness** asks whether evidence supports claims; **correctness** asks whether claims match trusted truth; **relevance** asks whether the answer addresses the question; **completeness** checks required points. An answer may be grounded in an obsolete document yet incorrect today. Generic overlap scores can penalize correct paraphrases and reward fluent wrong answers.

## Example

Assume the relevant chunks are `{A,C,F}`. The five retrieved chunks are `[B,A,D,C,E]`. Precision@5 is `2/5 = 0.40`; recall@5 is `2/3 ≈ 0.667`; first relevant rank is 2, so reciprocal rank is `1/2 = 0.50`. Across three questions with first relevant ranks 1, 2 and none, MRR is `(1 + 0.5 + 0)/3 = 0.50`.

For binary relevance and `DCG = Σ rel_i/log2(i+1)`, this list's DCG@5 is `1/log2(3) + 1/log2(5) ≈ 1.062`. The ideal list has three relevant chunks first, giving IDCG `1 + 1/log2(3) + 1/log2(4) ≈ 2.131`. nDCG@5 is about `0.498`. Declaring the gain formula matters because graded relevance often uses `2^rel - 1` instead.

If an answer has five checkable claims and four are supported, a simple claim-support rate is 80%. It is not automatically a framework's named “faithfulness” score. If two of three required answer points appear, completeness is 2/3 under an equal-weight rubric. A high support rate can still hide an omitted critical warning.

🗣️ Say it: your ~60-second answer

## Strong answer

“I would freeze a representative labeled set and compare the baseline and candidate using the same corpus, permissions and model configuration. I would measure evidence recall and ranking, then answer correctness, support, abstention, p95 latency and cost. I would inspect results by query category and manually review disagreements. A higher average can hide regressions on exact IDs or restricted content.”

⚠️ Defend it: what breaks and what it costs

## Failure modes

Synthetic questions mirror document wording too closely. Judges prefer longer answers. An evaluation model sees injected instructions. Training and test cases overlap. Averages hide a severe tenant leak or safety-critical omission.

## Trade-offs

Human labels are expensive but anchor quality. Automated judges scale subjective checks, yet need human calibration, fixed rubrics and version tracking. Compare confidence intervals or paired cases when differences are small.

🧪 Self-test: answer these aloud before moving on

## Follow-up questions

What if relevance labels are incomplete? How do you calibrate an LLM judge? What if the new model improves correctness but doubles cost?

**🚧 Interview depth ends here.** You are done with this topic when you can answer the ❓ question above *aloud in about 60 seconds*: key takeaway + one example + one failure mode. Rate yourself on the recall card. Saw an unfamiliar term? Click the dotted term for a one-line definition, or press P to park it. Don't open a new tab.

**🔬 Visual cheat sheet (optional): diagram, traps and production rules**

RAG 101 Cheat Sheet · Module 16 — RAG Evaluation & The RAG Triad

### 💡 Mental Model: The RAG Triad — Isolating Retrieval Failures from Generation Hallucinations

You cannot improve a RAG system with a single "vibe check" score. The **RAG Triad** (popularized by TruLens / RAGAS) evaluates the three vertices of every RAG turn—**Query**, **Retrieved Context**, and **Generated Response**—plus deterministic ranking metrics (`Recall@K`, `MRR`, `nDCG@K`) against golden ground-truth evidence.

![The RAG Triad: Context Relevance, Groundedness (Faithfulness), and Answer Relevance + Golden Truth 1. USER QUERY (Q) "Can v9 use legacy certs?" 2. RETRIEVED CONTEXT (C) Top-K Chunks \[S1..Sk\] (Retriever Output) 3. GENERATED ANSWER (A) Synthesized Claims + \[S1\] (Generator Output) Edge 1: Context Relevance Precision@K / Signal-to-Noise Edge 2: Answer Relevance Did A directly answer Q? Edge 3: Faithfulness Supported Claims / Total Claims DETERMINISTIC + GOLDEN TRUTH FORMULAS 1. Recall@K = |Retrieved_K ∩ Golden| / |Golden| Did the retriever find all required facts? 2. MRR = (1/|Q|) · Σ (1 / rank_first_relevant) How high is the first golden hit ranked? 3. nDCG@K = DCG@K / IDCG@K DCG@K = Σ rel_i / log2(i + 1) (order-sensitive) 4. Faithfulness = |Supported Claims| / |Claims| Catches hallucinated statements not in Context C. 5. Answer Correctness vs Ground Truth Catches answers faithful to an obsolete v8 doc!](../../assets/diagrams/09-rag-evaluation-with-calculations-1.svg)

Figure 7.9A — The RAG Triad (Context Relevance, Faithfulness/Groundedness, Answer Relevance) paired with Reference-Based Retrieval Metrics.

Runnable Python Reference Implementation — Retrieval & Faithfulness Evaluator:

```python
import math
from typing import Sequence

def evaluate_retrieval(retrieved_ids: Sequence[str], golden_ids: set[str], k: int = 5) -> dict[str, float]:
    top_k = list(dict.fromkeys(retrieved_ids[:k]))  # deduplicate preserving rank order
    hits = [1 if cid in golden_ids else 0 for cid in top_k]
    precision_at_k = sum(hits) / k if k else 0.0
    recall_at_k = sum(hits) / len(golden_ids) if golden_ids else 0.0
    rr = next((1.0 / (idx + 1) for idx, h in enumerate(hits) if h == 1), 0.0)
    dcg = sum(rel / math.log2(idx + 2) for idx, rel in enumerate(hits))
    ideal_hits = [1] * min(len(golden_ids), k)
    idcg = sum(rel / math.log2(idx + 2) for idx, rel in enumerate(ideal_hits))
    return {
        f"precision@{k}": round(precision_at_k, 4),
        f"recall@{k}": round(recall_at_k, 4),
        "reciprocal_rank": round(rr, 4),
        f"ndcg@{k}": round(dcg / idcg, 4) if idcg > 0 else 0.0,
    }
```

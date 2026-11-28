---
title: "Logits, Probabilities and Sampling"
original_id: "6.5"
part: "06-llm-internals-inference"
priority: P0
status: todo
last_verified: ""
tags: []
---

# Logits, Probabilities and Sampling

## Interview question

“What exactly does temperature change?”

## Key takeaway

Decoding controls select among continuations. Correctness still requires evidence, validation, and task-level evaluation.

🧩 Understand it

## Concept

Logits are unnormalized scores over the next-token vocabulary. Softmax converts scores into a probability distribution. These probabilities describe the model's next-token preference under its current context, not the probability that a completed statement is factually correct.

Greedy decoding selects the highest-scoring allowed token. Sampling draws from a distribution, potentially after temperature adjustment and filtering. The decoding configuration changes which continuation is selected; it does not add missing evidence or change the model's learned weights. [Generation strategies](https://huggingface.co/docs/transformers/en/generation_strategies).

## How it works

For positive temperature T, the sampler uses softmax of logits divided by T. A lower T sharpens relative probabilities; a higher T flattens them. If two logits differ by 2, their probability ratio before other filters is `exp(2/T)`: about 7.4 at T=1 and 54.6 at T=0.5. Temperature affects alternatives through their score differences, not by applying a percentage of “creativity.”

Top-k retains a fixed number of highest-probability candidates. Top-p retains a smallest high-probability set whose cumulative mass reaches the chosen threshold, then samples from the renormalized set. For probabilities `[0.60, 0.25, 0.10, 0.05]`, top-k=2 retains the first two; top-p=0.90 retains the first three. Provider parameter combinations and processing order are implementation-specific.

Repetition or frequency penalties modify scores to discourage repeats, with differing definitions across systems. Stop conditions may include an end-of-sequence token, output-token limit, stop text, a completed tool call, or cancellation. Always inspect finish reasons: a JSON-looking response cut off by the length limit is not a successful extraction. [Generation configuration](https://huggingface.co/docs/transformers/en/main_classes/text_generation).

## Example

Suppose a source contains invoice total ₹4,800, but the model's highest-scoring answer is ₹4,000 because it misread a table. Greedy decoding can produce the same incorrect number repeatedly. Increasing temperature may produce varying wrong totals. The fix is better extraction context, calculation tooling, and validation against source values.

For structured output, constrained decoding can restrict the next-token set to continuations compatible with a supported schema or grammar. This improves syntactic validity. It does not establish that `amount: 4000` matches the invoice, that the requested account belongs to the current tenant, or that a tool call is authorized. Keep schema validation, semantic validation, and authorization as separate checks.

A practical extraction evaluation should therefore measure at least parse validity, required-field completeness, exact identifier accuracy, normalized numeric accuracy, unsupported-field rate, and appropriate missing-value behavior. Repeat representative cases when comparing sampling settings; one attractive answer is not evidence of improved reliability.

🗣️ Say it: your ~60-second answer

## Strong answer

“It rescales next-token logits before softmax, where the model and API support the parameter. Lower temperature concentrates probability on higher-scoring candidates; higher temperature spreads it. It changes sampling variability, not knowledge or factual correctness. Temperature zero is commonly implemented as greedy selection, but exact reproducibility can still depend on provider infrastructure and configuration. I would validate the output and use task evaluations rather than treat temperature as a correctness control.”

⚠️ Defend it: what breaks and what it costs

## Failure modes

Aggressive penalties can corrupt repeated legal names, code syntax, or valid duplicate values. Tight output limits can truncate required fields. Broad sampling can increase variability where exact extraction matters. Extremely narrow sampling can repeatedly choose a plausible but wrong path. A fixed seed, where supported, should be treated as a reproducibility aid with documented limits, not a durable guarantee across model changes.

## Trade-offs

Sampling can improve diversity for brainstorming or candidate generation. Stable decoding helps regression analysis and reduces unwanted variation for extraction. Changing temperature and top-p together makes diagnosis harder; vary one setting at a time against a frozen dataset. Multiple candidates can improve coverage but multiply tokens and require a trustworthy selection or verification step.

🧪 Self-test: answer these aloud before moving on

## Follow-up questions

- Temperature versus top-p? Temperature reshapes relative weights; top-p removes the low-probability tail dynamically.
- Why can identical requests differ? Sampling, numerical execution differences, backend changes, and unpinned model configurations can contribute.
- Should extraction always use temperature zero? Prefer a stable supported configuration, then evaluate; some models restrict sampling controls.
- Does valid JSON mean a correct answer? No; syntactic validity and semantic accuracy are different properties.

**🚧 Interview depth ends here.** You are done with this topic when you can answer the ❓ question above *aloud in about 60 seconds*: key takeaway + one example + one failure mode. Rate yourself on the recall card. Saw an unfamiliar term? Click the dotted term for a one-line definition, or press P to park it. Don't open a new tab.

**🔬 Visual cheat sheet (optional): diagram, traps and production rules**

VISUAL CHEAT SHEET **The Decoding Funnel — Logits → Temperature → Top-K → Top-P (Nucleus)**

**💡 Mental Model:** Think of decoding as a **three-stage water filtration funnel** applied at every single generated token step:   
1. **Temperature (*T*)** reshapes the terrain before softmax (z<sub>i</sub> / T): T → 0 freezes the highest peak into a needle (deterministic greedy); T > 1 melts the peaks into a flat puddle.   
2. **Top-K** acts as a rigid guillotine keeping at most *K* candidates—which fails when the distribution is either super sharp (lets K-1 garbage tokens in) or super flat (cuts off valid synonyms).   
3. **Top-P (Nucleus)** acts as a **dynamic dam**: it sorts tokens descending by probability and keeps only the minimal prefix whose cumulative mass reaches *P* (e.g., 0.90), automatically shrinking to 1–2 tokens on confident syntax (`":"`) and expanding on creative phrasing.

![Logits to Softmax Temperature, Top-K, and Top-P Nucleus Sampling Funnel](../../assets/diagrams/06-llm-internals-inference-logits-probabilities-and-sampling-1.svg)

Figure 6.3: Next-token sampling funnel showing grammar logit masking, temperature scaling, Top-P nucleus truncation, and probability renormalization.

### ✅ When It Shines

- **Low Temp (T ∈ [0.0, 0.2]):** Extraction, SQL/code generation, classification, and tool-call JSON payloads where variance is a bug.
- **Constrained Logit Masking (FSM):** Compiles Pydantic/JSON schemas into a state machine that masks illegal next tokens to -∞ with near-zero latency overhead.

### ⚠️ When It Struggles / Traps

- **Why T=0 is still non-deterministic on GPUs:** Dynamic batching changes floating-point reduction order in matrix kernels (`atomicAdd`), flipping tight top-2 ties.
- **Tuning both `temperature` and `top_p` aggressively:** High *T* + high `top_p` lets low-probability hallucination tokens leak through the tail.

### 🎯 ~4-YoE Production Rule

- **Tune `temperature` OR `top_p`, not both:** Set T=0 for deterministic extraction/tool calls; set T=0.6–0.8, top<sub>p</sub>=0.95 for user-facing synthesis.
- **Use Logprobs for calibration:** Inspect `logprobs` on classification/routing tokens (exp(logprob)) to trigger human fallback when confidence drops below threshold.

<a id="llm-context"></a>

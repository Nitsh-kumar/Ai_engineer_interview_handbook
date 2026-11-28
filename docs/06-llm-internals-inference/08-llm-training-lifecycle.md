---
title: "LLM Training Lifecycle"
original_id: "6.8"
part: "06-llm-internals-inference"
priority: P0
status: todo
last_verified: ""
tags: []
---

# LLM Training Lifecycle

## Interview question

“What is the difference between pretraining, instruction tuning, and RLHF?”

## Key takeaway

Know what each training stage tries to improve, then evaluate the deployed model's actual behavior. Training history is context for selection, not proof of application correctness.

🧩 Understand it

## Concept

A practical training lifecycle distinguishes broad capability learning, instruction-following adaptation, preference optimization, and evaluation. The exact recipe varies across model families. Do not infer a proprietary model's complete training process from its chat interface or assume all providers follow one fixed three-stage sequence.

Pretraining learns patterns from large datasets. For a causal text model, the central objective is next-token prediction. Instruction tuning uses task-and-response examples to improve instruction-following behavior. Preference optimization changes which responses the model tends to favor. Evaluation determines whether those changes help the intended tasks and preserve important capabilities.

## How it works

During next-token training, the model predicts a token distribution from earlier tokens; loss compares that distribution with the observed next token. Updating weights across many examples develops useful language and task capabilities. Predicting plausible text does not guarantee truth, current knowledge, or adherence to an application's permissions.

Supervised fine-tuning trains on examples of desired behavior: a request and a suitable response, potentially including tool interactions. The examples teach response patterns and task behavior. Preference data instead compares alternatives. In a classic RLHF pipeline, ranked responses train a reward model and reinforcement learning adjusts the policy using that reward. [InstructGPT](https://arxiv.org/abs/2203.02155). DPO directly optimizes from preferred and dispreferred responses without the separate explicit reward-model-and-RL loop used in that recipe. [DPO](https://arxiv.org/abs/2305.18290). These are representative approaches, not a complete list of current post-training methods.

After each material change, evaluate on held-out examples, domain cases, unsafe or adversarial inputs, formatting/tool-use tasks, and operational metrics. Training loss is not a substitute for application success. Keep evaluation data separate from adaptation data; near-duplicate leakage can make the model appear more capable than it is on new cases.

## Example

A company wants consistent support-ticket classification. First establish a prompt baseline with a fixed label schema and representative evaluation set. If failures mainly reflect missing product knowledge, supply authorized current evidence through retrieval. If failures reflect a stable classification boundary and enough high-quality examples exist, supervised adaptation may help. Evaluate class-specific precision/recall, rare categories, abstention, latency, and cost rather than just overall accuracy.

For a hosted-model consumer, useful questions are: Is this a base or instruction-tuned model? What tasks and languages were evaluated? What context and output features are supported? What data handling and fine-tuning controls exist? What changes when the provider upgrades the deployment? Public model cards can answer some questions; proprietary training details may remain undisclosed.

🗣️ Say it: your ~60-second answer

## Strong answer

“Pretraining builds broad capabilities, commonly through next-token prediction for causal language models. Instruction tuning uses demonstrations of desired request-response behavior. Preference optimization, including RLHF-style methods, uses comparisons or feedback to favor some outputs over others. The stages influence different aspects of behavior and can be combined in varied recipes. None guarantees factual correctness, so I would evaluate the chosen model on the application's real task and failure cases.”

⚠️ Defend it: what breaks and what it costs

## Failure modes

Training on incorrect demonstrations teaches consistent errors. A narrow dataset can reduce performance on other tasks. Preference labels can favor confident, verbose, or agreeable answers without improving correctness. Using production customer data without suitable authorization and handling controls creates privacy problems. Reporting benchmark scores without checking domain and language coverage can lead to a poor model choice.

## Trade-offs

Adaptation can improve stable recurring behavior and reduce instruction length, but it adds dataset creation, training cost, release management, and regression work. Prompting is faster to change; retrieval keeps external evidence updateable; fine-tuning changes weights. These approaches can complement one another. Start with a measured baseline and choose an intervention that matches the observed error, not whichever training technique sounds most advanced.

🧪 Self-test: answer these aloud before moving on

## Follow-up questions

- Does normal chat retrain the model immediately? Usually not; context changes are distinct from weight updates and provider data policies.
- Is SFT a reliable way to insert a frequently changing price list? No; use an authoritative data source or retrieval.
- Can preference optimization introduce regressions? Yes; optimization can improve judged preferences while harming another capability or overfitting the feedback distribution.
- Why evaluate after fine-tuning? Better training fit can coexist with poorer generalization, safety, or format behavior.

**🚧 Interview depth ends here.** You are done with this topic when you can answer the ❓ question above *aloud in about 60 seconds*: key takeaway + one example + one failure mode. Rate yourself on the recall card. Saw an unfamiliar term? Click the dotted term for a one-line definition, or press P to park it. Don't open a new tab.

**🔬 Visual cheat sheet (optional): diagram, traps and production rules**

VISUAL CHEAT SHEET **The 4-Stage LLM Training Pipeline — From Raw Internet Predictor to Aligned Reasoner**

**💡 Mental Model:** Building a frontier LLM is like training a surgeon:   
1. **Pretraining** is reading the entire medical library (trillions of tokens via self-supervised next-token prediction)—creates a brilliant erudite base model that completes text (`"Question: ... \nQuestion 2:"`) rather than answering it.   
2. **Supervised Fine-Tuning (SFT)** is clinical residency on curated `(instruction, response)` demonstrations—teaches the chat template, tool-calling format, and helpfulness persona.   
3. **Preference Alignment (DPO / RLHF)** is senior board review comparing `(chosen vs rejected)` responses—suppresses toxic/sycophantic habits and sharpens style.   
4. **RLVR / GRPO (Verifiable Rewards)** is practicing thousands of math/code problems with unit-test graders—teaches multi-step reasoning, backtracking, and self-correction.

![Four-Stage LLM Training Lifecycle: Pretraining, SFT, DPO/RLHF, and GRPO Verifiable RL](../../assets/diagrams/06-llm-internals-inference-llm-training-lifecycle-1.svg)

Figure 6.6: The four stages of modern LLM training—from trillion-token pretraining to SFT, DPO/PPO preference alignment, and GRPO verifiable reinforcement learning.

### ✅ When It Shines

- **SFT for Format & Style:** 5,000 surgical, high-quality examples teach domain tone, strict JSON schemas, and proprietary DSLs cleanly.
- **DPO over PPO for Enterprise Teams:** Eliminates training a separate Reward Model and online RL critic—optimizing preferences directly via supervised cross-entropy on `(prompt, chosen, rejected)` triples.

### ⚠️ When It Struggles / Traps

- **Fine-Tuning for Dynamic Facts (Anti-Pattern):** SFT on new documents causes catastrophic forgetting and hallucinates outdated numbers when facts change tomorrow.
- **Reward Hacking & Sycophancy:** Over-optimizing human preference scores without a β · *D*<sub>KL</sub>(π<sub>θ</sub> ∥ π<sub>ref</sub>) anchor makes models overly verbose and agreeable to false user premises.

### 🎯 ~4-YoE Production Rule

- **RAG for Knowledge, SFT/DPO for Behavior:** Use RAG when the model lacks *facts*; use SFT/DPO when the model fails *format, latency/cost compression, or domain routing rules*.
- **Mask prompt loss in SFT:** Always compute cross-entropy loss *only on assistant completion tokens* (`labels = -100` on user/system tokens) so the model doesn't waste capacity memorizing user questions.

## Sources for 6.1–6.8

- [Hugging Face: Tokenization algorithms](https://huggingface.co/docs/transformers/en/tokenizer_summary) and [Tokenizer API](https://huggingface.co/docs/transformers/en/main_classes/tokenizer) — encoding pipelines and tokenizer-specific behavior.
- [Vaswani et al.: Attention Is All You Need](https://arxiv.org/abs/1706.03762) — original attention/transformer architecture; newer decoder designs vary.
- [Su et al.: RoFormer](https://arxiv.org/abs/2104.09864) — rotary position representation.
- [Hugging Face: Text generation](https://huggingface.co/docs/transformers/en/llm_tutorial), [generation strategies](https://huggingface.co/docs/transformers/en/generation_strategies), and [generation configuration](https://huggingface.co/docs/transformers/en/main_classes/text_generation) — generation and sampling terminology; availability varies by runtime and model.
- [Liu et al.: Lost in the Middle](https://aclanthology.org/2024.tacl-1.9/) — empirical long-context positional sensitivity; not a universal performance claim for all current models.
- [Hugging Face: Caching](https://huggingface.co/docs/transformers/v4.50.0/en/cache_explanation) and [cache strategies](https://huggingface.co/docs/transformers/en/kv_cache) — KV reuse and implementation trade-offs; the explanation link is intentionally versioned.
- [Ouyang et al.: InstructGPT](https://arxiv.org/abs/2203.02155) and [Rafailov et al.: DPO](https://arxiv.org/abs/2305.18290) — representative post-training approaches.

Source audit: primary papers and official framework documentation were checked through web retrieval on 15 October 2026. Numerical vocabulary IDs, budgets, token probability distributions, and cache-sizing configurations are explicitly illustrative. No live hosted-provider quota, pricing, context-size, or caching-discount claim is made here. The tokenizer example requires package/network access and was not executed in this authoring environment. Exact proprietary training recipes and guaranteed reproducibility of hosted deployments cannot be independently established from these public sources.

<a id="llm-prompting"></a>

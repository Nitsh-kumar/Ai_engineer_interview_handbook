---
title: "Practical Fine-Tuning (PEFT / LoRA / QLoRA) & Model Distillation Pipelines"
original_id: "6.23"
part: "06-llm-internals-inference"
priority: P1
status: todo
last_verified: ""
tags: []
---

# Practical Fine-Tuning (PEFT / LoRA / QLoRA) & Model Distillation Pipelines

**📌 Priority P1 / Optional Specialist Depth:** Master the P0 core foundations first. Study the full internals below when interviewing for roles involving self-hosted GPU serving, fine-tuning, voice/vision pipelines, or advanced multi-hop RAG architectures; otherwise focus on the high-level trade-offs and when-to-use boundaries.

## Interview question

“Why is Matrix *B* initialized to zero and Matrix *A* initialized to Gaussian in LoRA? What happens if both are zero or both are random Gaussian, and how do you choose rank *r* and α?”

## Key takeaway

Use Teacher → Verifier → QLoRA Student distillation across all linear layers to compress slow, expensive frontier prompts into sub-200ms 8B production models.

🧩 Understand it

## Concept

**Parameter-Efficient Fine-Tuning (PEFT)** adapts pretrained LLMs to downstream tasks without updating all billions of base parameters. The dominant industrial method is **LoRA (Low-Rank Adaptation)**, based on the hypothesis that weight updates during task adaptation have a low "intrinsic rank." Instead of updating W<sub>0</sub> ∈ ℝ<sup>d × k</sup> directly, LoRA freezes W<sub>0</sub> and parameterizes the update Δ W as a low-rank product:

$*h* = *W*<sub>0</sub>*x* + Δ*W**x* = *W*<sub>0</sub>*x* + (α/*r*)*B**A**x*, where *A* ∈ ℝ<sup>*r*×*k*</sup>, *B* ∈ ℝ<sup>*d*×*r*</sup>, *r* ≪ min(*d*, *k*)$

**QLoRA** extends LoRA by quantizing the frozen base weights W<sub>0</sub> to 4-bit **NormalFloat (`NF4`)** with *double quantization* (quantizing the quantization scales themselves) and *paged optimizers* (offloading optimizer spikes to CPU RAM via unified memory), allowing a 70B model to be fine-tuned on a single 48GB–80GB GPU while keeping the LoRA adapters A, B in `BF16`.

## How it works

- **Initialization for Zero Initial Perturbation:** Matrix *A* is initialized with random Gaussian noise N(0, σ<sup>2</sup>) (or Kaiming uniform), while Matrix *B* is initialized to **exact zeros (0)**. Consequently, at training step 0, Δ W = B A = 0, guaranteeing the model starts identically to the pretrained base checkpoint without disturbing learned representations.
- **Role of Scaling Factor (α / r):** Scaling the adapter output by α / r decouples the choice of rank *r* from the learning rate sensitivity—when you double *r* from 16 to 32, α / r automatically normalizes the magnitude of activation updates so you don't need to retune the learning rate from scratch.
- **DoRA (Weight-Decomposed Low-Rank Adaptation):** Decomposes pre-trained weights into magnitude vectors *m* and directional matrices V / |V|<sub>c</sub>, applying LoRA only to directional updates—often closing the final small gap between LoRA and full fine-tuning.
- **Knowledge Distillation Pipeline:** In enterprise production, labeled data is scarce. Teams use a slow, expensive Teacher LLM (with full few-shot prompts and reasoning chains) to generate candidate outputs over thousands of unlabeled historical inputs, filter those candidates using deterministic verifiers (JSON schema checks, unit tests, SQL execution, and entailment judges), and fine-tune a compact 7B–8B Student model via QLoRA/SFT + DPO.

## Example

Production QLoRA fine-tuning setup using HuggingFace `peft` and `trl` (`SFTTrainer`) targeting all linear layers with completion-only loss masking:

```python
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig
from peft import LoraConfig, get_peft_model, prepare_model_for_kbit_training
from trl import SFTTrainer, SFTConfig, DataCollatorForCompletionOnlyLM

model_id = "Qwen/Qwen2.5-7B-Instruct"
bnb_config = BitsAndBytesConfig(
    load_in_4bit=True,
    bnb_4bit_quant_type="nf4",           # Information-theoretically optimal for normal weights
    bnb_4bit_use_double_quant=True,      # Quantizes scale constants to save ~0.37 bits/param
    bnb_4bit_compute_dtype=torch.bfloat16,
)

tokenizer = AutoTokenizer.from_pretrained(model_id)
model = AutoModelForCausalLM.from_pretrained(model_id, quantization_config=bnb_config, device_map="auto")
model = prepare_model_for_kbit_training(model)

lora_config = LoraConfig(
    r=16,
    lora_alpha=32,                       # Standard 2x rank scaling
    lora_dropout=0.05,
    bias="none",
    task_type="CAUSAL_LM",
    target_modules="all-linear",         # Adapts Q,K,V,O + SwiGLU gate,up,down projections
)

# Mask out user prompt tokens so loss is only computed on assistant responses
collator = DataCollatorForCompletionOnlyLM(
    response_template="<|im_start|>assistant\n",
    tokenizer=tokenizer,
)
```

🗣️ Say it: your ~60-second answer

## Strong answer

“Initializing B = 0 and A ~ N(0, σ<sup>2</sup>) ensures that Δ W = B A = 0 at step 0, so the fine-tuning run starts from the exact pretrained model behavior without injecting random noise into deep residual layers, while still allowing non-zero gradients ((∂*L* / ∂*B*) = (∂*L* / ∂*h*)(*A**x*)<sup>T</sup> ≠ 0) to flow immediately on the first backward pass. If both *A* and *B* were initialized to zero, reachability breaks—reachability reaches a saddle point where both gradients (∂*L* / ∂*A*) and (∂*L* / ∂*B*) are zero and nothing learns. If both were random Gaussian, Δ W would inject large initial noise that destabilizes pre-trained representations. For task adaptation and distillation, r ∈ {16, 32} with α = 2r applied to all linear layers (`q, k, v, o, gate, up, down`) is the sweet spot; increasing *r* to 128+ rarely improves narrow task accuracy and risks overfitting on small datasets.”

⚠️ Defend it: what breaks and what it costs

## Failure modes

Fine-tuning without masking prompt tokens causes the model to overfit on user phrasing. Merging a QLoRA adapter directly into 4-bit quantized weights degrades precision—always reload the base model in `BF16` on CPU/GPU before calling `merge_and_unload()`, then quantize the merged model to FP8/AWQ for serving.

## Trade-offs

QLoRA reduces training VRAM by ~70% compared to 16-bit LoRA, but increases training step wall-clock time by ~25–35% due to on-the-fly NF4 dequantization during forward and backward passes.

🧪 Self-test: answer these aloud before moving on

## Follow-up questions

- When should you merge LoRA weights (`merge_and_unload()`) vs keep them separate? Merge when deploying a single dedicated model to eliminate the small dual-GEMM latency overhead; keep them separate as dynamic adapters in vLLM when serving multiple specialized tasks or tenants from one shared base model in GPU memory.
- Should you include `embed_tokens` and `lm_head` in `modules_to_save`? Only when adding new special/domain tokens to the tokenizer vocabulary; otherwise keep embeddings frozen to avoid massive adapter checkpoints.

**🚧 Interview depth ends here.** You are done with this topic when you can answer the ❓ question above *aloud in about 60 seconds*: key takeaway + one example + one failure mode. Rate yourself on the recall card. Saw an unfamiliar term? Click the dotted term for a one-line definition, or press P to park it. Don't open a new tab.

**🔬 Visual cheat sheet (optional): diagram, traps and production rules**

VISUAL CHEAT SHEET **LoRA / QLoRA Low-Rank Adapters & Teacher → Student Distillation Flywheel**

**💡 Mental Model:** Full fine-tuning of a 70B model requires storing weights (140 GB) + gradients (140 GB) + AdamW 32-bit momentum/variance states (560 GB) = **840+ GB of VRAM**!   
**LoRA (Low-Rank Adaptation)** freezes the giant base matrix W<sub>0</sub> ∈ ℝ<sup>d × k</sup> and injects a tiny trainable "bypass valve" made of two thin matrices B ∈ ℝ<sup>d × r</sup> and A ∈ ℝ<sup>r × k</sup> where rank r ≪ d (e.g., r = 16 vs d = 4096). You train <1% of parameters, cutting optimizer memory by 99%, and at inference you can either **merge** *W* = *W*<sub>0</sub> + (α/*r*) *B* *A* for **zero latency overhead** or hot-swap dozens of tenant LoRA adapters in vLLM (`S-LoRA`) on top of one shared base model!

![LoRA Bypass Matrix Architecture and Teacher-to-Student Knowledge Distillation Pipeline](../../assets/diagrams/06-llm-internals-inference-practical-fine-tuning-peft-lora-qlora-and-model-distillation-pipelines-1.svg)

Figure 6.10: LoRA/QLoRA low-rank adapter matrices (left) and the production Teacher-to-Student synthetic distillation pipeline (right).

### ✅ When It Shines

- **Prompt Compression & Distillation:** Replaces a 3,000-token few-shot system prompt on a frontier model with a zero-shot prompt on a LoRA-tuned 8B model—slashing cost by 90%+ and TTFT by 5 ×.
- **Multi-LoRA Serving (`vLLM --enable-lora`):** Hold a single 8B/70B base model in GPU HBM and dynamically route each API request to a different tenant/task LoRA adapter (`lora_int_id`) on the fly.

### ⚠️ When It Struggles / Traps

- **Applying LoRA to W<sub>q</sub>, W<sub>v</sub> Only:** Early papers only adapted attention Query/Value matrices; modern benchmarks prove targeting **all linear layers** (`q_proj, k_proj, v_proj, o_proj, gate_proj, up_proj, down_proj`) is crucial to match full fine-tuning quality.
- **Garbage-In Synthetic Distillation:** Training a student model on unverified teacher hallucinations bakes confident errors directly into the student's weights.

### 🎯 ~4-YoE Production Rule

- **Standard Hyperparameter Recipe:** Start with `r = 16` or `32`, `lora_alpha = 2 * r` (`32` or `64`), `lora_dropout = 0.05`, `target_modules = "all-linear"`, learning rate `2e-4` (with cosine schedule), and mask prompt tokens (`DataCollatorForCompletionOnlyLM`).
- **Check provider ToS before distilling:** Verify model license permits synthetic distillation, or use permissive open-weight teachers (Llama-3.1-405B, Qwen-2.5-72B, DeepSeek-V3).

<a id="llm-reasoning-thinking-routing"></a>

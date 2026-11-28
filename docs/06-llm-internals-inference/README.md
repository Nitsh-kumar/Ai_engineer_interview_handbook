# Part 6 — LLM Internals and Inference

## About this part

This chapter provides the LLM foundations used in RAG and agent systems. Examples describe engineering choices, not your personal project experience.

<a id="llm-tokens"></a>

## Topics

- [Tokens and Tokenization](01-tokens-and-tokenization.md) — Count the actual request in the target model's units. Tokenization affects cost, capacity, retrieval chunks, and exact handling of code and identifiers. 🧩 Understand it
- [Embeddings Inside an LLM](02-embeddings-inside-an-llm.md) — Token embeddings start the LLM's computation; retrieval embeddings support search. Keep those roles, dimensions, versions, and limits separate. 🧩 Understand it
- [Transformer Architecture](03-transformer-architecture.md) — Attention mixes information across positions; feed-forward layers transform it. Masks, positional mechanisms, residuals, and normalization make the full block work. 🧩 Understand it
- [Causal / Decoder-Only LLMs](04-causal-decoder-only-llms.md) — The core generation cycle is prefix → logits → token choice → append → repeat. Tools, memory persistence, and external actions belong to the system around that cycle. 🧩 Understand it
- [Logits, Probabilities and Sampling](05-logits-probabilities-and-sampling.md) — Decoding controls select among continuations. Correctness still requires evidence, validation, and task-level evaluation. 🧩 Understand it
- [Context Window](06-context-window.md) — Treat context as a managed resource and evidence-selection problem. Fitting inside a window is only the first check. 🧩 Understand it
- [KV Cache](07-kv-cache.md) — KV cache accelerates incremental decoding by retaining intermediate attention state. Long context and concurrent requests consume that state in proportion to their active token footprint. 🧩 Understand it
- [LLM Training Lifecycle](08-llm-training-lifecycle.md) — Know what each training stage tries to improve, then evaluate the deployed model's actual behavior. Training history is context for selection, not proof of application correctness. 🧩 Understand it
- [High-Throughput Inference Serving: PagedAttention (vLLM), Continuous Batching & Speculative Decoding](09-high-throughput-inference-serving-pagedattention-vllm-continuous-batching-and-speculative-decoding.md) — Never serve production LLMs with naive static batching. Use PagedAttention + Continuous Batching + Chunked Prefill to maximize concurrent throughput while isolating decode ITL from prefill spikes. 🧩 Understand it
- [Model Quantization & VRAM Sizing Math (FP16/BF16, FP8, INT8, INT4 AWQ/GPTQ)](10-model-quantization-and-vram-sizing-math-fp16-bf16-fp8-int8-int4-awq-gptq.md) — Always calculate both static weights and GQA KV cache at peak concurrency (B × L), and validate quantized checkpoints on your own domain eval suite before shipping. 🧩 Understand it
- [Practical Fine-Tuning (PEFT / LoRA / QLoRA) & Model Distillation Pipelines](11-practical-fine-tuning-peft-lora-qlora-and-model-distillation-pipelines.md) — Use Teacher → Verifier → QLoRA Student distillation across all linear layers to compress slow, expensive frontier prompts into sub-200ms 8B production models. 🧩 Understand it

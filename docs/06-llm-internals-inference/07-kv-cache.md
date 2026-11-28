---
title: "KV Cache"
original_id: "6.7"
part: "06-llm-internals-inference"
priority: P0
status: todo
last_verified: ""
tags: []
---

# KV Cache

## Interview question

“What is KV cache, and why do long conversations become expensive?”

## Key takeaway

KV cache accelerates incremental decoding by retaining intermediate attention state. Long context and concurrent requests consume that state in proportion to their active token footprint.

🧩 Understand it

## Concept

During ordinary causal decoding, previous tokens' attention keys and values do not need to be recomputed for every new token. A KV cache stores those intermediate tensors for reuse at each relevant layer. It is working memory for an inference sequence; it is not a database of factual answers, an embedding index, or model training.

## How it works

Prefill processes the prompt and creates its cached keys and values. At the next generation step, the model computes representations for the new token, creates its new key and value, and attends using available cached entries. It still performs work to attend over the history; caching does not make each step independent of sequence length. Queries for old positions generally need not be kept for this ordinary decoding path. [Caching explanation](https://huggingface.co/docs/transformers/v4.50.0/en/cache_explanation).

For a simple full-attention architecture, approximate cache bytes per sequence are `2 × layers × tokens × KV_heads × head_dimension × bytes_per_value`. The factor 2 represents keys and values. This excludes model weights, temporary tensors, allocator overhead, and batching metadata. Grouped-query or multi-query attention reduces the number of KV heads relative to query heads; cache layouts, precision, local attention, offloading, and compression alter the estimate.

## Example

Take an illustrative model with 32 layers, 8 KV heads, head dimension 128, and 2 bytes per stored value. Its approximate cache is `2 × 32 × 8 × 128 × 2 = 131,072` bytes per token. At 8,192 cached tokens, that is about 1 GiB per sequence before overhead. Twenty such sequences approach 20 GiB of cache, independently of the weight memory. These are sizing assumptions, not specifications of a named model.

This explains why a server that holds the model weights successfully can still run out of memory under concurrent long requests. Output tokens continue to extend a full-attention cache. Enforce combined input/output bounds and concurrency admission rather than considering request count alone.

Prefix caching reuses eligible computation for an identical prompt prefix across requests where supported. Stable instructions and tool schemas at the beginning can increase reuse. This differs from response caching, which returns an earlier answer. Provider eligibility, minimum prefix size, retention, tenancy isolation, and discounts are service-specific; avoid promising a hit or a particular saving without checking the chosen service contract.

🗣️ Say it: your ~60-second answer

## Strong answer

“It stores prior attention keys and values so decoding can reuse them instead of recomputing the whole prefix. For full-attention models, cache storage grows roughly linearly with the retained token count, layers, KV-head width, and number of active sequences. Each new token still attends to available history. Long conversations therefore increase memory pressure and can reduce serving concurrency. I would manage context and output limits, measure cache pressure in self-hosted serving, and use supported prefix caching where suitable.”

⚠️ Defend it: what breaks and what it costs

## Failure modes

Confusing KV caching with semantic caching leads to incorrect answers about cache invalidation. Assuming every repeated request is free ignores output decoding and provider policies. Reusing cached state across incompatible models, positions, or prefixes is invalid. Unbounded active sequences can cause memory exhaustion and queuing even at modest requests per second.

## Trade-offs

Caching exchanges memory for reduced repeated compute. Cache offloading can increase capacity but introduces transfer overhead; lower-precision cache schemes can affect quality. [Cache strategies](https://huggingface.co/docs/transformers/en/kv_cache). Application consumers normally control prompt size, concurrency, and provider features; CUDA implementation is outside the interview scope here.

🧪 Self-test: answer these aloud before moving on

## Follow-up questions

- Is KV cache permanent memory? No; lifecycle depends on the serving system.
- Can different prefixes always share a cache? No; preceding tokens and positions affect cached states.
- Does caching change model weights? No.
- Why can fewer KV heads help serving? They reduce stored key/value tensors, subject to the model architecture.

**🚧 Interview depth ends here.** You are done with this topic when you can answer the ❓ question above *aloud in about 60 seconds*: key takeaway + one example + one failure mode. Rate yourself on the recall card. Saw an unfamiliar term? Click the dotted term for a one-line definition, or press P to park it. Don't open a new tab.

**🔬 Visual cheat sheet (optional): diagram, traps and production rules**

VISUAL CHEAT SHEET **KV Cache & Two-Phase Inference — Compute-Bound Prefill vs Bandwidth-Bound Decode**

**💡 Mental Model:** Autoregressive LLM inference is two completely different hardware workloads disguised as one API call:   
1. **Prefill Phase (TTFT):** All *L* prompt tokens arrive at once. The GPU multiplies massive matrices (`[B, L, d] × [d, d]`) in parallel—**Compute-Bound** (saturates Tensor Cores / FLOPs) and populates the initial Key/Value cache.   
2. **Decode Phase (TPOT / ITL):** The model generates **one token at a time**. To produce 1 token, the GPU must stream 100% of the model weights *plus* the growing KV cache from HBM into SRAM just to do a tiny vector-matrix multiply—**Memory-Bandwidth-Bound** (Tensor Cores sit 95% idle waiting on HBM GB/s!).

![Prefill vs Decode Hardware Bottlenecks and KV Cache Memory Growth Equation](../../assets/diagrams/06-llm-internals-inference-kv-cache-1.svg)

Figure 6.5: Compute-bound Prefill vs Memory-Bandwidth-bound Decode phases and the exact KV cache VRAM sizing equation.

### ✅ When It Shines

- **Drops Generation Complexity from O(L<sup>2</sup>) to O(L) per step:** Caching past K, V vectors avoids recomputing attention projections for all preceding tokens at every new decode step.
- **FP8 KV Cache Quantization:** Halves KV memory footprint and doubles maximum concurrent batch size with negligible perplexity loss.

### ⚠️ When It Struggles / Traps

- **Long-Context Concurrency Collapse:** At L = 64k tokens, KV cache memory per request easily exceeds the static weight footprint, forcing the serving engine to evict or queue concurrent requests.
- **Head-of-Line Prefill Stalls:** A single 32k-token prompt prefill can block ongoing decode steps across the batch unless *Chunked Prefill* or *Disaggregated Prefill/Decode* is enabled.

### 🎯 ~4-YoE Production Rule

- **Separate TTFT and TPOT SLAs:** Monitor TTFT (prefill queueing + prompt length) independently from TPOT/ITL (decode batch size + HBM bandwidth).
- **Cap `max_tokens` and context length:** In vLLM/TGI, set realistic `max_model_len` so the PagedAttention block pool isn't starved by runaway requests.

<a id="llm-training"></a>

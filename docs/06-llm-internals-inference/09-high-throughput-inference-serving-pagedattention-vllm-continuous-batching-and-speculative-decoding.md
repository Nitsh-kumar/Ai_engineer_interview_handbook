---
title: "High-Throughput Inference Serving: PagedAttention (vLLM), Continuous Batching & Speculative Decoding"
original_id: "6.21"
part: "06-llm-internals-inference"
priority: P1
status: todo
last_verified: ""
tags: []
---

# High-Throughput Inference Serving: PagedAttention (vLLM), Continuous Batching & Speculative Decoding

**📌 Priority P1 / Optional Specialist Depth:** Master the P0 core foundations first. Study the full internals below when interviewing for roles involving self-hosted GPU serving, fine-tuning, voice/vision pipelines, or advanced multi-hop RAG architectures; otherwise focus on the high-level trade-offs and when-to-use boundaries.

## Interview question

“Our self-hosted 70B LLM has great single-user latency (25 ms/token), but when 40 users hit it concurrently, streaming stutters with 1.5-second pauses and GPUs OOM even though the model weights only use 50% of VRAM. What is happening and how do you fix it?”

## Key takeaway

Never serve production LLMs with naive static batching. Use PagedAttention + Continuous Batching + Chunked Prefill to maximize concurrent throughput while isolating decode ITL from prefill spikes.

🧩 Understand it

## Concept

Serving LLMs at high concurrency is fundamentally a memory-management and scheduling problem. In standard PyTorch (`AutoModelForCausalLM.generate`), a batch of *B* requests must allocate a contiguous tensor of shape `[B, max_seq_len, ...]` in GPU High-Bandwidth Memory (HBM) and wait for every sequence in the batch to finish before accepting new work. This causes severe internal fragmentation (reserved slots for future tokens that may never be generated), external fragmentation, and padding bubbles.

Modern inference engines—such as **vLLM**, **SGLang**, and **TensorRT-LLM**—solve this via four core systems innovations: **PagedAttention**, **Iteration-Level Continuous Batching**, **Chunked / Disaggregated Prefill**, and **Speculative Decoding**.

## How it works

- **PagedAttention:** Inspired by operating system virtual memory, the KV cache of each sequence is divided into fixed-size *KV blocks* (typically 16 or 32 tokens per block). A logical-to-physical block table maps a request's logical token positions to non-contiguous physical pages in GPU HBM. Pages are allocated on-demand only as new tokens are generated, reducing KV memory waste to under 4% (only the partially filled last page of each request). Furthermore, identical prompt prefixes map to the *same* physical page with a reference count, enabling copy-on-write prefix sharing.
- **Continuous (In-Flight) Batching:** Instead of scheduling at the request level, the scheduler runs at every single forward-pass iteration. Completed sequences (emitting `EOS` or hitting `max_tokens`) are immediately evicted after that token step, freeing their KV pages, while newly arrived requests are scheduled into the very next iteration.
- **Chunked Prefill & Disaggregated Serving:** Because prefill is compute-bound and decode is memory-bandwidth-bound, running a 20,000-token prefill monopolizes the GPU forhundreds of milliseconds, spiking Inter-Token Latency (ITL) for all active streaming users. *Chunked prefill* slices long prompts into smaller token chunks and batches them together with active single-token decode steps. At hyperscale, *Disaggregated Prefill/Decode* (e.g., Mooncake, DistServe, Dynamo) separates prefill nodes (compute-optimized) from decode nodes (HBM-bandwidth-optimized), transferring KV blocks over NVLink/RDMA.
- **Speculative Decoding:** A tiny, fast draft mechanism (either a 1B draft model, N-gram lookup, or EAGLE/Medusa draft heads attached to the target model's hidden states) autoregressively proposes γ candidate tokens [t<sub>1</sub>, …, t_γ]. The large target model then runs a *single* parallel forward pass over all γ tokens simultaneously. Using rejection sampling that compares P<sub>target</sub>(x) and P<sub>draft</sub>(x), all matching prefix tokens plus one corrected/bonus token are accepted in one step—provably preserving the exact probability distribution of the target model.

## Example

Deploying a production vLLM server configured for low-ITL streaming with PagedAttention prefix caching, chunked prefill, FP8 KV cache, and EAGLE speculative decoding:

```python
# Production vLLM launch configuration (CLI / Kubernetes container args)
# Serves Llama-3.1-70B-Instruct across 4x H100 GPUs (Tensor Parallel = 4)
vllm_cmd = [
    "vllm", "serve", "meta-llama/Meta-Llama-3.1-70B-Instruct",
    "--tensor-parallel-size", "4",
    "--max-model-len", "32768",
    "--gpu-memory-utilization", "0.90",
    "--kv-cache-dtype", "fp8",               # Halves KV block footprint in HBM
    "--enable-prefix-caching",               # Hash-based zero-copy KV page reuse
    "--enable-chunked-prefill",              # Prevents long prompts from stalling decode ITL
    "--max-num-batched-tokens", "4096",      # Caps prefill chunk budget per iteration
    "--max-num-seqs", "256",                 # Max concurrent in-flight sequences
    "--speculative-model", "yuhuili/EAGLE-LLaMA3.1-Instruct-70B",
    "--num-speculative-tokens", "5",
]
```

🗣️ Say it: your ~60-second answer

## Strong answer

“Two distinct bottlenecks are colliding. First, the OOM under 40 concurrent users is caused by KV cache explosion and contiguous memory fragmentation—without PagedAttention and GQA/FP8 KV quantization, 40 long-context requests easily exceed the remaining 50% VRAM. Second, the 1.5-second streaming stutters are *head-of-line prefill stalls*: whenever a new user submits a long RAG prompt, the compute-heavy prefill pass blocks the iteration loop for all 39 users currently in the decode phase. I would migrate serving to vLLM or TensorRT-LLM with PagedAttention, enable `--kv-cache-dtype fp8` and `--enable-prefix-caching` to cut KV memory by over 50%, and turn on `--enable-chunked-prefill` with a bounded `--max-num-batched-tokens` so large prefills are sliced across iterations without spiking decode inter-token latency.”

⚠️ Defend it: what breaks and what it costs

## Failure modes

Setting `--gpu-memory-utilization 0.98` leaves insufficient headroom for PyTorch CUDA graphs and activation spikes during chunked prefill, causing sudden CUDA OOM crashes. Running Tensor Parallelism across PCIe or slow inter-node Ethernet without NVLink causes `all_reduce` communication latency to dominate every decode step.

## Trade-offs

Larger `--max-num-batched-tokens` improves overall prefill throughput (tokens/sec) but increases per-iteration step time (worsening ITL for streaming users). Smaller chunked-prefill budgets protect smooth 30 ms/token streaming UX at the cost of slightly longer TTFT for massive prompts.

🧪 Self-test: answer these aloud before moving on

## Follow-up questions

- Does speculative decoding change output quality? No; rejection sampling guarantees the output distribution is mathematically identical to sampling from the target model alone.
- When should you disable speculative decoding? At high concurrency/batch sizes where the GPU is already compute-bound, or when draft acceptance rate α < 0.4 (e.g., high-temperature creative writing or out-of-distribution languages).
- What is the difference between Tensor Parallelism (TP) and Pipeline Parallelism (PP) for inference? TP shards individual weight matrices across GPUs within a node (requiring high-bandwidth NVLink all-reduce at every layer and directly reducing single-request latency), whereas PP shards layers across nodes (increasing throughput but adding pipeline bubbles unless micro-batched).

**🚧 Interview depth ends here.** You are done with this topic when you can answer the ❓ question above *aloud in about 60 seconds*: key takeaway + one example + one failure mode. Rate yourself on the recall card. Saw an unfamiliar term? Click the dotted term for a one-line definition, or press P to park it. Don't open a new tab.

**🔬 Visual cheat sheet (optional): diagram, traps and production rules**

VISUAL CHEAT SHEET **vLLM / TensorRT-LLM Engine — OS Virtual Memory for KV Cache + In-Flight Batching**

**💡 Mental Model:** Naive HuggingFace `model.generate()` fails in production because of two massive bottlenecks:   
1. **Static Batching Bubble:** If Request A finishes at 20 tokens and Request B takes 500 tokens, GPU lanes for A sit idle (`[PAD]`) for 480 steps. **Continuous (In-Flight) Batching** evicts finished sequences at the exact iteration they emit `EOS` and injects waiting requests immediately.   
2. **KV Contiguous Memory Waste (60–80% Fragmentation):** Pre-allocating a contiguous `max_seq_len` tensor per request wastes gigabytes of VRAM on unused future slots. **PagedAttention** acts like **OS Virtual Memory Pages**: it chops the KV cache into small fixed-size blocks (e.g., 16 tokens/block) mapped via a logical-to-physical block table—eliminating external fragmentation and enabling zero-copy shared system prefixes!

![Static vs Continuous In-Flight Batching and PagedAttention KV Block Table](../../assets/diagrams/06-llm-internals-inference-high-throughput-inference-serving-pagedattention-vllm-continuous-batching-and-speculative-decoding-1.svg)

Figure 6.8: Static vs Continuous In-Flight Batching (left), PagedAttention virtual KV block table with copy-on-write prefix sharing (top right), and Speculative Decoding (bottom right).

### ✅ When It Shines

- **PagedAttention + Continuous Batching:** Eliminates the 60–80% KV memory waste of contiguous allocation, allowing 4 × –8 × larger concurrent batch sizes on the same GPU.
- **Speculative Decoding (Medusa / EAGLE / Draft Model):** Cuts per-user decode latency (TPOT) by 2 × –3 × at low-to-medium batch sizes by turning memory-bound GEMV steps into a single parallel GEMM verification pass.

### ⚠️ When It Struggles / Traps

- **Speculative Decoding at High Batch Sizes:** When GPU Tensor Cores are already compute-saturated (e.g., batch size ≥ 64), verifying *K* draft tokens per request adds compute overhead and can *degrade* total throughput.
- **Preemption Thrashing:** If `gpu_memory_utilization` is pushed too close to 1.0 without admission control, growing decode sequences exhaust free KV blocks and trigger expensive recompute/swap stalls.

### 🎯 ~4-YoE Production Rule

- **Enable Chunked Prefill (`--enable-chunked-prefill`):** Splits massive incoming prompt prefills into fixed token chunks (e.g., 512–2048 tokens) piggybacked alongside active decode steps so long prompts never freeze streaming users' ITL.
- **Enable Automatic Prefix Caching (`--enable-prefix-caching`):** Turns PagedAttention block hashes into a zero-cost global LRU KV cache across requests.

<a id="llm-quantization-vram"></a>

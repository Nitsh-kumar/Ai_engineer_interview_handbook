---
title: "Model Quantization & VRAM Sizing Math (FP16/BF16, FP8, INT8, INT4 AWQ/GPTQ)"
original_id: "6.22"
part: "06-llm-internals-inference"
priority: P1
status: todo
last_verified: ""
tags: []
---

# Model Quantization & VRAM Sizing Math (FP16/BF16, FP8, INT8, INT4 AWQ/GPTQ)

**📌 Priority P1 / Optional Specialist Depth:** Master the P0 core foundations first. Study the full internals below when interviewing for roles involving self-hosted GPU serving, fine-tuning, voice/vision pipelines, or advanced multi-hop RAG architectures; otherwise focus on the high-level trade-offs and when-to-use boundaries.

## Interview question

“Walk me through the exact math to size the GPU cluster required to serve a 70B parameter model for 32 concurrent requests with an average context of 8,192 tokens. Would you choose BF16, FP8, or INT4?”

## Key takeaway

Always calculate both static weights and GQA KV cache at peak concurrency (`B × L`), and validate quantized checkpoints on your own domain eval suite before shipping.

🧩 Understand it

## Concept

**Quantization** maps continuous high-precision floating-point tensors (`FP32` or `BF16`/`FP16`) into lower-bit representations (`FP8`, `INT8`, or `INT4`) using scale factors *s* and optional zero-points *z*. In LLM inference, quantization serves two purposes: (1) reducing the static VRAM required to hold model weights and the dynamic VRAM required for the KV cache, and (2) reducing the bytes transferred from GPU HBM to on-chip SRAM during every autoregressive decode step.

Always distinguish three independent precision choices: **weight precision**, **activation precision**, and **KV-cache precision**. In **Weight-Only Quantization (`W4A16` / `W8A16`)**, weights are stored in 4-bit or 8-bit in HBM to save memory bandwidth and dequantized into FP16/BF16 registers before matrix multiplication. In **Weight-and-Activation Quantization (`W8A8` FP8 or SmoothQuant INT8)**, both weights and layer activations use 8-bit formats so the GPU executes native 8-bit Tensor Core matrix multiplications. Note that `W8A8` specifies weights and activations only—it does not automatically mean the KV cache is stored in FP8. In serving engines like vLLM, KV-cache precision is configured separately (e.g., `--kv-cache-dtype fp8_e4m3` with calibrated per-tensor or per-head scaling factors) and can be combined with BF16, FP8, or INT4 weights.

## How it works

For uniform asymmetric integer quantization to *b* bits, a floating-point tensor X ∈ [x<sub>\min</sub>, x<sub>\max</sub>] is mapped via:

$*X*<sub>q</sub> = clamp(⌊*X*/*s*⌉ + *z*, 0, 2<sup>b</sup> − 1), where *s* = (*x*<sub>max</sub> − *x*<sub>min</sub>) / (2<sup>b</sup> − 1)$

Because a single scale factor per entire weight matrix suffers from outlier distortion, modern LLM quantizers use **block/group quantization** (e.g., `group_size = 128`), storing one FP16 scale per 128 weights (adding only 16 / 128 = 0.125 bits per parameter overhead, making INT4 effectively ~4.15–4.5 bits/param).

- **GPTQ:** Uses approximate second-order Hessian information (H = 2 X X<sup>T</sup>) from a small calibration dataset (128–512 samples) to quantize weights column-by-column while adjusting remaining unquantized weights to compensate for the rounding error.
- **AWQ (Activation-Aware Weight Quantization):** Observes that the 1% of weight channels multiplied by high-magnitude activation channels dominate quantization error. Instead of mixed-precision hardware complexity, AWQ multiplies those salient weight channels by a per-channel scale s > 1 before uniform INT4 quantization and folds s<sup>-1</sup> into the preceding LayerNorm/activation—preventing outlier loss without custom mixed-precision kernels.
- **FP8 (`E4M3` / `E5M2`):** Supported natively in Hopper (H100) and Blackwell (B200) Tensor Cores. `E4M3` (1 sign, 4 exponent, 3 mantissa bits) provides non-uniform floating-point dynamic range ideal for weights, activations, and KV cache without needing Hessian reconstruction.

## Example

In system design interviews, always write out a deterministic Python/math capacity estimator for any target model, batch size, and sequence length:

```python
def estimate_vram_sizing(
    params_b: float,
    weight_bits: float,        # 16 for BF16/FP16, 8 for FP8, 4.5 for INT4-g128
    n_layers: int,
    n_kv_heads: int,
    d_head: int,
    batch_size: int,
    seq_len: int,
    kv_bytes: int = 2,         # 2 for FP16/BF16 KV, 1 for FP8 KV
    activation_and_runtime_gb: float = 5.0,
) -> dict:
    # 1. Static Model Weights (report both decimal GB = 10^9 and binary GiB = 2^30)
    weights_bytes = params_b * 1_000_000_000 * (weight_bits / 8.0)
    weights_gb = weights_bytes / 1e9
    weights_gib = weights_bytes / (1024 ** 3)

# 2. Dynamic KV Cache: 2 (K+V) * layers * kv_heads * d_head * batch * seq_len
    kv_elements = 2 * n_layers * n_kv_heads * d_head * batch_size * seq_len
    kv_bytes_total = kv_elements * kv_bytes
    kv_gb = kv_bytes_total / 1e9
    kv_gib = kv_bytes_total / (1024 ** 3)

return {
        "kv_elements": kv_elements,
        "weights_gb": round(weights_gb, 2),
        "weights_gib": round(weights_gib, 2),
        "kv_cache_gb": round(kv_gb, 2),
        "kv_cache_gib": round(kv_gib, 2),
        "total_gb": round(weights_gb + kv_gb + activation_and_runtime_gb, 2),
        "total_gib": round(weights_gib + kv_gib + activation_and_runtime_gb, 2),
    }

# Example: Llama-3.1-70B (80 layers, 8 KV heads, 128 d_head) @ B=32, L=8192
# KV elements = 2 * 80 * 8 * 128 * 32 * 8192 = 42,949,672,960
# FP16 KV (2B): 85.90 GB (80.00 GiB) | FP8 KV (1B): 42.95 GB (40.00 GiB)
print(estimate_vram_sizing(70.6, 8.0, 80, 8, 128, batch_size=32, seq_len=8192, kv_bytes=1))
# -> {'kv_elements': 42949672960, 'weights_gb': 70.6, 'weights_gib': 65.75,
#     'kv_cache_gb': 42.95, 'kv_cache_gib': 40.0, 'total_gb': 118.55, 'total_gib': 110.75}
```

🗣️ Say it: your ~60-second answer

## Strong answer

“I size GPU memory by separating static model weights, dynamic KV cache, and runtime/activation buffers, and I state whether I am using decimal gigabytes (GB = 10<sup>9</sup> bytes) or binary gibibytes (GiB = 2<sup>30</sup> bytes). First, for ~70B parameters, static weights require 70 × 10<sup>9</sup> × 2 = 140 GB (≈ 130.4 GiB) in BF16/FP16, 70 GB (≈ 65.2 GiB) in FP8, or ≈ 38.5 GB (≈ 35.9 GiB) in INT4 with group-128 scales. Second, for a 70B GQA architecture with 80 layers, 8 KV heads, and head dimension 128 across batch size 32 and sequence length 8,192, the total KV element count is `2 × 80 × 8 × 128 × 32 × 8,192 = 42,949,672,960` elements (163,840 elements per token across 262,144 active tokens). Therefore, an **FP16 KV cache (2 bytes/element) takes 85.9 GB (80.0 GiB)**, and an **FP8 KV cache (1 byte/element) takes 42.9 GB (40.0 GiB)**. Third, adding ~5–6 GB for CUDA graphs, activation workspace, and NCCL buffers, BF16 totals ≈ 232 GB (requiring 4× H100-80GB), whereas **FP8 weights + calibrated FP8 KV cache** totals 70 + 42.9 + 5.5 ≈ 118.4 GB (≈ 111 GiB), which fits on `2x H100-80GB` (160 GB total HBM) with Tensor Parallelism = 2 while unlocking native FP8 Tensor Core throughput. I would validate task accuracy against a benchmark suite before promoting quantized weights or KV cache to production.”

⚠️ Defend it: what breaks and what it costs

## Failure modes

Calibrating GPTQ/AWQ on generic English Wikipedia when your production workload is French medical JSON causes severe domain degradation. Using `bitsandbytes` dynamic INT8/NF4 in high-throughput production serving instead of fused Marlin/FP8 kernels introduces heavy dequantization kernel latency.

## Trade-offs

Lower precision (`INT4`) maximizes single-GPU capacity and single-stream decode speed, but sacrifices tail accuracy on hard reasoning/coding tasks. `FP8` requires Hopper/Ada/Blackwell GPUs, while `W4A16` AWQ runs well on older Ampere (`A100`/`A10G`) hardware.

🧪 Self-test: answer these aloud before moving on

## Follow-up questions

- Why use `BF16` instead of `FP16` during training and unquantized inference? `BF16` (1 sign, 8 exponent, 7 mantissa bits) has the exact same exponent dynamic range as `FP32`, preventing gradient/activation overflow in deep transformers without loss scaling, whereas `FP16` (5 exponent bits) overflows at 65,504.
- What is `bitsandbytes` NF4 vs AWQ/GPTQ? `NF4` (NormalFloat-4) is designed for QLoRA fine-tuning (fast quantization of frozen base weights), whereas `AWQ` and `GPTQ` with fused `Marlin` kernels are much faster for production inference throughput.

**🚧 Interview depth ends here.** You are done with this topic when you can answer the ❓ question above *aloud in about 60 seconds*: key takeaway + one example + one failure mode. Rate yourself on the recall card. Saw an unfamiliar term? Click the dotted term for a one-line definition, or press P to park it. Don't open a new tab.

**🔬 Visual cheat sheet (optional): diagram, traps and production rules**

VISUAL CHEAT SHEET **GPU VRAM Sizing Equation & Post-Training Quantization (BF16 → FP8 → AWQ INT4)**

**💡 Mental Model:** Every LLM capacity-planning interview tests whether you can calculate GPU memory on a napkin. Total VRAM is the sum of **four buckets**: $VRAM<sub>total</sub> = *M*<sub>weights</sub> (Static) + *M*<sub>KV_cache</sub> (∝ *B* × *L*) + *M*<sub>activations</sub> (Prefill peak) + *M*<sub>CUDA_overhead</sub> (~1–2 GB)$ Because decode is **memory-bandwidth-bound**, shrinking weights from 16-bit (`BF16`, 2 bytes/param) to 8-bit (`FP8`, 1 byte/param) or 4-bit (`AWQ/GPTQ INT4`, ~0.55 bytes/param with group scales) doesn't just fit a 70B model onto fewer GPUs—it also cuts the bytes transferred from HBM per token step by 2 × –3.5 ×, directly accelerating single-stream token generation!

![GPU VRAM Sizing Math Breakdown and Quantization Formats Comparison](../../assets/diagrams/06-llm-internals-inference-model-quantization-and-vram-sizing-math-fp16-bf16-fp8-int8-int4-awq-gptq-1.svg)

Figure 6.9: GPU VRAM capacity math for a 70B model across BF16, FP8, and INT4 AWQ (top) and how Activation-Aware Quantization protects salient activation channels (bottom).

### ✅ When It Shines

- **FP8 (`W8A8`, E4M3) on H100 / Ada / Blackwell:** Uses 8-bit weights and 8-bit activations to halve weight memory and unlock native FP8 Tensor Core throughput; when paired with separate FP8 KV-cache quantization (`--kv-cache-dtype fp8`), KV memory also drops by 50% (always benchmark quality on your target model and task).
- **INT4 AWQ / GPTQ (`W4A16`, group_size=128):** Ideal when fitting a 70B model onto a single 80GB GPU or at low batch sizes where HBM weight-loading bandwidth is the sole bottleneck.

### ⚠️ When It Struggles / Traps

- **`W4A16` Dequantization Overhead at High Batch Size:** In `W4A16` (AWQ/GPTQ), weights are stored in INT4 in HBM but dequantized to FP16 in registers before Tensor Core multiply—at very large batch sizes or long prefills, dequantization overhead can make `W4A16` slower than native `FP8 W8A8`.
- **Coding & Math Sensitivity to INT4:** Dense multi-step math, exact citation IDs, and complex SQL generation degrade noticeably more under 4-bit quantization than conversational summarization.

### 🎯 ~4-YoE Production Rule

- **Use the 1.2x Rule for Quick Weight + Overhead Estimation:** In `BF16`, *P* billion parameters need ≈ 2.4 × P GB (2B for weights + 20% minimum headroom); in `FP8`, ≈ 1.2 × P GB; in `INT4`, ≈ 0.65 × P GB—*plus* your explicit KV cache budget!
- **Prefer FP8 on H100+, AWQ w/ Marlin kernels on A100:** A100 lacks native FP8 Tensor Cores, so use AWQ/GPTQ with fused `Marlin` W4A16 kernels on A100 and native `FP8` on H100/B200.

<a id="llm-peft-lora-distillation"></a>

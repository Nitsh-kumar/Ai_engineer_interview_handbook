# Sources and version notes

- [Vaswani et al. — Attention Is All You Need](https://arxiv.org/abs/1706.03762). Original transformer architecture framing queries, keys, values, and multi-head attention.
- [Kwon et al. — Efficient Memory Management for Large Language Model Serving with PagedAttention (vLLM, SOSP 2023)](https://arxiv.org/abs/2309.06180). Primary paper detailing virtual memory paging for KV cache fragmentation elimination and continuous batching.
- [Leviathan et al. — Fast Inference from Transformers via Speculative Decoding (ICML 2023)](https://arxiv.org/abs/2211.17192). Authoritative paper for draft model speculative parallel token verification.
- [Hu et al. — LoRA: Low-Rank Adaptation of Large Language Models (ICLR 2022)](https://arxiv.org/abs/2106.09685) and [Dettmers et al. — QLoRA: Efficient Finetuning of Quantized LLMs (NeurIPS 2023)](https://arxiv.org/abs/2305.14314). Primary papers for adapter rank decomposition ($W_0 + \frac{\alpha}{r}BA$) and 4-bit NF4 double-quantization.
- [Lin et al. — AWQ: Activation-aware Weight Quantization for LLM Compression](https://arxiv.org/abs/2306.00978) and [Frantar et al. — GPTQ: Accurate Post-Training Quantization](https://arxiv.org/abs/2210.17323). Authoritative sources for INT4/INT8 activation-salient weight quantization.

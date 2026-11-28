## LLM Architecture, Prompt Engineering and Versions — 50 questions

<a id="q-114"></a>1. **What happens after I send a prompt to an LLM?**

→ <a id="ans-q-114"></a>Assembly; tokenization; prefill; logits; token selection; append and decode; stop; application validation.

<a id="q-115"></a>2. **What is a token, and why is it not a word?** 60-MIN CORE

→ <a id="ans-q-115"></a>Vocabulary items and IDs; subwords; model-specific encoding; cost and context use target tokenizer.

<a id="q-116"></a>3. **How do internal token embeddings differ from RAG embeddings?**

→ <a id="ans-q-116"></a>Internal token representations versus query/document retrieval representations; different objectives and spaces.

<a id="q-117"></a>4. **Walk through a transformer block.**

→ <a id="ans-q-117"></a>Attention; feed-forward transformation; residual paths; normalization; stacked contextual processing; architecture varies.

<a id="q-118"></a>5. **Explain self-attention.**

→ <a id="ans-q-118"></a>Same-sequence Q/K/V; scaled similarity; mask; softmax weights; weighted values.

<a id="q-119"></a>6. **What are Query, Key and Value?**

→ <a id="ans-q-119"></a>Learned projections; query-key matching; weighted value aggregation; multiple heads; avoid literal database analogy.

<a id="q-120"></a>7. **Why do transformers need positional information?**

→ <a id="ans-q-120"></a>Order must be represented; learned/relative/rotary approaches; supported length and effective use differ.

<a id="q-121"></a>8. **Why are generative LLMs often decoder-only?**

→ <a id="ans-q-121"></a>Causal next-token prediction; prompt extension; encoder versus decoder versus encoder-decoder; no universal superiority.

<a id="q-122"></a>9. **What exactly does temperature change?**

→ <a id="ans-q-122"></a>Logit scaling; sharper/flatter probability distribution; no factuality guarantee; provider-specific support.

<a id="q-123"></a>10. **How do top-k and top-p differ?**

→ <a id="ans-q-123"></a>Fixed candidate count versus cumulative mass; renormalization; interactions; evaluate rather than assume.

<a id="q-124"></a>11. **Why does temperature zero still hallucinate?**

→ <a id="ans-q-124"></a>Highest probability is not truth; missing evidence; runtime variation; evidence and validation.

<a id="q-125"></a>12. **What is the context window?**

→ <a id="ans-q-125"></a>All assembled inputs; output reservation; model/provider accounting; tokenizer; explicit truncation policy.

<a id="q-126"></a>13. **Why is a larger context window not automatically better?**

→ <a id="ans-q-126"></a>Capacity versus effective use; distraction/conflicts; cost; selective evidence; RAG remains useful.

<a id="q-127"></a>14. **What is KV cache?**

→ <a id="ans-q-127"></a>Cached attention K/V; faster decode; sequence/concurrency memory cost; distinguish prefix and answer caches.

<a id="q-128"></a>15. **What are pretraining, instruction tuning and preference optimization?**

→ <a id="ans-q-128"></a>General prediction learning; demonstrated instruction behavior; preferences; ongoing evaluation; no correctness guarantee.

<a id="q-144"></a>31. **How does vLLM's PagedAttention eliminate KV-cache memory fragmentation?**

→ <a id="ans-q-144"></a>Partitions each request's KV cache into fixed-size non-contiguous physical token blocks (e.g., 16 tokens) mapped via a logical block table, cutting wasted VRAM from ~60% to <4% and enabling copy-on-write prefix sharing.

<a id="q-145"></a>32. **Why does Continuous (Iteration-Level) Batching vastly outperform Static Batching for LLM serving?**

→ <a id="ans-q-145"></a>Evicts completed sequences at the exact decode step they emit EOS and inserts waiting requests immediately without padding every sequence to the longest completion in the batch.

<a id="q-146"></a>33. **What problem does Chunked Prefill solve in mixed prompt/decode workloads?**

→ <a id="ans-q-146"></a>Splits long-prompt prefill computation into smaller token chunks interleaved with active decode steps, preventing a 32K-token prompt from stalling inter-token latency (TPOT) for in-flight streams.

<a id="q-147"></a>34. **How does Speculative Decoding accelerate generation without changing output distribution?**

→ <a id="ans-q-147"></a>A small draft model proposes *K* tokens cheaply; the target LLM verifies all *K* tokens in a single parallel forward pass and uses rejection sampling to guarantee the exact target distribution.

<a id="q-148"></a>35. **Why is Prefill compute-bound while Decode is memory-bandwidth-bound?**

→ <a id="ans-q-148"></a>Prefill processes all prompt tokens in parallel (matrix-matrix multiply, high arithmetic intensity); Decode generates 1 token at a time and must stream all model weights + KV cache from HBM per step (matrix-vector multiply).

<a id="q-149"></a>36. **How does FlashAttention reduce memory from O(N<sup>2</sup>) to O(N) and speed up attention?**

→ <a id="ans-q-149"></a>Tiles Q, K, V blocks into fast GPU SRAM and computes exact softmax incrementally via online log-sum-exp rescaling without materializing the N × N attention matrix in HBM.

<a id="q-150"></a>37. **Compare MHA, GQA, and MQA on KV-cache size.**

→ <a id="ans-q-150"></a>Multi-Head Attention stores *H* KV heads; Multi-Query Attention shares 1 KV head across all *Q* heads; Grouped-Query Attention shares *G* KV groups (1 < G < H), cutting KV cache 4 × –8 × with near-zero quality loss.

<a id="q-151"></a>38. **How do you calculate KV-cache memory per token?** 60-MIN CORE

→ <a id="ans-q-151"></a>Bytes/token = 2 (K+V) × *n*<sub>layers</sub> × *n*<sub>kv_heads</sub> × *d*<sub>head</sub> × bytes_per_elem. For a 70B GQA model (80 layers, 8 KV heads, *d*<sub>head</sub>=128) at batch 32 × 8,192 tokens (262,144 active tokens), KV cache is 85.9 GB (80.0 GiB) in FP16 or 42.9 GB (40.0 GiB) in FP8; weight, activation, and KV-cache precisions are configured independently.

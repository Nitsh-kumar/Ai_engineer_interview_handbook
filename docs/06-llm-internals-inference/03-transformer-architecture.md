---
title: "Transformer Architecture"
original_id: "6.3"
part: "06-llm-internals-inference"
priority: P0
status: todo
last_verified: ""
tags: []
---

# Transformer Architecture

## Interview question

“Walk me through what happens inside a transformer layer.”

## Key takeaway

Attention mixes information across positions; feed-forward layers transform it. Masks, positional mechanisms, residuals, and normalization make the full block work.

🧩 Understand it

## Concept

A transformer repeatedly updates token representations through attention and feed-forward computation. Attention mixes information across token positions. The feed-forward network transforms each position's representation. Residual connections preserve a path for the existing representation; normalization helps control the scale of intermediate activations. Stacking blocks enables progressively transformed representations.

The original transformer was an encoder-decoder system. Modern implementations vary in normalization placement, activation functions, attention arrangements, and feed-forward design. Explain a representative decoder block, then acknowledge those variants rather than claiming every LLM has the identical diagram. [Original architecture](https://arxiv.org/abs/1706.03762).

## How it works

For one attention head, learned projections create Query, Key, and Value vectors from hidden states. A query represents what the current position will match against. Keys are the vectors it compares with; values are the information combined according to those comparisons. These are learned numerical roles, not separate natural-language questions stored in the model.

Scaled dot-product attention computes `softmax(QKᵀ / sqrt(d_k) + mask)V`. The dot products produce compatibility scores. Scaling controls score magnitude as key width grows. The mask excludes forbidden positions. Softmax converts each row into nonnegative weights summing to one, and the weighted values become the attention result. High attention weight is not a calibrated probability that a source is true.

Multi-head attention performs multiple learned attention operations, then combines their outputs. This allows different representational relationships to be expressed; it does not guarantee that a particular head corresponds neatly to grammar or coreference. A feed-forward sublayer then applies learned nonlinear transformations independently at each token position, using shared weights across positions. An attention sublayer and a feed-forward sublayer each have a residual path in a standard block.

![Representative pre-normalization decoder blockHidden states pass through normalization and causal multi-head attention, join a residual path, then pass through normalization and a feed-forward network before a second residual addition. The result goes to the next block.Hidden statesfrom prior blockNormalize → Q,K,VCausal attention+NormalizeFeed-forward+Residual pathResidual path → next block](../../assets/diagrams/06-llm-internals-inference-transformer-architecture-1.svg)

## Example

In “The invoice belongs to Acme. It is overdue,” the hidden state at `It` can combine earlier information relevant to the invoice. This does not mean there is a literal invoice object inside a head. The model has learned transformations that make useful continuations more likely. The resulting state passes through many blocks, then an output projection produces scores over the vocabulary.

For engineering diagnosis, separate this mechanism from external retrieval. Attention over 20 supplied documents does not query the vector database again. It operates on representations of the supplied tokens. If retrieval omitted the payment terms, a bigger attention score cannot recover the missing database row.

🗣️ Say it: your ~60-second answer

## Strong answer

“I start with hidden states for each token. In a representative pre-norm decoder block, normalization feeds attention. Learned projections produce queries, keys, and values; scaled query-key scores receive the causal mask and softmax; those weights combine values across allowed positions. Multiple heads are combined and added to the residual stream. Another normalization and a position-wise feed-forward network transform the result, followed by another residual addition. Layers repeat, with positional information influencing attention. Exact normalization and attention designs vary by model.”

⚠️ Defend it: what breaks and what it costs

## Failure modes

Treating Query as the user's text and Key as a vector-database key confuses internal attention with retrieval. Saying attention “understands which fact is correct” hides the possibility of contradictory or hostile context. Claiming every head has a named purpose overstates interpretability. Assuming all architectures have full quadratic attention ignores local, sparse, and hybrid designs.

## Trade-offs

Full attention can connect distant positions directly, but its attention interactions increase rapidly with sequence length. Efficient kernels can reduce memory traffic and avoid materializing the full score matrix without changing the basic dense-attention result. These implementation improvements do not make long prompts free. For application design, shorten irrelevant input and measure time to first token on realistic request sizes.

🧪 Self-test: answer these aloud before moving on

## Follow-up questions

- Why not just attention? The feed-forward network adds learned nonlinear feature transformation at each position.
- Why residual connections? They retain a direct information path and help optimization through deep stacks.
- Does attention always inspect every earlier token? Full causal attention permits that; local or hybrid architectures can restrict it.
- Does softmax establish factual confidence? No; it allocates weight among the available alternatives.

**🚧 Interview depth ends here.** You are done with this topic when you can answer the ❓ question above *aloud in about 60 seconds*: key takeaway + one example + one failure mode. Rate yourself on the recall card. Saw an unfamiliar term? Click the dotted term for a one-line definition, or press P to park it. Don't open a new tab.

**🔬 Visual cheat sheet (optional): diagram, traps and production rules**

VISUAL CHEAT SHEET **Modern Decoder-Only Transformer Block — GQA, RoPE & SwiGLU**

**💡 Mental Model:** Picture the residual stream *x* as a **high-speed conveyor belt** running from token embedding to output logits. Each layer reads from the belt via **Pre-RMSNorm**, performs two operations, and adds the delta back (`x = x + op(norm(x))`):   
1. **Grouped-Query Attention (GQA) + RoPE:** The "routing switchboard" where every token's Query (*Q*) rotates by its position angle (RoPE) and looks backward at shared groups of Keys (*K*) and Values (*V*)—slashing KV-cache VRAM by 4 × –8 × compared to standard Multi-Head Attention.   
2. **SwiGLU Feed-Forward Network (FFN):** The "per-token compute engine" where each position independently projects into a gated higher-dimensional space (storing factual associations) before returning to the residual stream.

![Modern Transformer Block with Pre-RMSNorm, RoPE, Grouped-Query Attention, and SwiGLU FFN](../../assets/diagrams/06-llm-internals-inference-transformer-architecture-2.svg)

Figure 6.2: Pre-RMSNorm residual stream with RoPE + Grouped-Query Attention (left) and how GQA shares Key/Value heads across Query groups to slash KV cache memory (right).

### ✅ When It Shines

- **Pre-RMSNorm + Residual Highway:** Stabilizes gradient norms across 80+ layers without the mean-centering overhead of classic LayerNorm.
- **RoPE (Rotary Position Embedding):** Encodes relative token distance directly into Q · K<sup>T</sup> dot products via 2D complex-plane rotation matrices.

### ⚠️ When It Struggles / Traps

- **Quadratic Prefill O(L<sup>2</sup>):** Even with FlashAttention-2/3 eliminating O(L<sup>2</sup>) HBM materialization via SRAM tiling, raw compute FLOPs still scale quadratically with prompt length.
- **RoPE extrapolation decay:** Pushing beyond trained context limits without YaRN/NTK frequency scaling corrupts attention scores.

### 🎯 ~4-YoE Production Rule

- **Check `num_key_value_heads` in `config.json`:** When sizing GPU servers, always use `num_key_value_heads` (GQA), not `num_attention_heads`, or you will overestimate KV cache VRAM by 4 × –8 ×.
- **Enforce FlashAttention kernels:** Verify FlashAttention-2/FA-3 or cuDNN SDPA is active in production (`torch.backends.cuda.sdp_kernel`) to keep attention memory O(L).

<a id="llm-decoder"></a>

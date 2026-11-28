## LLM Architecture, Prompt Engineering and Versions — 50 questions

<a id="q-135"></a>22. **What is TTFT, and how is it different from total latency?**

→ <a id="ans-q-135"></a>First output versus full completion; upstream stages; streaming perception; realistic concurrency and tail latency.

<a id="q-136"></a>23. **Why can adding API replicas fail to improve LLM throughput?**

→ <a id="ans-q-136"></a>External quota unchanged; shared budget; bounded queues/concurrency; provider capacity; identify bottleneck.

<a id="q-137"></a>24. **How should LLM retries and fallbacks work?**

→ <a id="ans-q-137"></a>Transient classification; deadlines; bounded backoff/jitter; compatible fallback; side-effect idempotency.

<a id="q-138"></a>25. **How would you version prompts and models?**

→ <a id="ans-q-138"></a>Immutable templates and manifest; complete dependency versions; environment routing; resolve once; compatibility.

<a id="q-139"></a>26. **What request provenance would you record?**

→ <a id="ans-q-139"></a>Versions; execution/usage/status; evidence/tool references; privacy; replay limits.

<a id="q-140"></a>27. **How would you roll out a new model?**

→ <a id="ans-q-140"></a>Offline gates; operational compatibility; safe shadow/canary; gradual rollout; real rollback; semantic monitoring.

<a id="q-141"></a>28. **How would you debug a quality regression?**

→ <a id="ans-q-141"></a>Cohorts and traces; isolate components; bundle rollback; verify recovery; state/side-effect compatibility.

<a id="q-142"></a>29. **What is the difference between an alias, model snapshot and deployment?**

→ <a id="ans-q-142"></a>Alias pointer; specific snapshot; operational deployment; separate API/SDK versions; retirement and behavior tests.

<a id="q-143"></a>30. **How do you distinguish valid structured output from a correct answer?**

→ <a id="ans-q-143"></a>Structure versus semantics; schema plus business/evidence checks; finish/refusal handling; bounded repair.

<a id="q-152"></a>39. **Compare FP8, INT8 (SmoothQuant), and INT4 (AWQ / GPTQ) quantization.**

→ <a id="ans-q-152"></a>FP8 (`E4M3`) is hardware-native on Hopper/Blackwell for weights+activations; AWQ protects the 1% salient weight channels scaled by activation magnitude; GPTQ uses approximate second-order Hessian error compensation.

<a id="q-153"></a>40. **How do LoRA, QLoRA, and DoRA differ?**

→ <a id="ans-q-153"></a>LoRA freezes W<sub>0</sub> and trains low-rank B A (r ≪ d); QLoRA quantizes frozen base weights to 4-bit NormalFloat (`NF4`) with double quantization and paged optimizers; DoRA decomposes weights into magnitude and directional updates.

<a id="q-154"></a>41. **Which layers should LoRA target and how is `lora_alpha` scaled?**

→ <a id="ans-q-154"></a>Apply LoRA to all linear projections (`q_proj, k_proj, v_proj, o_proj, gate_proj, up_proj, down_proj`); effective update is scaled by (α / r)Δ W.

<a id="q-155"></a>42. **Compare RLHF (PPO) vs. DPO vs. GRPO for post-training alignment.**

→ <a id="ans-q-155"></a>PPO requires 4 models in memory (policy, reference, reward, critic); DPO optimizes preference pairs directly via a closed-form implicit reward without a separate reward model; GRPO eliminates the critic by normalizing rewards across group rollouts.

<a id="q-156"></a>43. **How does Constrained Decoding (FSM / CFG) guarantee 100% valid JSON schema output?**

→ <a id="ans-q-156"></a>Compiles the JSON schema into a finite-state automaton that masks out invalid vocabulary token logits (-∞) at every decode step before sampling.

<a id="q-157"></a>44. **Why can Constrained Decoding still produce semantically wrong data?**

→ <a id="ans-q-157"></a>Syntax validity ≠ factual accuracy; a schema-valid JSON can still contain hallucinated IDs, empty lists, or truncated reasoning if `max_tokens` hits mid-object.

<a id="q-158"></a>45. **How does Automatic Prefix Caching work and how can you accidentally break it?**

→ <a id="ans-q-158"></a>Caches KV blocks of identical token prefixes across requests; putting dynamic timestamps, random UUIDs, or user queries *before* static system instructions/few-shot examples invalidates the prefix hash at token 0.

<a id="q-159"></a>46. **How do Multimodal Vision-Language Models (VLMs) tokenize high-resolution images?**

→ <a id="ans-q-159"></a>ViT patch encoders split images into 14 × 14 or 16 × 16 patches projected into LLM embedding space, often using dynamic high-res sub-image tiling plus a thumbnail overview.

<a id="q-160"></a>47. **How do Input/Output Guardrail pipelines avoid doubling P95 TTFT?**

→ <a id="ans-q-160"></a>Run fast regex/PII checks and lightweight classifier models (e.g., LlamaGuard / Prompt-Shield) asynchronously in parallel with prefill/retrieval, blocking the output stream only if the guardrail trips.

<a id="q-161"></a>48. **Why does LLM-as-a-Judge suffer from position, verbosity, and self-preference bias?**

→ <a id="ans-q-161"></a>Models favor the first option in pairwise comparisons and longer responses; mitigate by swapping (A,B) ↔ (B,A), using discrete 1–5 rubrics with chain-of-thought evidence, and calibrating against human labels.

<a id="q-162"></a>49. **What causes catastrophic forgetting during domain fine-tuning and how do you prevent it?**

→ <a id="ans-q-162"></a>Overwriting general instruction capabilities by training only on narrow domain data with high learning rate; prevent by mixing 10–20% general replay data, using LoRA, and early stopping on held-out capability benchmarks.

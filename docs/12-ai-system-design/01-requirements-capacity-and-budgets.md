---
title: "Requirements, capacity and budgets"
original_id: "10.1"
part: "12-ai-system-design"
priority: P0
status: todo
last_verified: ""
tags: []
---

# Requirements, capacity and budgets

```python
# Back-of-the-Envelope GenAI Capacity & Memory Estimator
def estimate_genai_capacity(
    peak_rps: float,
    avg_input_tokens: int = 3500,
    avg_output_tokens: int = 350,
    ttft_sec: float = 0.9,
    decode_tps: float = 80.0,
    num_vectors: int = 10_000_000,
    dim: int = 1536,
    hnsw_m: int = 16,
    quantization_bytes_per_dim: int = 1,  # 1 for SQ8, 4 for FP32
) -> dict:
    stream_duration_sec = ttft_sec + (avg_output_tokens / decode_tps)
    concurrent_streams = peak_rps * stream_duration_sec  # Little's Law: L = lambda * W
    peak_tpm = peak_rps * 60 * (avg_input_tokens + avg_output_tokens) * 1.15  # +15% retry/overhead buffer
    bytes_per_vec = (dim * quantization_bytes_per_dim) + (hnsw_m * 2 * 8)
    vector_ram_gb = (num_vectors * bytes_per_vec * 1.25) / (1024 ** 3)
    return {
        "avg_request_duration_sec": round(stream_duration_sec, 2),
        "concurrent_inflight_streams": round(concurrent_streams, 1),
        "required_tpm_quota": int(peak_tpm),
        "estimated_hnsw_ram_gb": round(vector_ram_gb, 2),
    }
```

## Interview question

“Design an AI assistant. Where do you start?”

## Key takeaway

Define correctness and capacity before naming services. Explain each component through the requirement it satisfies.

🧩 Understand it

## Concept

System design connects a user requirement to a component and a measurable operating limit. Start with who uses the system, what must be correct, which actions change state, and what can be delayed. Ask for request volume, burstiness, document sizes, tenancy, data sensitivity, availability, freshness and cost constraints. Do not infer that “enterprise” automatically requires Kubernetes or a separate vector database.

## How it works

Separate functional requirements from service objectives. “Answer questions with citations” is functionality. “95% of answers start streaming within 2 seconds” is a latency objective. “No document crosses a permission boundary” is a security invariant. An error budget is how much failure the objective permits over a period. A 99.9% success objective permits about one failed request in a thousand; decide which requests and failure categories count.

Use three rough calculations before selecting infrastructure:

- **Average throughput:** requests per active day / active seconds. A daily average can hide an opening-time burst; estimate peak separately.
- **In-flight work:** arrival rate × mean time spent in the system. At 20 requests/second and mean service time 5 seconds, about 100 requests are in flight under stable conditions. This is Little's Law, not a safe maximum or a p95 formula.
- **Token demand:** requests/second × mean tokens/request × 60. At 20 requests/second and 4,000 total tokens, illustrative demand is 4.8 million tokens/minute. Provider admission may estimate token usage differently from billing; quota planning must use the deployment's actual rules.

A queue changes waiting time and absorbs bursts. It does not create model throughput. If arrivals continuously exceed completion capacity, backlog grows without bound. A cost model should include model calls, retries, embedding refreshes, OCR, storage, indexes, worker compute, networking and telemetry.

## Example

For an internal assistant, assume 2,000 users, 200 active concurrently, 10 peak questions/second, 30,000 documents and daily updates. Ask whether answers must reflect a deletion immediately and whether access can differ per document. These answers affect the permission check and publication path more than the number of users does.

🗣️ Say it: your ~60-second answer

## Strong answer

“I would first clarify the actions, data access rules, peak traffic and latency target. I would estimate model demand and document volume. Then I would sketch one request and one ingestion flow. I would add components only when they solve a requirement, such as durable workers for ingestion or a shared limiter for model quota.”

⚠️ Defend it: what breaks and what it costs

## Failure modes

Sizing from average traffic misses bursts. Confusing concurrent users with requests/second overestimates or underestimates load. Summing separate p95 values does not yield a statistically correct end-to-end p95. Optimizing API CPU while the provider quota is exhausted changes little.

## Trade-offs

A strict latency deadline may require shorter context or lower concurrency. A strict freshness guarantee increases synchronization work. A large context window can reduce retrieval effort but raises latency, spend and irrelevant-context risk.

🧪 Self-test: answer these aloud before moving on

## Follow-up questions

What changes if requests are ten times longer? What is your acceptable ingestion delay? Which failure is worse: an unavailable answer or an unauthorized answer?

**🚧 Interview depth ends here.** You are done with this topic when you can answer the ❓ question above *aloud in about 60 seconds*: key takeaway + one example + one failure mode. Rate yourself on the recall card. Saw an unfamiliar term? Click the dotted term for a one-line definition, or press P to park it. Don't open a new tab.

**🔬 Visual cheat sheet (optional): diagram, traps and production rules**

VISUAL CHEAT SHEET**GenAI Back-of-the-Envelope Capacity Math & Latency Budget Waterfall**

**💡 Mental Model:** Every Senior AI System Design interview starts with 5 minutes of quantitative sizing. Memorize these four production formulas so you can compute concurrency, TPM, Vector RAM, and latency budgets on the whiteboard without hesitation:

1. **Concurrent In-Flight Streams (Little's Law):** L = λ × W where λ is arrival RPS and *W* = TTFT + (*T*<sub>out</sub> / TPS<sub>decode</sub>). Example: 20 RPS × 6s = 120 concurrent open connections.
2. **Token Throughput (TPM):** TPM = RPS × 60 × (*T*<sub>in</sub> + *T*<sub>out</sub>) × (1 + retry_rate).
3. **HNSW Vector RAM Sizing:** RAM ≈ *N*<sub>vectors</sub> × (*D* × bytes_per_dim + *M* × 2 × 8 bytes) × 1.25. For 10M vectors at D=1536 in FP32 with M=16: ≈ 10<sup>7</sup> × (6144 + 256) × 1.25 ≈ 80 GB (or ~ 22 GB with Scalar Quantization `SQ8`).
4. **End-to-End Latency Budget:** Split into **TTFT Budget** (≤ 800–1200ms for interactive UX) and **Total Generation Budget**.

![Production RAG Latency Budget Waterfall](../../assets/diagrams/12-ai-system-design-requirements-capacity-and-budgets-1.svg)

Figure 10.1 — Latency waterfall showing why BM25 and Dense Retrieval must run in parallel and why Cross-Encoder reranking must be capped at Top 25–40 candidates to keep P95 TTFT under 1 second.

# AI Engineer Interview Handbook

A topic-by-topic Markdown study guide converted from the original interview handbook.

## How to use this repo

### 🧭 Start here: study one topic at a time and stop rabbit-holing

**What changed:** no content was deleted or rewritten. Every numbered topic in Parts 1–11 is now reordered into the sequence you actually use in an interview:

**❓ Interview question + 🎯 Key takeaway** (recall card) → **🧩 Understand it** (Concept, How it works, Example) → **🗣️ Say it** (Strong answer) → **⚠️ Defend it** (Failure modes, Trade-offs) → **🧪 Self-test** (Follow-up questions) → **🚧 Depth fence** → **🔬 Visual cheat sheet** (folded, optional).

## The 5 rules for staying on topic

1. **One topic per session.** Click *🎯 Focus 25 min* on a topic's recall card. Everything else in the chapter disappears until you click *End*. If you click a link that leaves the topic, you get asked whether to *Park it* instead.
2. **Unknown term? Click it, don't search it.** Terms with an orange dotted underline open a card with (a) the exact definition, (b) what to say in an interview, and (c) *when NOT to go deeper*. Example: while studying *6.3 Transformer Architecture* you see *FlashAttention*. The card says: *"IO-aware GPU attention kernel: same output, fewer memory reads/writes. Stop here unless the role writes GPU kernels or trains models."* You go back to 6.3. GPU hardware history is not on the syllabus.
3. **Still curious? Park it (press P).** The parking lot saves the term and the topic you were on. Open parked items only *after* the session, max 15 minutes each, and only if the job description or a P0/P1 topic needs it.
4. **"Done" means you can answer the ❓ question aloud in about 60 seconds**, with one example and one failure mode. It does not mean "I read everything". Then rate yourself: 🟢 Can explain · 🟡 Shaky · 🔴 Not yet. The handbook schedules your next review: 🔴 tomorrow, 🟡 in 2 days, 🟢 in 3 → 7 → 14 → 30 days.
5. **P0 before P1/P2.** Set *Scope* (top bar) to *P0 core only* until every P0 topic is 🟢. P1/P2 topics stay hidden, so they can't distract you.

## Controls

| Control | Where | What it does |
| --- | --- | --- |
| 🎯 Focus 25 min | Each recall card | Hides everything except this topic; 25-minute timer; asks before you leave. |
| 🧠 Recall mode | Top bar | Shows only the ❓ question for each topic. Answer aloud first, then click *Reveal*. |
| Scope | Top bar | All topics / P0 + P1 / P0 core only. |
| 🅿️ Parking lot / P | Bottom-right | Saves a term (selected text is pre-filled) together with the topic you were on. |
| 🟢 🟡 🔴 | Each recall card | Rate yourself after answering aloud; sets the next review date (badge next to the title). |

## 🔁 Due for review today

Nothing due. Rate topics after answering aloud and they'll show up here on their review date.

## End-to-end Applied AI Architecture Map

![End-to-end Applied AI Architecture Map](assets/diagrams/-master-index-1.svg)

## Interview Priority Map

Use these levels to choose study order, not to remove topics. P0 is the foundation; P1 provides production depth; P2 can wait until the essentials are secure.

| Priority | Focus | Go to |
| --- | --- | --- |
| **P0 — Must know** | Python objects/references; functions, decorators, generators and exceptions; GIL; threads vs processes vs asyncio and the event loop. | [Python](docs/01-python/README.md) |
| **P0 — Must know** | HTTP/REST; FastAPI lifecycle and sync/async behavior; authentication/authorization; retries, deadlines and idempotency; ORM/session/transaction ownership and basic endpoint testing. | [Backend](docs/02-backend-fastapi/README.md), [ORM](docs/02-backend-fastapi/11-orm-persistence-sessions-and-transaction-ownership.md#orm-persistence-sessions-and-transaction-ownership), [testing](docs/02-backend-fastapi/12-testing-a-database-plus-llm-endpoint.md#testing-a-database-plus-llm-endpoint) |
| **P0 — Must know** | SQL joins; indexes and query plans; ACID/isolation; short transactions and deployment-wide connection budgets. | [Databases](docs/03-sql-databases/README.md) |
| **P0 — Must know** | Tokenization; transformer/QKV intuition; sampling and context budgets; prompt contracts; prompting vs RAG vs fine-tuning. | [LLM foundations](docs/06-llm-internals-inference/README.md) |
| **P0 — Must know** | RAG architecture, chunking, embeddings, retrieval/reranking, evaluation and debugging; agent vs workflow, tool calling and failure handling; MCP host/client/server and invocation basics. | [RAG](docs/09-rag/README.md), [Agents](docs/10-agents/README.md), [MCP](docs/11-mcp/README.md) |
| **P1 — Should know** | High-throughput serving (vLLM PagedAttention, continuous batching, speculative decoding); model quantization math (FP16/FP8/INT4 AWQ/GPTQ); LoRA/QLoRA adapter bypass and student distillation; reasoning models and effort routing; multimodal document VLM and real-time voice streaming; dual-stage guardrails (OWASP LLM); advanced RAG (RAG Fusion, HyDE, CRAG, Self-RAG, GraphRAG); LangGraph stateful reducers and checkpoints; MCP FastMCP server and OAuth 2.1; live-coding round implementations. | [LLM depth](docs/06-llm-internals-inference/README.md), [RAG 101](docs/09-rag/README.md), [Agents](docs/10-agents/README.md), [MCP](docs/11-mcp/README.md), Live coding |
| **P2 — Review if time allows** | Exact tokenizer merge/ID examples; detailed Redis eviction/persistence tuning; provider-specific cache knobs; protocol-header details beyond the lifecycle/security model; less common partition/shard variants and service-specific defaults. | Revisit the corresponding detailed sections after P0/P1 |

## Parts

- [Part 1: Part 1 — Python](docs/01-python/README.md)
- [Part 2: Part 2 — FastAPI and Backend Engineering](docs/02-backend-fastapi/README.md)
- [Part 3: Part 3 — SQL and Databases](docs/03-sql-databases/README.md)
- [Part 4: Part 4 — Redis and Caching](docs/04-redis-caching/README.md)
- [Part 5: Part 5 — Celery, Queues and Background Processing](docs/05-queues-celery/README.md)
- [Part 6: LLM internals and inference](docs/06-llm-internals-inference/README.md)
- [Part 6: Prompting and model selection](docs/07-prompting-and-model-selection/README.md)
- [Part 6: LLMOps and safety](docs/08-llmops-and-safety/README.md)
- [Part 7: Part 7 — RAG (With RAG 101 Visual Cheat Sheet)](docs/09-rag/README.md)
- [Part 8: Part 8 — Agents](docs/10-agents/README.md)
- [Part 9: Part 9 — Model Context Protocol (MCP)](docs/11-mcp/README.md)
- [Part 10: Part 10 — AI Application System Design](docs/12-ai-system-design/README.md)
- [Part 11: Part 11 — Deployment and Azure](docs/13-deployment-azure/README.md)
- [Final revision](docs/99-final-revision/60-minute-revision-route.md)
- [Hands-on labs](labs/README.md)

## Conversion

Recreating the handbook requires the source HTML and a local privacy configuration. Run `python tools\convert_handbook.py --help` for details.

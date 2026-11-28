---
title: "Agentic RAG — when RAG grows a brain (dynamic routing & multi-hop tools)"
original_id: "7.15"
part: "09-rag"
priority: unset
status: todo
last_verified: ""
tags: []
---

# Agentic RAG — when RAG grows a brain (dynamic routing & multi-hop tools)

**📌 Priority P1 / Optional Specialist Depth:** Master the P0 core foundations first. Study the full internals below when interviewing for roles involving self-hosted GPU serving, fine-tuning, voice/vision pipelines, or advanced multi-hop RAG architectures; otherwise focus on the high-level trade-offs and when-to-use boundaries.

## Interview question

“Why shouldn't you replace every standard RAG pipeline with an Agentic RAG loop?”

## Key takeaway

Reserve Agentic RAG for multi-source and multi-hop queries; enforce server-side auth injection, deduplicate tool calls, and cap iterations strictly.

🧩 Understand it

## Concept

**Agentic RAG** decouples query understanding from a single static retrieval call. Instead of forcing every user prompt through one vector index, an orchestrator agent dynamically selects which knowledge source(s) to query (vector index, lexical index, SQL database, knowledge graph, or live microservice API), inspects intermediate tool outputs, and issues follow-up queries when an initial hop reveals a new identifier (e.g., discovering error code `E104` from an alert API and then retrieving the `E104` runbook from the vector store).

## How it works

A production Agentic RAG controller enforces four strict guardrails (see [Part 8 — Agents](../10-agents/README.md) for full loop mechanics):

1. **Fast-Path Routing First:** Use a lightweight router to send simple single-source queries directly down the deterministic 1-step RAG path; invoke the multi-step agent loop only when queries require multi-source joins or iterative discovery.
2. **Server-Injected Identity on Every Tool Call:** The LLM chooses the *search query* and *content filters*, but the server injects `tenant_id` and `user_acl` into every tool execution context—the model can never override authorization parameters.
3. **Parallel Tool Fan-Out:** Independent sub-questions are dispatched concurrently in a single turn.
4. **Hard Step & Token Budgets:** Enforce `max_iterations = 3`, duplicate-query detection (block the agent from calling the exact same tool with the exact same arguments twice), and an overall request deadline (e.g. 5 seconds) that degrades gracefully to partial cited evidence.

## Example

```python
async def run_agentic_rag_loop(question: str, auth_ctx: dict, planner_llm, tools: dict, max_steps: int = 3):
    evidence_log: list[dict] = []
    seen_calls: set[tuple[str, str]] = set()

for step in range(1, max_steps + 1):
        plan = await planner_llm.plan_next_action(question=question, evidence=evidence_log)
        if plan.is_sufficient or not plan.tool_calls:
            break

# Filter out duplicate tool invocations and enforce server-side auth_ctx
        valid_calls = [
            c for c in plan.tool_calls
            if (c.tool_name, c.canonical_args_json) not in seen_calls
        ]
        if not valid_calls:
            break
        for c in valid_calls:
            seen_calls.add((c.tool_name, c.canonical_args_json))

results = await asyncio.gather(
            *(tools[c.tool_name](**c.args, auth_ctx=auth_ctx) for c in valid_calls)
        )
        evidence_log.extend(results)

return await planner_llm.synthesize_cited_answer(question=question, evidence=evidence_log)
```

🗣️ Say it: your ~60-second answer

## Strong answer

“Each agentic iteration adds a full LLM planning round-trip (300–800 ms and extra input tokens) plus unpredictable tail latency and failure modes like repeated tool calls. If 80% of production queries are direct policy or documentation lookups, a deterministic Hybrid + Reranker pipeline answers them in under 800 ms TTFT at a fraction of the cost. I use a tiered router: simple queries take the deterministic fast path, while compound or multi-source queries escalate to a bounded Agentic RAG workflow with `max_steps=3`.”

⚠️ Defend it: what breaks and what it costs

## Failure modes

Infinite re-querying loops when the answer does not exist in the corpus. Indirect prompt injection inside a retrieved document tricking the agent into calling an external tool. Exposing raw SQL generation without read-only roles and tenant parameterization.

## Trade-offs

Higher multi-hop accuracy and cross-system synthesis vs 2–4× higher p95 latency, token cost, and observability complexity.

🧪 Self-test: answer these aloud before moving on

## Follow-up questions

How do you stop an Agentic RAG loop from calling the same failing search query three times in a row? How do you prevent prompt injection in a retrieved chunk from triggering an unauthorized tool call?

**🚧 Interview depth ends here.** You are done with this topic when you can answer the ❓ question above *aloud in about 60 seconds*: key takeaway + one example + one failure mode. Rate yourself on the recall card. Saw an unfamiliar term? Click the dotted term for a one-line definition, or press P to park it. Don't open a new tab.

**🔬 Visual cheat sheet (optional): diagram, traps and production rules**

RAG 101 Cheat Sheet · Module 13 — Agentic RAG

### 💡 Mental Model: When RAG Grows a Brain — Upgrading from a Fixed Conveyor Belt to an Investigative Researcher

Standard RAG is a rigid, one-shot conveyor belt: `Query → Vector Search → Prompt → Answer`. **Agentic RAG** turns retrieval into a set of **callable tools** orchestrated by a bounded reasoning controller. An Agentic RAG router can inspect a complex question, decompose it into sub-goals, route structured metrics to a **Read-Only SQL Tool**, route policy rules to a **Hybrid Vector Search Tool**, fetch live status from a **REST API Tool**, evaluate whether the gathered evidence is complete, and iterate within a strict step/latency budget.

![Agentic RAG Architecture: Query Planner & Router across Vector DB, SQL DB, and Live APIs with Sufficiency Loop Compound Request "Did Cluster-7 breach our v9 SLA today, and what is the remediation?" Agentic Router / Planner 1. Classify intent 2. Decompose sub-tasks 3. Dispatch tools in || budget: max_steps=3, 4.0s Tool 1: Hybrid Vector Search search_manuals("v9 SLA & fix") Returns: SLA = 99.95%, Runbook §4 Tool 2: Parameterized SQL get_uptime(cluster="Cluster-7") Returns: Today uptime = 99.81% Tool 3: Live Incident API get_active_alerts("Cluster-7") Returns: Alert E104 TLS expired Evidence Sufficiency Gate Missing E104 remediation steps? → Step 2: search_manuals("E104") ✓ All Sub-Goals Grounded! Synthesize Cited Final Response Iterative Multi-Hop Retrieval Loop (if missing hop discovered, max_steps <= 3)](../../assets/diagrams/09-rag-agentic-rag-when-rag-grows-a-brain-dynamic-routing-and-multi-hop-tools-1.svg)

Figure 7.15A — Agentic RAG routing across unstructured vector search, structured SQL, and live APIs with an iterative sufficiency check.

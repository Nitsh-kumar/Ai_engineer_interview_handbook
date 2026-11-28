---
title: "Context Window"
original_id: "6.6"
part: "06-llm-internals-inference"
priority: P0
status: todo
last_verified: ""
tags: []
---

# Context Window

## Interview question

“Why use RAG when the model accepts very large contexts?”

## Key takeaway

Treat context as a managed resource and evidence-selection problem. Fitting inside a window is only the first check.

🧩 Understand it

## Concept

The context window limits the sequence a model can condition on for a request, under its model and API contract. Count system and application instructions, messages, conversation history, tool definitions, retrieved documents, tool outputs, and generated output. Some APIs separately limit input and output or account for hidden reasoning tokens. Inspect the selected model's current documentation rather than assuming one universal accounting rule.

A large advertised window indicates capacity, not guaranteed useful recall or reasoning across every token. Effective context depends on task, position, distractors, document structure, and model behavior.

## How it works

Build a context budget before calling the model. For a simplified shared-window contract: `input tokens + reserved output tokens + margin ≤ context limit`. Separately enforce any maximum output limit. The margin covers serialization overhead and counting uncertainty, not arbitrary waste. Allocate explicit budgets to instructions, history, retrieval, and tool output; do not let the largest tool result consume everything by accident.

Truncation is a policy decision. Dropping earliest messages can remove user constraints. Dropping the end can remove the current question. Naively slicing documents can detach facts from units or exceptions. Summaries save space but can omit conditions and introduce inaccuracies; retain identifiers and source references so important claims can be rechecked.

Research demonstrated lost-in-the-middle behavior: the tested models often used relevant information less reliably when it appeared in the middle of long inputs. This is an empirical result for tested systems, not a law that every newer model has identical failure curves. Evaluate evidence at different positions using your chosen model. [Lost in the Middle](https://aclanthology.org/2024.tacl-1.9/).

## Example

A hypothetical 32,000-token budget reserves 4,000 for output and 1,000 for overhead/margin, leaving 27,000 for input. Instructions and tool schemas consume 3,000, conversation consumes 6,000, and the question consumes 500; retrieval and tool results share the remaining 17,500. If one tool returns 80,000 tokens of logs, summarize or filter them before admission rather than hoping the provider preserves the right section.

For an invoice dispute, retain the current user question, tenant and authorization constraints, relevant contract clauses, selected invoice lines, and tool-call facts. Remove irrelevant chat and duplicate document boilerplate first. If a historic detail is omitted, mark that uncertainty rather than generating a confident recollection from a lossy summary.

🗣️ Say it: your ~60-second answer

## Strong answer

“A large window does not make every corpus appropriate to send. Retrieval selects current, authorized evidence for the particular question, reduces irrelevant input, and supports source traceability. It can reduce input cost and latency, although retrieval itself can miss evidence. For a small document set, direct long-context input may work well. I would compare both approaches on task success, evidence coverage, cost, and latency, then choose from measurements.”

⚠️ Defend it: what breaks and what it costs

## Failure modes

Silent truncation can remove safety-critical constraints or source evidence. Repeated retrieval can accumulate duplicate passages. Tool outputs can include hostile instructions, so extra context also increases the untrusted-input surface. A context-fitting request may still fail because the output allowance is too small. Logging full context without a privacy policy can expose customer records.

See [RAG](../09-rag/README.md) for selecting evidence, [Agents](../10-agents/README.md) for growing interaction histories, and [AI System Design](../12-ai-system-design/README.md) for request admission and latency budgets.

## Trade-offs

Long context can simplify tasks that need many mutually dependent passages. Retrieval can lower input volume and improve focus but adds indexing, permissions, ranking, and freshness work. Summaries improve compactness at the cost of information loss. Choose the smallest context that reliably contains the evidence required for the task, then test difficult cross-document cases.

🧪 Self-test: answer these aloud before moving on

## Follow-up questions

- Is conversation history permanent model memory? Usually it is supplied context or application-managed state.
- Can more retrieved chunks lower quality? Yes; irrelevant or contradictory evidence can distract the model and crowd out useful material.
- How do agents manage tool results? Apply tool-specific filtering, budgets, summaries, and durable external state.

**🚧 Interview depth ends here.** You are done with this topic when you can answer the ❓ question above *aloud in about 60 seconds*: key takeaway + one example + one failure mode. Rate yourself on the recall card. Saw an unfamiliar term? Click the dotted term for a one-line definition, or press P to park it. Don't open a new tab.

**🔬 Visual cheat sheet (optional): diagram, traps and production rules**

VISUAL CHEAT SHEET **Context Window Budgeting & Prompt Prefix Caching Architecture**

**💡 Mental Model:** Treat the context window not as a "free infinite text dump," but as **L1 CPU cache with strict byte-order alignment**. Modern inference engines (vLLM APC, SGLang RadixAttention, OpenAI/Anthropic/Gemini Prefix Caching) hash your prompt in fixed token blocks from left to right. If the **first *N* tokens are byte-for-byte identical** across requests, the engine skips prefill compute and reuses the KV cache from GPU memory—cutting Time-To-First-Token (TTFT) by 70–85% and input token cost by 50–90%. Put a single changing timestamp or user ID at token #10, and you invalidate 100% of the cache downstream!

![Context Window Budget Layout for Prefix Caching and Lost in the Middle U-Curve](../../assets/diagrams/06-llm-internals-inference-context-window-1.svg)

Figure 6.4: Prefix-cache-aligned prompt layout (top), the "Lost in the Middle" U-shaped recall curve (bottom left), and prefix cache busting anti-patterns (bottom right).

### ✅ When It Shines

- **Prefix Caching + Long System Prompts:** Allows rich 4,000-token system rubrics, tool schemas, and few-shot examples at virtually zero marginal latency or cost.
- **Edge-Reordered RAG Context:** Placing the highest-reranked chunks at the very beginning and very end of the retrieved block exploits primacy/recency bias.

### ⚠️ When It Struggles / Traps

- **Advertised vs Effective Context Length:** A model advertising a 128k–1M context window often degrades sharply on multi-hop reasoning beyond 32k–64k tokens ("context rot").
- **Non-deterministic dict serialization:** Unsorted JSON keys in tool schemas or RAG metadata randomly bust prefix cache hashes across pods.

### 🎯 ~4-YoE Production Rule

- **Strict Token Budget Equation:** Enforce *T*<sub>system</sub> + *T*<sub>tools</sub> + *T*<sub>history</sub> + *T*<sub>RAG</sub> + *T*<sub>max_output</sub> ≤ 0.85 × *C*<sub>effective</sub> in middleware before calling the LLM.
- **Freeze the prefix:** Never inject `uuid4()`, `datetime.now()`, or dynamic user profile dicts into the top of the system prompt; append them in the final user turn.

<a id="llm-kv-cache"></a>

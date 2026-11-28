---
title: "Reasoning / Thinking Models & Effort Routing in Production"
original_id: "6.24"
part: "07-prompting-and-model-selection"
priority: P1
status: todo
last_verified: ""
tags: []
---

# Reasoning / Thinking Models & Effort Routing in Production

**📌 Priority P1 / Optional Specialist Depth:** Master the P0 core foundations first. Study the full internals below when interviewing for roles involving self-hosted GPU serving, fine-tuning, voice/vision pipelines, or advanced multi-hop RAG architectures; otherwise focus on the high-level trade-offs and when-to-use boundaries.

## Interview question

“We replaced our standard instruct model with a reasoning model across our customer support agent. Accuracy on complex billing disputes jumped by 22%, but our p95 latency went from 1.2s to 11s, API costs tripled, and 5% of responses came back completely blank. What went wrong and how do you redesign this?”

## Key takeaway

Treat test-time reasoning as an elastic compute resource: route routine queries to fast System-1 models, reserve System-2 thinking budgets for complex or verifier-failed tasks, and always separate `thinking_budget` from visible `max_tokens`.

🧩 Understand it

## Concept

**Reasoning (or "Thinking") Models** trade inference-time compute for substantially higher accuracy on complex logic, coding, math, and multi-constraint planning tasks. Unlike standard instruction-tuned models where compute per output response is fixed to the length of the visible answer, reasoning models trained with **Reinforcement Learning with Verifiable Rewards (RLVR / GRPO)** generate an internal chain-of-thought trace (`<think>...</think>` or encrypted reasoning tokens) before producing the final user-visible output.

In production architectures, treating every model call as a high-effort reasoning pass destroys unit economics and p95 latency SLAs. Production systems pair fast, non-thinking models with reasoning models behind an **Effort / Complexity Router**.

## How it works

- **Test-Time Compute Scaling Laws:** Accuracy on verifiable tasks scales log-linearly with the number of inference-time reasoning tokens generated, up to a task-dependent saturation point. During the thinking phase, the model explores candidate solutions, verifies intermediate equations or schema constraints, and backtracks ("Wait, that join duplicates rows when...").
- **Token Billing & Provider-Specific Context Lifecycle:** Reasoning tokens are generated autoregressively by the decoder, meaning they consume full decode HBM bandwidth and are billed at the model's **output token rate**. How reasoning content is handled in multi-turn history depends strictly on the provider API contract:
  
  - **Anthropic Claude Extended Thinking & Preserved Thinking:** Treat assistant message history as **append-only**. Preserve the exact API-returned `thinking` and `redacted_thinking` content blocks (including their cryptographic `signature`) verbatim across turns—both during multi-step `tool_use` / `tool_result` loops and across subsequent user turns when the model and preceding prompt prefix remain compatible. Preserving signed thinking blocks avoids signature validation errors, maintains reasoning continuity in agentic workflows, and enables preserved-thinking prompt-cache reuse. When long conversations require context trimming, use server-side context editing (`clear_thinking_20251015` via `context_management`) or compaction (`compact_20260112`), and only strip thinking blocks client-side under an explicit compatibility policy when switching to a model or provider that cannot ingest Claude thinking blocks.
  - **OpenAI o-series / Responses API:** Hidden reasoning tokens are not exposed as raw text; when chaining tool calls or stateful turns in the Responses API, pass `previous_response_id` or returned encrypted reasoning items according to the endpoint schema.
  - **Open-Weight Reasoning Chat Templates (e.g., DeepSeek-R1):** Raw `<think>...</think>` tags emitted in text completions are stripped when building subsequent completed user turns so the KV cache does not bloat. Never attempt to fabricate or rewrite hidden reasoning text.
- **Adaptive Effort Routing:** A lightweight router inspects the incoming query and routes routine requests to a low-latency non-thinking tier (or sets `thinking_budget = 0`), escalating multi-step reasoning, ambiguous edge cases, or failed-verifier retries to the high-effort reasoning tier.

## Example

Production complexity router and provider-contract-aware reasoning history formatter (preserving Claude signed thinking blocks across turns unless cross-provider stripping is explicitly requested):

```python
import re
from dataclasses import dataclass

THINK_PATTERN = re.compile(r"<think>.*?</think>\s*", flags=re.DOTALL)

@dataclass
class RouteConfig:
    model: str
    thinking_budget: int
    max_output_tokens: int

def select_effort_route(query: str, num_tools: int, is_retry: bool = False) -> RouteConfig:
    """Routes queries to fast vs reasoning tiers with explicit token budgets."""
    hard_signals = ("reconcile", "sql", "prove", "optimize", "root cause", "compare all")
    is_complex = is_retry or num_tools > 3 or any(k in query.lower() for k in hard_signals)

if not is_complex:
        return RouteConfig(model="fast-instruct-tier", thinking_budget=0, max_output_tokens=1024)
    return RouteConfig(
        model="reasoning-tier",
        thinking_budget=2048,
        # Always reserve max_output_tokens > thinking_budget + expected visible answer!
        max_output_tokens=2048 + 1024,
    )

def format_assistant_history_for_contract(
    content_blocks: list[dict] | str,
    provider_contract: str,
    in_active_tool_loop: bool = False,
    drop_incompatible_thinking: bool = False,
) -> list[dict] | str:
    """
    Formats assistant history per provider contract:
    - 'anthropic_messages': append-only by default (preserves 'thinking' and 'redacted_thinking'
      blocks with their cryptographic 'signature' across tool loops and new user turns for
      preserved-thinking cache reuse). Only strips thinking blocks if drop_incompatible_thinking=True
      (e.g., when migrating conversation state to a non-Claude model) and not in an active tool loop.
    - 'open_weight_think_tags': strips raw <think>...</think> text blocks across completed turns.
    """
    if provider_contract == "anthropic_messages" and isinstance(content_blocks, list):
        if drop_incompatible_thinking and not in_active_tool_loop:
            return [b for b in content_blocks if b.get("type") not in ("thinking", "redacted_thinking")]
        # Preserve 'thinking', 'redacted_thinking' (with signature), 'tool_use', and 'text' verbatim
        return [dict(b) for b in content_blocks]
    if provider_contract == "open_weight_think_tags" and isinstance(content_blocks, str):
        return THINK_PATTERN.sub("", content_blocks).strip()
    return content_blocks
```

🗣️ Say it: your ~60-second answer

## Strong answer

“Three classic reasoning-model traps occurred. First, the 5% blank responses happened because `max_tokens` was kept at the old instruct setting (e.g., 1,024 tokens); on hard queries, the model spent all 1,024 tokens inside its internal reasoning budget and hit `finish_reason='length'` before emitting a single visible answer token. Second, latency and cost spiked because 100% of traffic—including simple greetings and status lookups—was routed through a slow System-2 thinking pass billed at output-token prices. Third, multi-turn history was not managed according to the model's API contract: for open-weight models like DeepSeek-R1, re-sending raw `<think>` text across completed user turns bloats the KV cache, whereas for Anthropic Claude, mutating or stripping signed `thinking` / `redacted_thinking` blocks breaks active tool loops and invalidates preserved-thinking prompt cache across turns. I would fix this by (1) placing a lightweight complexity router in front so routine turns use a fast non-thinking model, (2) setting `max_completion_tokens = thinking_budget + visible_budget` with a fallback if `finish_reason == 'length'`, and (3) handling reasoning history per the exact provider contract—keeping Claude assistant messages append-only with server-side `clear_thinking_20251015` / `compact_20260112` when context grows, or stripping raw `<think>` tags on open-weight text templates.”

⚠️ Defend it: what breaks and what it costs

## Failure modes

Unbounded thinking budgets on unsolvable or contradictory user prompts can burn 16,000+ output tokens per request. Violating the provider's reasoning-history contract—either by stripping/mutating Claude's signed `thinking` / `redacted_thinking` blocks (breaking tool continuation and invalidating preserved-thinking cache) or by re-injecting raw open-weight `<think>` tags across completed user turns—causes API validation errors, lost cache hits, or KV-cache bloat.

## Trade-offs

Higher `thinking_budget` increases pass@1 accuracy on algorithmic and multi-constraint tasks, but linearly increases Time-To-First-Visible-Token and output token cost.

🧪 Self-test: answer these aloud before moving on

## Follow-up questions

- How does prompting a reasoning model differ from prompting a standard instruct model? Do not force rigid step-by-step templates or few-shot Chain-of-Thought scripts on RL-trained reasoning models—they already have an learned internal search policy and rigid CoT prompts can actually degrade their accuracy. Instead, specify clear goal states, constraints, and edge-case rules.
- How do you handle UX when TTFT for the visible answer takes 6 seconds of thinking? Stream reasoning summaries or high-level status phases (`"Analyzing invoice line items..."`) to the client so the user sees immediate liveness while thinking tokens execute.

**🚧 Interview depth ends here.** You are done with this topic when you can answer the ❓ question above *aloud in about 60 seconds*: key takeaway + one example + one failure mode. Rate yourself on the recall card. Saw an unfamiliar term? Click the dotted term for a one-line definition, or press P to park it. Don't open a new tab.

**🔬 Visual cheat sheet (optional): diagram, traps and production rules**

VISUAL CHEAT SHEET **Test-Time Compute Scaling (`<think>` Tokens) & Adaptive Complexity Routing**

**💡 Mental Model:** Standard instruct models operate like Kahneman's **System 1 (Fast Reflex)**: they emit the very first token of the final answer immediately after prefill, committing to a trajectory before working through edge cases. **Reasoning / Thinking Models** (OpenAI o1/o3/o4-mini, DeepSeek-R1, Claude Extended Thinking, Gemini Thinking) operate like **System 2 (Deliberate Scratchpad)**: trained via Verifiable RL (GRPO), they allocate a hidden or inspectable budget of `thinking_tokens` (`<think>...</think>`) to decompose constraints, test hypotheses, spot contradictions, and backtrack *before* emitting the visible user response.

![Effort Router and Thinking Token Budget Lifecycle in Production](../../assets/diagrams/07-prompting-and-model-selection-reasoning-thinking-models-and-effort-routing-in-production-1.svg)

Figure 6.11: Complexity-based Effort Router splitting traffic between low-latency System-1 models and test-time-compute System-2 reasoning models.

### ✅ When It Shines

- **Constraint-Heavy Planning & Code/SQL:** Multi-table SQL joins, financial reconciliation, formal verification, and multi-constraint scheduling where one-shot decoding fails.
- **Offline Data Curation & Judge Rubrics:** Generating verified gold SFT datasets or root-cause analysis where latency is secondary to accuracy.

### ⚠️ When It Struggles / Traps

- **"Overthinking" Simple Queries:** Sending a simple intent classification or greeting to a reasoning model wastes 1,500 thinking tokens and adds 4–10 seconds of silent wait time before the first visible character streams.
- **`max_tokens` Truncation Before Final Answer:** Setting `max_completion_tokens=500` on a thinking model causes it to exhaust all 500 tokens inside `<think>` and return an empty visible response!

### 🎯 ~4-YoE Production Rule

- **Bound `thinking_budget` / `reasoning_effort` per route:** Dynamically set `reasoning_effort` (`"low"`, `"medium"`, `"high"`) or `thinking_budget` (e.g., `1024` vs `8192` tokens) via an upstream classifier.
- **Follow the exact model/API contract for reasoning history:** Under Anthropic Claude's Extended Thinking and Preserved Thinking contracts, treat assistant history as **append-only**—preserve returned `thinking` and `redacted_thinking` blocks (with their cryptographic `signature`) verbatim across tool-use loops and subsequent compatible user turns so the server can verify signatures and reuse preserved-thinking KV cache; use server-side context editing (`clear_thinking_20251015`) or compaction (`compact_20260112`) when trimming long histories, and only drop thinking blocks when migrating history across incompatible models/providers. OpenAI Responses API uses `previous_response_id` or encrypted reasoning items; open-weight text templates (e.g., DeepSeek-R1) strip raw `<think>` tags across completed user turns. Never expose or fabricate hidden reasoning.

<a id="llm-multimodal-vision-voice"></a>

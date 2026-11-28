---
title: "Reasoning loop, planning, and stopping"
original_id: "8.2"
part: "10-agents"
priority: P0
status: todo
last_verified: ""
tags: []
---

# Reasoning loop, planning, and stopping

```python
import asyncio, hashlib, json, time
from dataclasses import dataclass

@dataclass
class AgentBudget:
    max_steps: int = 6
    max_tokens: int = 12_000
    timeout_sec: float = 25.0
    max_duplicate_calls: int = 1

async def run_production_agent_loop(goal: str, llm, tool_registry: dict, budget: AgentBudget) -> dict:
    messages = [{"role": "system", "content": "Solve the user goal using tools. Cite tool outputs."},
                {"role": "user", "content": goal}]
    call_counts: dict[str, int] = {}
    tokens_used = 0

    async with asyncio.timeout(budget.timeout_sec):
        for step in range(1, budget.max_steps + 1):
            resp = await llm.chat(messages=messages, tools=list(tool_registry.values()))
            tokens_used += resp.usage.total_tokens

            if not resp.tool_calls:
                return {"status": "completed", "steps": step, "tokens": tokens_used, "answer": resp.content}

            if tokens_used > budget.max_tokens:
                break  # Exit loop and synthesize best-effort partial response

            messages.append(resp.to_message())
            for tc in resp.tool_calls:
                fingerprint = hashlib.sha256(
                    f"{tc.name}:{json.dumps(tc.arguments, sort_keys=True)}".encode()
                ).hexdigest()[:16]
                call_counts[fingerprint] = call_counts.get(fingerprint, 0) + 1

                if call_counts[fingerprint] > budget.max_duplicate_calls:
                    obs = {"error": "DUPLICATE_TOOL_CALL_BLOCKED", "hint": "Use different arguments or finish."}
                else:
                    obs = await execute_validated_tool(tool_registry[tc.name], tc.arguments)

                messages.append({"role": "tool", "tool_call_id": tc.id, "content": json.dumps(obs)[:4000]})

    # Graceful degradation when step or token ceiling is reached
    final = await llm.chat(
        messages=messages + [{"role": "system", "content": "Budget reached. Summarize verified findings and remaining open items."}],
        tool_choice="none",
    )
    return {"status": "partial_budget_exhausted", "steps": budget.max_steps, "tokens": tokens_used, "answer": final.content}
```

## Interview question

“How do you prevent an agent from running forever?”

## Key takeaway

Control the loop in code. A plan guides work; observations and validation determine progress.

🧩 Understand it

## Concept

The reasoning loop repeatedly turns the current objective and observations into either an action or a final answer. Planning is the representation of intended intermediate steps. A plan is a proposal, not evidence that its steps succeeded.

## How it works

The runtime assembles instructions, relevant state, tool descriptions, and observations. The model returns a final response or tool calls. Code validates calls, executes allowed actions, records results, and invokes the model again. Some models perform internal reasoning; the application does not need a verbatim hidden reasoning trace. Record observable decisions, tool arguments, outcomes, and concise rationales when useful.

Use independent limits: maximum steps, maximum total time, maximum tool cost, maximum model tokens, and maximum repeated failures. Detect repeated identical calls without new evidence. Terminate with a clear partial result when the budget expires. A fixed step limit alone does not stop one tool from blocking indefinitely.

A plan may be a short checklist stored in state. Replan only when observations invalidate it. Verify completion with explicit conditions such as “all required files inspected and all supported findings have evidence.” Avoid letting the same model merely declare its own unverified success.

## Example

An agent diagnosing failed ingestion plans to inspect parsing, embedding, and database writes. It discovers parsing succeeded but the embedding API returned rate limits. It narrows the investigation to concurrency and retry behavior instead of continuing unrelated database checks.

🗣️ Say it: your ~60-second answer

## Strong answer

“I set a run deadline, step and cost budgets, and tool-specific timeouts. I track repeated calls and failure counts. Completion depends on explicit task criteria, not only the model saying done. If the run cannot finish, I persist its state and return the completed work plus the blocker.”

⚠️ Defend it: what breaks and what it costs

## Failure modes

A model keeps revising a plan without acting. A retry loop survives beyond the user deadline. A planner marks a task complete although the tool returned an error. A watchdog cancels the run after the external action already committed.

## Trade-offs

Plan-first execution helps long tasks but adds overhead to simple ones. Frequent replanning can react to change while also increasing cost and drift. Prefer short plans with observable completion conditions.

🧪 Self-test: answer these aloud before moving on

## Follow-up questions

How do budgets propagate to child tasks? Can cancellation stop an external mutation? How do you distinguish useful repeated polling from a loop?

**🚧 Interview depth ends here.** You are done with this topic when you can answer the ❓ question above *aloud in about 60 seconds*: key takeaway + one example + one failure mode. Rate yourself on the recall card. Saw an unfamiliar term? Click the dotted term for a one-line definition, or press P to park it. Don't open a new tab.

**🔬 Visual cheat sheet (optional): diagram, traps and production rules**

VISUAL CHEAT SHEET**ReAct vs. Plan-and-Execute & The 4 Loop Circuit Breakers**

**💡 Mental Model:** A raw `while True:` agent loop in production is a blank check handed to a probabilistic token generator. Production agent runtimes enforce **Four Hard Guardrails** on every iteration: (1) **Max Iterations** (`step < MAX_STEPS`), (2) **Token/Cost Ceiling** (`spent_usd < BUDGET`), (3) **Wall-Clock Deadline** (`asyncio.timeout`), and (4) **Cycle/Stagnation Detection** (hashing `(tool_name, canonical_args)` to block identical repeated calls).

![Bounded Agent Reasoning Loop and Guardrails](../../assets/diagrams/10-agents-reasoning-loop-planning-and-stopping-1.svg)

Figure 8.2 — Production reasoning loop: the application runtime (not the LLM) enforces step budgets, duplicate-action detection, observation truncation, and post-condition verification.

### ✅ ReAct vs. Plan-and-Execute

- **ReAct (Reason+Act):** Best when each observation heavily changes the next action (e.g., log triage).
- **Plan-and-Execute:** Planner LLM creates a multi-step DAG upfront; cheap faster worker models execute steps; replanner adjusts only on failure.

### ⚠️ Common Loop Failure Traps

- **Oscillating tool calls:** Calling `search("foo")`, getting 0 hits, calling `search("foo ")` 15 times.
- **Premature "Done":** Model claims task succeeded after a tool returned an HTTP 400 error message.

### 🎯 ~4-YoE Production Rule

- Canonicalize and hash `(tool_name, json.dumps(args, sort_keys=True))`. If seen ≥ 2 times, inject a hard system error blocking that call.
- When `max_steps` trips, force one final `tool_choice="none"` synthesis call returning gathered evidence + unresolved gaps.

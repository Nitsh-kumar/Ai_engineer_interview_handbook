---
title: "Agent, workflow, and the decision to use either"
original_id: "8.1"
part: "10-agents"
priority: P0
status: todo
last_verified: ""
tags: []
---

# Agent, workflow, and the decision to use either

```python
# Hybrid Router + Bounded Agent Pattern (Production Pattern 2 + 5)
from typing import Literal
from pydantic import BaseModel, Field

class RouteDecision(BaseModel):
    route: Literal["deterministic_sql_workflow", "doc_rag_workflow", "investigative_agent"]
    confidence: float = Field(ge=0.0, le=1.0)
    reason: str

async def dispatch_request(user_query: str, tenant_id: str, llm_client) -> dict:
    # Step 1: Cheap, fast structured classification (Pattern 2: Routing)
    decision: RouteDecision = await llm_client.parse_structured(
        model="gpt-4o-mini",
        system="Classify request into the lowest-autonomy handler capable of solving it.",
        prompt=user_query,
        response_model=RouteDecision,
    )
    # Step 2: Only escalate to multi-step agent when open-ended investigation is required
    if decision.route == "deterministic_sql_workflow" and decision.confidence >= 0.85:
        return await run_fixed_billing_workflow(user_query, tenant_id)
    if decision.route == "doc_rag_workflow" and decision.confidence >= 0.80:
        return await run_fixed_rag_pipeline(user_query, tenant_id)
    # Fallback to strictly bounded investigative agent (max 4 steps, $0.08 budget)
    return await run_bounded_agent(user_query, tenant_id, max_steps=4, max_cost_usd=0.08)
```

## Interview question

“When would you replace a workflow with an agent?”

## Key takeaway

An agent delegates control-flow decisions to a model. Architecture should follow task uncertainty, not terminology.

🧩 Understand it

## Concept

A workflow follows a path defined in code. An agent lets a model choose some of that path at runtime: which tool to use, what arguments to supply, or whether more investigation is required. Both can call an LLM. Using an LLM does not by itself make a system an autonomous agent.

## How it works

A deterministic document pipeline can always parse, validate, extract, and store in that order. Its extraction stage may be probabilistic, but its control flow remains fixed. An investigative agent receives an objective, examines observations, selects an action, receives the result, and decides the next action. Autonomy is bounded by the actions the runtime exposes and the decisions it delegates.

Choose a workflow when valid steps are known, auditability matters, or the cost of a wrong branch is high. Choose an agent when steps depend strongly on discoveries that cannot reasonably be encoded ahead of time. A useful middle ground is a fixed workflow containing one bounded agent stage.

## Example

For a code migration assistant, a workflow retrieves source, runs checks, proposes edits, and runs tests. An agent inside the diagnosis stage may choose which related function to inspect. Applying changes to production need not become autonomous just because diagnosis is dynamic.

🗣️ Say it: your ~60-second answer

## Strong answer

“I would first identify a decision the workflow cannot handle well. If investigation needs different tools depending on intermediate results, I would let a model choose those steps within a budget. I would keep validation, authorization, and deployment rules in code. Then I would compare success rate, latency, and cost against the existing workflow.”

⚠️ Defend it: what breaks and what it costs

## Failure modes

An agent repeats searches, invents a missing capability, or chooses an unnecessary action. A workflow can also fail when its fixed path assumes every document parses correctly. Excess autonomy broadens the failure surface without necessarily improving outcomes.

## Trade-offs

Fixed paths are easier to test and predict. Dynamic paths handle variable tasks but require more observability and more representative evaluations. Start with the least autonomy that solves the problem.

🧪 Self-test: answer these aloud before moving on

## Follow-up questions

Which branching decisions genuinely require a model? Can a router plus fixed handlers solve the problem? What does the application do when confidence is low?

**🚧 Interview depth ends here.** You are done with this topic when you can answer the ❓ question above *aloud in about 60 seconds*: key takeaway + one example + one failure mode. Rate yourself on the recall card. Saw an unfamiliar term? Click the dotted term for a one-line definition, or press P to park it. Don't open a new tab.

**🔬 Visual cheat sheet (optional): diagram, traps and production rules**

VISUAL CHEAT SHEET**Workflow vs. Autonomous Agent — Train Tracks vs. Off-Road GPS**

**💡 Mental Model:** Think of a **Workflow** as a high-speed train on fixed rails: the LLM powers individual stations (summarizing, classifying, extracting), but application code strictly dictates the next track. An **Agent** is an off-road vehicle with a GPS: the model inspects live terrain (tool observations) and dynamically chooses which road to take next, how many turns to make, and when it has arrived.

1. **Prompt Chaining:** Sequential steps with deterministic code gates (`GateCheck`) between LLM calls.
2. **Routing:** A lightweight classifier/router directs input to a specialized downstream prompt, model tier, or handler.
3. **Parallelization (Sectioning / Voting):** Independent subtasks or safety guardrails run concurrently via `asyncio.gather` and merge deterministically.
4. **Orchestrator-Workers:** A central planner dynamically breaks an open-ended task into runtime sub-tasks and dispatches worker calls.
5. **Evaluator-Optimizer / Autonomous Loop:** Generator + Critic loop or full tool-using ReAct loop bounded by explicit step/token/cost budgets.

![5 Production Workflow and Agent Patterns](../../assets/diagrams/10-agents-agent-workflow-and-the-decision-to-use-either-1.svg)

Figure 8.1 — The 5 production control architectures: always start at Pattern 1–3 (deterministic workflows) and only escalate to Pattern 4–5 when the sequence of required tools cannot be known before inspecting intermediate observations.

### ✅ When Workflows (1–3) Shine

- Sequence of steps is known ahead of time (e.g., parse → classify → retrieve → draft).
- Strict P95 latency SLOs (< 3s) and predictable per-request token cost are required.
- Compliance/audit requires deterministic state transitions and repeatable unit tests.

### ⚠️ When Full Agents (5) Struggle

- Compounding error rates: 10 steps at 95% per-step accuracy yields only 0.95<sup>10</sup> ≈ 59.8% end-to-end reliability.
- Runaway retry loops when a tool returns ambiguous empty results and the model keeps re-querying.
- Unbounded cost amplification (5 × –20 × token burn compared to a routed workflow).

### 🎯 ~4-YoE Production Rule

- **Hybrid Default:** Build a deterministic outer workflow (state machine) and embed bounded 2–4 step micro-agents only inside nodes that genuinely need dynamic tool exploration.
- Never grant an LLM control over credentials, RBAC filtering, or loop termination criteria.

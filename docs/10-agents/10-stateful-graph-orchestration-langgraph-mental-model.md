---
title: "Stateful graph orchestration (LangGraph mental model)"
original_id: "8.10"
part: "10-agents"
priority: P1
status: todo
last_verified: ""
tags: []
---

# Stateful graph orchestration (LangGraph mental model)

## Concept

Production agent frameworks model control flow as a **stateful directed graph (StateGraph)** rather than hidden prompt chains. A graph consists of three explicit primitives: a **Typed State Schema** shared across execution, **Nodes** (pure async functions that read state and return partial state updates), and **Edges / Conditional Edges** (deterministic code routers that inspect state and select the next node, `Send` fan-out branches, or `END`).

VISUAL CHEAT SHEET**LangGraph Mental Model — Typed State, Reducers, Checkpointers & `interrupt()`**

**💡 Mental Model:** Think of LangGraph as **Redux + Durable State Machine for Agents**:

1. **State & Reducers (`Annotated[list, operator.add]`):** Nodes never mutate global state in place; they return a dictionary diff. Field reducers define whether a key is *overwritten* (last-write-wins) or *appended/merged* (`add_messages` / `operator.add` for parallel fan-out workers).
2. **Supersteps & Checkpointers:** At the end of every node superstep, the runtime serializes the state into a durable `checkpointer` (Postgres/Redis) keyed by `thread_id` (conversation/run) and `checkpoint_id` (time-travel snapshot).
3. **Human-in-the-Loop (`interrupt()` / `Command(resume=...)`):** A node calls `interrupt(payload)` to pause execution, persist the exact graph frontier to Postgres, and release the worker; resuming with `Command(resume=approval)` continues from that exact node.

![LangGraph StateGraph Reducer and Interrupt Architecture](../../assets/diagrams/10-agents-stateful-graph-orchestration-langgraph-mental-model-1.svg)

Figure 8.6 — LangGraph architecture: nodes emit partial updates merged via typed reducers and persisted at every superstep boundary.

```sql
# Production LangGraph Pattern: Typed State, Reducers, Conditional Routing & HITL Interrupt
import operator
from typing import Annotated, Literal, TypedDict
from langgraph.graph import StateGraph, START, END
from langgraph.types import interrupt, Command
from langgraph.checkpoint.memory import MemorySaver  # Use AsyncPostgresSaver in prod

class IncidentState(TypedDict):
    incident_id: str
    messages: Annotated[list[dict], operator.add]   # Append-only reducer safe for parallel nodes
    proposed_sql: str | None
    risk_tier: Literal["low", "high"]
    steps: int

async def planner_node(state: IncidentState) -> dict:
    step = state.get("steps", 0) + 1
    # Example model output proposing a remediation query
    sql = "UPDATE subscriptions SET status='ACTIVE' WHERE id=4021;"
    risk = "high" if any(k in sql.upper() for k in ("UPDATE", "DELETE", "DROP")) else "low"
    return {"proposed_sql": sql, "risk_tier": risk, "steps": step,
            "messages": [{"role": "assistant", "content": f"Proposed ({risk}): {sql}"}]}

async def human_approval_node(state: IncidentState) -> Command[Literal["execute_node", "__end__"]]:
    # Suspends execution, saves checkpoint to DB, and waits for Command(resume=...)
    decision = interrupt({
        "incident_id": state["incident_id"],
        "proposed_sql": state["proposed_sql"],
        "prompt": "Approve high-risk SQL remediation?",
    })
    if decision.get("approved") is True:
        return Command(goto="execute_node")
    return Command(goto=END, update={"messages": [{"role": "system", "content": "Rejected by human."}]})

async def execute_node(state: IncidentState) -> dict:
    return {"messages": [{"role": "tool", "content": f"Executed safely: {state['proposed_sql']}"}]}

def route_after_plan(state: IncidentState) -> Literal["human_approval_node", "execute_node", "__end__"]:
    if state["steps"] > 5:
        return END
    return "human_approval_node" if state["risk_tier"] == "high" else "execute_node"

builder = StateGraph(IncidentState)
builder.add_node("planner_node", planner_node)
builder.add_node("human_approval_node", human_approval_node)
builder.add_node("execute_node", execute_node)
builder.add_edge(START, "planner_node")
builder.add_conditional_edges("planner_node", route_after_plan)
builder.add_edge("execute_node", END)
graph = builder.compile(checkpointer=MemorySaver())
```

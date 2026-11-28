# Part 8 — Agents

## About this part

An agent is an application control loop with a model inside it. Models propose steps; application code owns credentials, permissions, execution, persistence, and termination. The examples below describe hypothetical systems, not claims about your project.

## Topics

- [Agent, workflow, and the decision to use either](01-agent-workflow-and-the-decision-to-use-either.md) — An agent delegates control-flow decisions to a model. Architecture should follow task uncertainty, not terminology. 🧩 Understand it
- [Reasoning loop, planning, and stopping](02-reasoning-loop-planning-and-stopping.md) — Control the loop in code. A plan guides work; observations and validation determine progress. 🧩 Understand it
- [Tool calling, selection, and structured outputs](03-tool-calling-selection-and-structured-outputs.md) — The model proposes; the runtime validates and executes. Schema compliance is one validation layer. 🧩 Understand it
- [State, memory, checkpoints, and recovery](04-state-memory-checkpoints-and-recovery.md) — Conversation, memory, and durable execution state are separate. Resume needs reconciliation, not blind replay. 🧩 Understand it
- [Tool failures, retries, and idempotency](05-tool-failures-retries-and-idempotency.md) — Retry transport failures according to operation semantics. A timeout is missing evidence, not proof of failure. 🧩 Understand it
- [Human-in-the-loop and production safety](06-human-in-the-loop-and-production-safety.md) — Permissions belong in trusted code. Review must be tied to the exact operation being authorized. 🧩 Understand it
- [Context management](07-context-management.md) — Keep precise state outside the prompt. Give the model the smallest sufficient evidence for its next decision. 🧩 Understand it
- [Multi-agent systems and when they are unnecessary](08-multi-agent-systems-and-when-they-are-unnecessary.md) — Use multiple agents for separable work, not to imitate an organization chart. 🧩 Understand it
- [Evaluation, observability, and release discipline](09-evaluation-observability-and-release-discipline.md) — Measure correct completion under constraints. Keep enough trace detail to explain both success and failure. 🧩 Understand it
- [Stateful graph orchestration (LangGraph mental model)](10-stateful-graph-orchestration-langgraph-mental-model.md)
- [Text-to-SQL and sandboxed code-execution agents](11-text-to-sql-and-sandboxed-code-execution-agents.md)

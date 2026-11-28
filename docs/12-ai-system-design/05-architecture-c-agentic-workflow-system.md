---
title: "Architecture C — Agentic workflow system"
original_id: "10.5"
part: "12-ai-system-design"
priority: P0
status: todo
last_verified: ""
tags: []
---

# Architecture C — Agentic workflow system

## Interview question

“Your worker crashed after a tool created a ticket but before saving the result. What happens next?”

## Key takeaway

The model proposes actions; durable application logic controls execution and recovery. “Resume” is safe only when previous effects are accounted for.

🧩 Understand it

## Concept

An agentic workflow lets a model choose bounded next actions while the application owns durable state, permissions and side effects. Begin with the least autonomous workflow that solves the problem; see Part 8 for the reasoning loop and tool interface.

## How it works

**Step 1: define a durable job contract.** The API validates an input, creates a workflow ID and stores status in PostgreSQL. Return `202 Accepted` with a status URL for work that outlives an interactive request. A queue triggers execution. Store inputs or references and the workflow definition/version needed to interpret checkpoints.

**Step 2: separate decision from execution.** A worker loads state, asks the model for a structured next action, validates that action against the current allowed tools, and records a step. Tools execute under scoped credentials. A tool may call an ordinary API or an MCP server; using MCP does not remove authorization, timeout or idempotency responsibilities.

**Step 3: make recovery explicit.** Each external side effect receives a stable operation ID. Persist intent and result. On restart, resume from committed checkpoints and reconcile unknown outcomes with the downstream service before repeating actions. A database checkpoint and an external API write are not one atomic transaction. Human approval records should bind to exact action arguments, object version, approver and expiry; altered arguments need renewed approval.

**Step 4: bound the loop.** Set maximum steps, total tokens, wall-clock duration, parallel tool calls and retry attempts. Do not let an agent repeatedly “fix” an authorization failure. Separate short model/tool waits from CPU-heavy local tools. Persist enough state to resume without storing unlimited conversation history. Use retrieval for reference material; vector storage is optional for workflows that do not search documents.

**Step 5: add operational controls.** Workers scale by runnable jobs and dependency capacity. The model limiter counts every reasoning step, not one call per workflow. Cache safe read-only tool results with freshness rules. A shared cache must never become the authoritative workflow state. Trace workflow and step IDs, attempts, tool latency and approval delays. Evaluate final outcome, action correctness and unnecessary actions, not only polished explanations.

## Example

🗣️ Say it: your ~60-second answer

## Strong answer

“The checkpoint says the step is incomplete, but the external action may have succeeded. I would use the stable operation ID to query or deduplicate at the ticket service before retrying. If that service cannot support this, the step needs reconciliation or human review. A queue retry alone cannot guarantee that the ticket is created once.”

⚠️ Defend it: what breaks and what it costs

## Failure modes

Concurrent resumes can execute the same step; use a claim/version mechanism and still protect downstream effects. A tool timeout creates an unknown outcome. A changed prompt can make old checkpoints incompatible. Agents can call valid tools with harmful arguments; schema validity is insufficient. A high-success benchmark can hide costly loops or unauthorized attempts.

## Trade-offs

A deterministic workflow is easier to test and explain when steps are known. Model-directed planning helps when tasks vary, but needs stronger bounds and evaluation. Multi-agent decomposition is justified by distinct parallel work or independent expertise, not by giving each agent a job title. More agents add coordination, token use and failure paths.

🧪 Self-test: answer these aloud before moving on

## Follow-up questions

Can two workers resume the same workflow? How do you prevent an approval race? What happens after a tool schema change? Where does conversation memory belong?

**🚧 Interview depth ends here.** You are done with this topic when you can answer the ❓ question above *aloud in about 60 seconds*: key takeaway + one example + one failure mode. Rate yourself on the recall card. Saw an unfamiliar term? Click the dotted term for a one-line definition, or press P to park it. Don't open a new tab.

**🔬 Visual cheat sheet (optional): diagram, traps and production rules**

SYSTEM DESIGN BLUEPRINT C**Durable Agentic Workflow System — Queue-Driven State Machine & HITL**

**💡 Architecture Walk-Through:** Never run a 45-second multi-step agent inside a synchronous FastAPI HTTP handler (pods restart on deploy, reverse proxies time out at 30–60s). Decouple into:

1. **API Ingress (`POST /runs` → `202 Accepted`):** Persists initial `run_id` in Postgres and pushes a step event to Redis Streams / Azure Service Bus.
2. **Stateless Worker Pool:** Pulls a step, loads the latest checkpoint from Postgres, executes one bounded node (LLM or Idempotent Tool Gateway), commits the new checkpoint, and publishes live progress events to Redis Pub/Sub → SSE.
3. **Zero-Cost HITL Suspend:** When Policy Engine flags a Tier-2 action, the worker writes `status=WAITING_APPROVAL` with `payload_sha256` and exits; the approval webhook enqueues a `RESUME_APPROVED` message hours later.

![Architecture C Durable Agentic Workflow System Blueprint](../../assets/diagrams/12-ai-system-design-architecture-c-agentic-workflow-system-1.svg)

Figure 10.4 — Architecture C: Queue-driven durable agent execution with optimistic-locked Postgres checkpoints and an idempotency outbox.

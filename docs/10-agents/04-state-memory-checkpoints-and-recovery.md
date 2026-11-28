---
title: "State, memory, checkpoints, and recovery"
original_id: "8.4"
part: "10-agents"
priority: P0
status: todo
last_verified: ""
tags: []
---

# State, memory, checkpoints, and recovery

## Interview question

“How would you resume an agent after a worker crash?”

## Key takeaway

Conversation, memory, and durable execution state are separate. Resume needs reconciliation, not blind replay.

🧩 Understand it

## Concept

State is the current run's operational data. Memory is information retained for future decisions. A checkpoint is a durable snapshot from which execution can resume. These solve different problems.

## How it works

Store run ID, authenticated principal, task status, inputs, completed steps, tool operation IDs, pending approvals, artifact references, budgets, and errors in explicit state. Short-term conversational context is not the authoritative record of whether a write committed. Long-term memory might store a verified user preference or retrieved historical finding, with provenance and retention rules.

Checkpoint before durable boundaries and after important results. Persist large files separately and keep stable references plus hashes or versions in state. On recovery, load a checkpoint, verify its schema version, and reconcile external effects before replaying uncertain steps. A checkpoint taken immediately before `create_ticket` cannot prove whether that call later succeeded.

Frameworks differ in when they persist, whether a node reruns on resume, and how concurrent updates merge. Treat a framework's replay behavior as part of the application contract. A database-backed checkpointer does not automatically give external side effects exactly-once execution.

## Example

A long document investigation stores the processed document versions and findings after each batch. The worker dies after creating a report object but before saving its identifier. Recovery searches by stable operation ID, links the existing object, and resumes remaining work.

🗣️ Say it: your ~60-second answer

## Strong answer

“I would load durable run state and identify the last confirmed step. For any external write with an uncertain result, I would look up its stable operation ID before retrying. I would then resume remaining work with the same authorization scope and budgets. I would test recovery at boundaries before and after each side effect.”

⚠️ Defend it: what breaks and what it costs

## Failure modes

Conversation history grows indefinitely. Memory preserves an incorrect fact. A resumed node repeats a payment or message. A new deployment cannot read old state. Two workers both believe they own a run. Use ownership leases or transactional claims where execution requires a single owner; a lease still requires careful handling of expired workers.

## Trade-offs

Frequent checkpoints reduce lost work but increase write volume. Minimal state is cheap but makes debugging difficult. Persist the facts required for recovery and audit, while applying retention and access controls.

🧪 Self-test: answer these aloud before moving on

## Follow-up questions

What if a checkpoint contains secrets? How do you migrate saved state after deployment? How do parallel workers update findings without overwriting one another?

**🚧 Interview depth ends here.** You are done with this topic when you can answer the ❓ question above *aloud in about 60 seconds*: key takeaway + one example + one failure mode. Rate yourself on the recall card. Saw an unfamiliar term? Click the dotted term for a one-line definition, or press P to park it. Don't open a new tab.

**🔬 Visual cheat sheet (optional): diagram, traps and production rules**

VISUAL CHEAT SHEET**Ephemeral Working State vs. Durable Checkpoints vs. Long-Term Memory**

**💡 Mental Model:** Separate three storage concerns that candidates frequently conflate:

1. **Working State (CPU Registers / Scratchpad):** Typed task variables (`step_count`, `verified_facts`, `pending_approvals`) active during the current run.
2. **Durable Checkpoint (Database Save-Game):** Versioned snapshot persisted after every node transition (`thread_id`, `checkpoint_id`) enabling crash recovery and HITL pause/resume without re-running completed side effects.
3. **Long-Term Cross-Session Memory (Filing Cabinet):** Scoped user preferences or episodic facts stored with provenance, TTL, and tenant isolation.

![Agent Checkpoint and Crash Reconciliation Flow](../../assets/diagrams/10-agents-state-memory-checkpoints-and-recovery-1.svg)

Figure 8.4 — Crash reconciliation protocol: persist deterministic `idempotency_key` before executing a mutating tool so a replacement worker can reconcile rather than blindly re-executing.

### ✅ Structured State Design

- Store typed fields (`customer_id`, `verified_evidence_ids`, `completed_tool_keys`) rather than raw chat transcripts alone.
- Enables multi-day pause/resume for human approvals with zero compute waste while waiting.

### ⚠️ Memory Poisoning Traps

- Prompt injection inside a retrieved email tricking the agent into saving a malicious rule in long-term user memory.
- Replaying an old checkpoint after a tool schema or business policy changed without version checks.

### 🎯 ~4-YoE Production Rule

- Always version checkpoints (`schema_version`) and persist an intent log entry *before* firing external write calls.

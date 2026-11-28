---
title: "Multi-agent systems and when they are unnecessary"
original_id: "8.8"
part: "10-agents"
priority: unset
status: todo
last_verified: ""
tags: []
---

# Multi-agent systems and when they are unnecessary

## Interview question

“Why would you use multiple agents rather than one agent with several tools?”

## Key takeaway

Use multiple agents for separable work, not to imitate an organization chart.

🧩 Understand it

## Concept

A multi-agent system has separate model-driven workers with distinct contexts or responsibilities. Multiple prompts in one fixed pipeline do not automatically need independent agents.

## How it works

An orchestrator decomposes work, assigns explicit inputs and deliverables, collects results, and resolves dependencies. Effective parallel tasks are mostly independent: researching three APIs, inspecting separate modules, or reviewing different risk areas. Each worker needs a scope, budget, output contract, and ownership boundary.

Separate contexts can reduce distraction. However, messages lose detail and synchronization costs time. Shared mutable files create conflicts. Prefer immutable inputs and distinct outputs followed by a controlled merge. A central owner should validate source claims and integration. Do not assume majority voting among agents gives independent evidence; they may share the same blind spot.

## Example

For a handbook, workers research different topic groups and produce separate chapter files. One owner checks terminology and links. For a single SQL query, spawning planner, critic, and optimizer agents may add cost without improving the answer.

🗣️ Say it: your ~60-second answer

## Strong answer

“I would use multiple agents when tasks are independently parallelizable or need separate contexts. I would define ownership so workers do not edit the same artifact. I would measure wall-clock improvement and final quality against a single-agent baseline, including total tokens and merge failures. I would avoid it for tightly coupled sequential work.”

⚠️ Defend it: what breaks and what it costs

## Failure modes

Workers duplicate research, disagree on assumptions, overwrite files, or wait cyclically for each other. Parallel API traffic exceeds a shared rate limit. The orchestrator accepts unsupported conclusions. A failed worker blocks all useful partial results.

## Trade-offs

Parallelism can reduce elapsed time while increasing total compute. Specialization can improve focus while increasing integration complexity. Bound delegation depth and share global resource budgets.

🧪 Self-test: answer these aloud before moving on

## Follow-up questions

How do you propagate cancellation? What if one worker returns low-quality results? How do you avoid nested delegation exhausting the budget?

**🚧 Interview depth ends here.** You are done with this topic when you can answer the ❓ question above *aloud in about 60 seconds*: key takeaway + one example + one failure mode. Rate yourself on the recall card. Saw an unfamiliar term? Click the dotted term for a one-line definition, or press P to park it. Don't open a new tab.

**🔬 Visual cheat sheet (optional): diagram, traps and production rules**

VISUAL CHEAT SHEET**Single-Agent vs. Multi-Agent — The Context & Tool-Isolation Litmus Test**

**💡 Mental Model:** Do NOT split one agent into five "role-playing" agents if they all need the same context and tools—that only multiplies token cost and coordination latency. Split into specialized sub-agents ONLY when: (1) tool count exceeds ~ 15–20 distinct tools causing selection confusion, (2) a sub-task requires heavy noisy context (e.g., reading 40 log files) that should return only a 200-token distilled summary to the parent coordinator, or (3) sub-tasks require strictly separated security credentials.

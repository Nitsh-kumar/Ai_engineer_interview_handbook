---
title: "Evaluation, observability, and release discipline"
original_id: "8.9"
part: "10-agents"
priority: unset
status: todo
last_verified: ""
tags: []
---

# Evaluation, observability, and release discipline

## Interview question

“How do you know an agent improved after changing its prompt?”

## Key takeaway

Measure correct completion under constraints. Keep enough trace detail to explain both success and failure.

🧩 Understand it

## Concept

Evaluate an agent by outcomes and the path used to achieve them. A fluent final response can hide unauthorized actions, unsupported claims, or excessive tool usage.

## How it works

Build a versioned set of realistic tasks with known constraints. Include easy cases, ambiguous requests, inaccessible resources, invalid tools, rate limits, worker crashes, and hostile retrieved text. Score task completion, evidence correctness, permission compliance, duplicate effects, latency, and cost. Separate model mistakes from tool failures and orchestration bugs.

Record a trace with run ID, model version, prompt version, tool schema version, timestamps, selected tool, sanitized arguments, result status, and external operation ID. Capture p50 and p95 end-to-end latency plus tool latency and loop counts. For nondeterministic tasks, run repeated trials and report the distribution rather than one successful demonstration.

Use deterministic checks for invariants: no cross-tenant access, valid artifact schema, no duplicate write, and all required fields present. Use expert review or calibrated model graders for subjective quality. A grader is another imperfect component; compare it against human judgments. Introduce releases gradually and retain rollback capability.

## Example

A benchmark asks the agent to diagnose 50 ingestion failures. Success requires the correct cause and supporting trace evidence. A diagnosis that blames the database while logs show authentication failures receives no credit, even if its suggested fix sounds plausible.

🗣️ Say it: your ~60-second answer

## Strong answer

“I would run the old and new versions on the same representative task set, with repeated trials where outcomes vary. I would compare completion, correctness, unsafe actions, latency, and cost. I would inspect failures by category and avoid accepting a quality gain that creates permission violations or excessive tool calls.”

⚠️ Defend it: what breaks and what it costs

## Failure modes

The evaluation contains only happy paths. A judge favors long answers. Tool mocks hide real provider latency and authorization problems. The same samples guide every prompt change until the system overfits them. Production errors are logged without enough information to reproduce the decision path.

## Trade-offs

Full end-to-end tests are realistic but expensive. Component tests isolate causes but miss interactions. Use both, and concentrate costly tests on consequential paths and known failure classes.

🧪 Self-test: answer these aloud before moving on

## Follow-up questions

How do you prevent evaluation leakage? Which metrics can deterministic code verify? What is the release gate for a write-capable agent?

**🚧 Interview depth ends here.** You are done with this topic when you can answer the ❓ question above *aloud in about 60 seconds*: key takeaway + one example + one failure mode. Rate yourself on the recall card. Saw an unfamiliar term? Click the dotted term for a one-line definition, or press P to park it. Don't open a new tab.

**🔬 Visual cheat sheet (optional): diagram, traps and production rules**

VISUAL CHEAT SHEET**3-Level Agent Evaluation — Outcome, Trajectory & Single-Step Determinism**

**💡 Mental Model:** Because multi-step agents can reach the right answer the wrong way (e.g., calling 9 redundant tools or violating policy before recovering), evaluate at three levels in CI: (1) **Single-Step Unit Tests** (given fixed conversation state, assert exact tool name + schema validity), (2) **Trajectory Grading** against deterministic mocked tool fixtures (tool precision, step count ≤ B, zero unauthorized calls), and (3) **End-to-End Outcome Accuracy**.

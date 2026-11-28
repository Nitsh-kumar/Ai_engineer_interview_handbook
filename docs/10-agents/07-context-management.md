---
title: "Context management"
original_id: "8.7"
part: "10-agents"
priority: unset
status: todo
last_verified: ""
tags: []
---

# Context management

## Interview question

“Why does your agent get worse after many tool calls?”

## Key takeaway

Keep precise state outside the prompt. Give the model the smallest sufficient evidence for its next decision.

🧩 Understand it

## Concept

Context management decides what evidence and instructions the model sees now. A large context window is a capacity limit, not a guarantee that every included fact will be used correctly.

## How it works

Reserve space for system policy, current objective, active plan, relevant evidence, tool schemas, and output. Fetch evidence when needed rather than pasting entire repositories into every step. Summarize completed investigation while keeping original artifacts and source references outside the prompt. Preserve unresolved errors, decisions, approval state, and identifiers exactly.

Treat summaries as derived data that can lose detail. When a decision depends on a precise value, retrieve the original record. Trim low-value tool output before it displaces important context. Bound tool response sizes and offer pagination or artifact handles. Keep stable prompt prefixes when provider caching supports them, but do not cache across authorization boundaries.

## Example

After inspecting 40 files, the agent retains a short map of relevant functions and their file paths. It reloads the exact function before editing. It does not rely on a summary to reconstruct source code.

🗣️ Say it: your ~60-second answer

## Strong answer

“I would inspect whether useful instructions or evidence are being crowded out by logs and repeated results. I would measure context size and remove redundant output, keep a compact state summary, and retrieve original evidence when needed. I would compare performance on long runs before and after compaction because summaries can also remove critical facts.”

⚠️ Defend it: what breaks and what it costs

## Failure modes

Compaction drops a prohibition or pending operation ID. The model uses an obsolete file version. A massive search result hides the actual error. A summary presents an unverified guess as fact.

## Trade-offs

More context reduces repeated retrieval but increases cost and distraction. More summarization lowers prompt size but risks information loss. Use explicit state for operational facts and selective context for reasoning.

🧪 Self-test: answer these aloud before moving on

## Follow-up questions

What must never be summarized loosely? How do you isolate parallel workers' contexts? How do you detect stale evidence?

**🚧 Interview depth ends here.** You are done with this topic when you can answer the ❓ question above *aloud in about 60 seconds*: key takeaway + one example + one failure mode. Rate yourself on the recall card. Saw an unfamiliar term? Click the dotted term for a one-line definition, or press P to park it. Don't open a new tab.

**🔬 Visual cheat sheet (optional): diagram, traps and production rules**

VISUAL CHEAT SHEET**Agent Context Compaction — Scratchpad State + Observation Masking**

**💡 Mental Model:** Appending raw 20KB JSON tool outputs to a message list across 10 agent turns causes quadratic prefill cost and "Lost-in-the-Middle" attention degradation. Keep the active context lean by: (1) extracting key facts into a typed `state.scratchpad`, (2) storing large raw tool payloads in an external artifact store by `ref_id`, and (3) masking or summarizing tool observations older than K=3 turns while preserving the original user goal and system prompt intact.

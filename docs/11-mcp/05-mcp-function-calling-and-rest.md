---
title: "MCP, function calling, and REST"
original_id: "9.5"
part: "11-mcp"
priority: P0
status: todo
last_verified: ""
tags: []
---

# MCP, function calling, and REST

## Interview question

“Why not give the model the REST API directly?”

## Key takeaway

Model function calling, MCP integration, and REST business APIs can form consecutive layers in one request.

🧩 Understand it

## Concept

Function calling is a model-interface mechanism. MCP is an application integration protocol. REST is an HTTP API design style. They solve different layers and often coexist.

## How it works

A host may obtain tool definitions from an MCP server, convert them to a model provider's tool schema, receive a model function call, and forward it as `tools/call`. The MCP server can then call a REST API. The model does not need to speak MCP directly. The host handles adapter differences and must avoid exposing unsupported schema features as if they worked identically.

MCP adds standardized discovery and interaction primitives. A normal REST endpoint already has production concerns such as authentication, pagination, concurrency limits, and idempotency. Wrapping it in MCP does not remove them. A server exposing too broad a REST API can still be unsafe even if its MCP implementation is correct.

## Example

A repository service has REST endpoints for branches and files. An MCP adapter exposes a small set of task-oriented operations for AI hosts. Ordinary browser clients continue using REST; the adapter reuses the same underlying permission checks.

🗣️ Say it: your ~60-second answer

## Strong answer

“For one application, direct typed function wrappers may be enough. MCP helps when multiple compatible hosts need common discovery and invocation. I would still expose a limited domain interface rather than the whole API, and keep authorization in the underlying service. MCP is useful interoperability, not an automatic reliability upgrade.”

⚠️ Defend it: what breaks and what it costs

## Failure modes

Teams assume MCP replaces API design. Host-specific schema limitations reject a tool. An adapter duplicates business rules and drifts from the original API. Two authorization implementations disagree.

## Trade-offs

A shared adapter reduces repeated integration work across hosts but becomes another service to version and operate. Direct calls can be simpler for a narrow, single-host use case.

🧪 Self-test: answer these aloud before moving on

## Follow-up questions

Where would schema adaptation happen? Can a deterministic workflow use MCP? When is an adapter unnecessary complexity?

**🚧 Interview depth ends here.** You are done with this topic when you can answer the ❓ question above *aloud in about 60 seconds*: key takeaway + one example + one failure mode. Rate yourself on the recall card. Saw an unfamiliar term? Click the dotted term for a one-line definition, or press P to park it. Don't open a new tab.

**🔬 Visual cheat sheet (optional): diagram, traps and production rules**

VISUAL CHEAT SHEET**MCP vs. Function Calling vs. REST — Complementary Layers, Not Competitors**

**💡 Mental Model:** When an interviewer asks *"Does MCP replace OpenAI/Anthropic Function Calling or REST APIs?"*, answer immediately: **No — they operate at three different layers of the stack!**

1. **LLM Function Calling (Host ↔ Model API):** How the LLM expresses intent to call a tool (`tool_calls: [{name, arguments}]`).
2. **MCP (Host Client ↔ Tool Server):** How the Host discovers tools dynamically and routes the execution request over a standardized JSON-RPC protocol.
3. **REST / gRPC / SQL (MCP Server ↔ Downstream Systems):** How the MCP Server talks to the actual database or microservice to fulfill the request.

![End-to-End Layering: LLM Function Calling to MCP to REST](../../assets/diagrams/11-mcp-mcp-function-calling-and-rest-1.svg)

Figure 9.2 — Layering separation: Function calling is the model-to-host interface; MCP is the host-to-tool-server protocol; REST/SQL is the server-to-backend interface.

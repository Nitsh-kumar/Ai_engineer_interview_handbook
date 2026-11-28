---
title: "Transports and lifecycle: modern and legacy"
original_id: "9.3"
part: "11-mcp"
priority: P0
status: todo
last_verified: ""
tags: []
---

# Transports and lifecycle: modern and legacy

## Interview question

“What is the MCP lifecycle?”

## Key takeaway

Transport is not lifecycle. Name the protocol version, then describe the correct discovery, request, and termination behavior.

🧩 Understand it

## Concept

A transport carries MCP messages. Lifecycle determines how participants establish compatible behavior and finish work. The current and legacy lifecycle models differ, so “MCP always starts with initialize” is now an outdated unconditional statement.

## How it works

The standard **stdio** binding sends newline-delimited JSON-RPC over a client-launched subprocess's standard streams. Standard output must remain protocol data; diagnostic logging belongs on standard error. Process startup, environment, and termination are operational concerns for the host.

**Streamable HTTP** sends messages by HTTP POST to an MCP endpoint. A response can be JSON or a request-scoped SSE stream. SSE is a streaming delivery mechanism, not automatically the old standalone HTTP+SSE transport. Configure intermediaries to support required streaming and response durations.

In **2026-07-28**, requests are self-contained. Required per-request `_meta` identifies protocol version and client capabilities. Server discovery can occur through `server/discover`. The core no longer requires `initialize` and `notifications/initialized` or a protocol-level session. For Streamable HTTP, standard headers are required: `MCP-Protocol-Version` and `Mcp-Method`, plus `Mcp-Name` for `tools/call`, `resources/read`, and `prompts/get`. Header values must match their corresponding body fields; body metadata remains authoritative. Optional server `x-mcp-header` annotations designate extra tool arguments for `Mcp-Param-*` headers, which conforming HTTP clients must then supply when those arguments are present. Use the versioned specification and a compatible SDK for exact validation and encoding rules.

In **2025-11-25**, the client sends `initialize`, version and capabilities are negotiated, and the client sends `notifications/initialized`. Streamable HTTP may use a server-issued session identifier; not every old deployment necessarily stores session state. Dual-era implementations can select legacy behavior when receiving `initialize` and modern behavior from modern request metadata. Never silently mix these message formats.

## Example

A modern stateless remote server can accept consecutive requests on different replicas if its application state is externalized. A legacy SDK expecting an initialized session needs a compatible endpoint or explicit fallback. Merely deleting `initialize` from old client code is not a migration.

🗣️ Say it: your ~60-second answer

## Strong answer

“I would first name the version. Current 2026-07-28 uses self-contained requests with per-request metadata and optional server discovery. Earlier versions use initialize, capability negotiation, and an initialized notification. I would check the client, server, and SDK support before choosing the lifecycle and transport.”

⚠️ Defend it: what breaks and what it costs

## Failure modes

A load balancer routes a legacy stateful request to an instance without its state. A proxy buffers SSE. A debug print corrupts stdio framing. An old client tries initialization against a modern-only endpoint. An application relies on connection-local tenant identity even though requests are now independent.

## Trade-offs

Stdio is convenient for local processes but inherits local machine trust and packaging concerns. HTTP fits remote access and shared deployment but requires network security and identity. Modern protocol statelessness simplifies routing; business state still needs explicit storage and authorization.

🧪 Self-test: answer these aloud before moving on

## Follow-up questions

Why are stdout logs dangerous under stdio? Does a stateless protocol prohibit application state? What should happen when metadata and mirrored headers disagree?

**🚧 Interview depth ends here.** You are done with this topic when you can answer the ❓ question above *aloud in about 60 seconds*: key takeaway + one example + one failure mode. Rate yourself on the recall card. Saw an unfamiliar term? Click the dotted term for a one-line definition, or press P to park it. Don't open a new tab.

**🔬 Visual cheat sheet (optional): diagram, traps and production rules**

VISUAL CHEAT SHEET**MCP Lifecycle Across Revisions: Modern Stateless (`2026-07-28`) vs Legacy Session Handshake (`2025-11-25`)**

**💡 Mental Model (Always State the Protocol Revision!):**

- **Current Spec (`2026-07-28` — Stateless Self-Contained Requests):** Operation calls (`tools/list`, `tools/call`) are self-contained and do *not* require a prior stateful session handshake. Protocol version and capabilities travel per request via `_meta` and HTTP headers (`MCP-Protocol-Version`, `Mcp-Method`, `Mcp-Name`), and optional capability inspection uses `server/discover`—allowing horizontal load-balancing across stateless HTTP pods without sticky sessions.
- **Legacy Spec (`2025-11-25` — Stateful Session Handshake):** Widely deployed SDKs targeting `2025-11-25` begin with a 3-step stateful handshake: (1) Client sends `initialize(protocolVersion, capabilities, clientInfo)`, (2) Server returns capabilities, (3) Client sends `notifications/initialized`, and subsequent Streamable HTTP calls carry `Mcp-Session-Id`.

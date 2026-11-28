---
title: "Why MCP exists: host, client, and server"
original_id: "9.1"
part: "11-mcp"
priority: P0
status: todo
last_verified: ""
tags: []
---

# Why MCP exists: host, client, and server

## Interview question

“What is the difference between an MCP host and client?”

## Key takeaway

MCP standardizes integration. It does not replace the application, model, backend API, or permission system.

🧩 Understand it

## Concept

MCP defines a common interface between an AI application and external capabilities. It standardizes discovery and invocation so each application does not need a separate custom integration contract for every tool provider.

## How it works

The **host** is the user-facing AI application and policy owner. A **client** is the connector component inside that host that speaks MCP to a server. A **server** exposes capabilities such as tools and resources and adapts them to underlying systems. The server can be a local subprocess or a remote service. These are logical roles; they do not require three separate machines.

MCP uses JSON-RPC 2.0 messages. Requests have a method and request identifier; responses correlate with that identifier. Notifications do not request a response. Application identity, credentials, and permission policy remain separate concerns from message correlation.

The host decides which discovered capabilities to expose to its model. A server listing a tool does not force the host to make it available or invoke it. The server still validates and authorizes each incoming operation.

## Example

An enterprise assistant is the host. Its MCP connector is a client. An internal repository MCP server exposes search and file-reading tools, which call the repository's normal APIs using approved credentials.

🗣️ Say it: your ~60-second answer

## Strong answer

“The host is the complete AI application. The client is its protocol connector for a server. The server provides capabilities over MCP and usually wraps an existing API or data store. The host manages model context and user-facing policy; the server enforces access to its own operations.”

⚠️ Defend it: what breaks and what it costs

## Failure modes

Teams assume the server is the agent, expose the whole tool catalog without filtering, or trust a request identifier as authenticated identity. A local server launched with broad OS permissions can access more than its tool descriptions suggest.

## Trade-offs

A standard interface improves reuse across compatible hosts, but introduces protocol versioning, metadata, and another deployment boundary. A single internal application may be adequately served by a direct typed client.

🧪 Self-test: answer these aloud before moving on

## Follow-up questions

Can a host use multiple servers? Does each server need an LLM? Where is the actual business authorization enforced?

**🚧 Interview depth ends here.** You are done with this topic when you can answer the ❓ question above *aloud in about 60 seconds*: key takeaway + one example + one failure mode. Rate yourself on the recall card. Saw an unfamiliar term? Click the dotted term for a one-line definition, or press P to park it. Don't open a new tab.

**🔬 Visual cheat sheet (optional): diagram, traps and production rules**

VISUAL CHEAT SHEET**MCP Topology — USB-C for AI Context & Tooling (M + N vs. M × N)**

**💡 Mental Model:** Before MCP, connecting *M* AI applications (IDEs, chat hosts, background agents) to *N* enterprise systems (Postgres, GitHub, Jira, Slack) required M × N custom glue connectors. **Model Context Protocol (MCP)** acts like a **USB-C port**: every AI **Host** embeds 1-to-1 **MCP Clients** that speak JSON-RPC 2.0 over **stdio** (local subprocess) or **Streamable HTTP** (remote service) to standardized **MCP Servers**, collapsing integration complexity to M + N.

![MCP Host Client Server Architecture](../../assets/diagrams/11-mcp-why-mcp-exists-host-client-and-server-1.svg)

Figure 9.1 — MCP topology: the Host manages multiple isolated 1:1 Client connections; local servers use `stdio` while multi-tenant cloud deployments use Streamable HTTP.

### ✅ Why MCP Wins

- Write one MCP server for an internal system and use it across Claude Desktop, VS Code, Cursor, and custom FastAPI agents.
- Dynamic capability discovery (`server/discover` and per-request `_meta` in `2026-07-28`; `initialize` handshake in legacy `2025-11-25`) keeps hosts decoupled from server releases.

### ⚠️ Classic Production Bugs

- **Stdio Corruption:** Calling `print("debug")` in a Python stdio MCP server corrupts the JSON-RPC stream on `stdout` (always log to `sys.stderr`).
- **Legacy Sticky-Session Loss:** Load-balancing legacy `2025-11-25` stateful `Mcp-Session-Id` streams across pods without sticky routing (solved in `2026-07-28` via stateless self-contained requests).

### 🎯 ~4-YoE Production Rule

- Never expose 100 raw REST endpoints as 100 fine-grained MCP tools; design 5–10 intent-level, strongly typed MCP tools per domain server.

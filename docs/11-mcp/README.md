# Part 9 — Model Context Protocol (MCP)

## About this part

**Version baseline:** primary official documentation checked on 15 October 2026 identifies **2026-07-28** as the latest specification. This revision changes lifecycle substantially. Older tutorials often describe **2025-11-25** or earlier, which use an initialization handshake. Learn both, and name the version in interviews. A published specification does not mean every deployed client or SDK supports it.

## Topics

- [Why MCP exists: host, client, and server](01-why-mcp-exists-host-client-and-server.md) — MCP standardizes integration. It does not replace the application, model, backend API, or permission system. 🧩 Understand it
- [Tools, resources, and prompts](02-tools-resources-and-prompts.md) — Use tools for operations, resources for addressable context, and prompts for templates. All remain subject to authorization. 🧩 Understand it
- [Transports and lifecycle: modern and legacy](03-transports-and-lifecycle-modern-and-legacy.md) — Transport is not lifecycle. Name the protocol version, then describe the correct discovery, request, and termination behavior. 🧩 Understand it
- [Invocation, errors, and response validation](04-invocation-errors-and-response-validation.md) — Validate protocol and business outcomes separately. Errors must preserve their meaning across the server, host, and model boundaries. 🧩 Understand it
- [MCP, function calling, and REST](05-mcp-function-calling-and-rest.md) — Model function calling, MCP integration, and REST business APIs can form consecutive layers in one request. 🧩 Understand it
- [Authentication and authorization](06-authentication-and-authorization.md) — Authenticate at the boundary and authorize every tool and resource access. Credentials are bound to identities, issuers, and intended resources. 🧩 Understand it
- [State, retries, and ambiguous side effects](07-state-retries-and-ambiguous-side-effects.md) — State and retry safety are application contracts. See [Agent recovery — Part 8](../10-agents/README.md) for the shared failure model. 🧩 Understand it
- [Security, production deployment, and interview incidents](08-security-production-deployment-and-interview-incidents.md) — Operate MCP like a production API plus an untrusted-content boundary. Debug each layer separately: host, protocol, transport, identity, adapter, and downstream system. 🧩 Understand it

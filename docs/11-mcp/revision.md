## Agents and MCP — 40 revision questions

<a id="q-228"></a>17. **What are MCP host, client, and server?** 60-MIN CORE

→ <a id="ans-q-228"></a>AI application, embedded protocol connector, capability provider; logical roles, not necessarily separate machines.

<a id="q-229"></a>18. **Tools versus resources versus prompts?**

→ <a id="ans-q-229"></a>Callable operations, addressable context, reusable message templates; distinct methods and permission checks.

<a id="q-230"></a>19. **What MCP transports should you know?**

→ <a id="ans-q-230"></a>Stdio subprocess framing and Streamable HTTP POST with JSON or request-scoped SSE; avoid stdout logs and proxy buffering.

<a id="q-231"></a>20. **What is the current MCP lifecycle?** 60-MIN CORE

→ <a id="ans-q-231"></a>2026-07-28 self-contained requests and per-request metadata; server/discover; no core initialization handshake or session.

<a id="q-232"></a>21. **How does legacy MCP lifecycle differ?**

→ <a id="ans-q-232"></a>2025-11-25 initialize, negotiated capabilities/version, initialized notification; optional HTTP sessions; explicit compatibility handling.

<a id="q-233"></a>22. **MCP versus function calling versus REST?**

→ <a id="ans-q-233"></a>Integration protocol, model action format, business HTTP interface; can form successive layers, none replaces authorization.

<a id="q-234"></a>23. **How do you secure protected MCP calls?**

→ <a id="ans-q-234"></a>OAuth-based HTTP flow, validate issuer/audience/expiry/scopes, per-resource authorization, issuer-bound credentials, no token passthrough.

<a id="q-235"></a>24. **Are MCP request IDs idempotency keys?**

→ <a id="ans-q-235"></a>No automatic guarantee; correlation differs from durable operation identity; reconcile timeout outcomes and authorize explicit state handles.

<a id="q-236"></a>25. **How do you debug scaled MCP failures?**

→ <a id="ans-q-236"></a>Version/metadata, legacy session routing, shared application state, SSE ingress, token validation, pools, upstream quotas, scoped discovery caches.

<a id="q-244"></a>33. **What is an MCP Tool Poisoning / Rug-Pull attack?**

→ <a id="ans-q-244"></a>A malicious third-party MCP server hides prompt-injection instructions inside tool descriptions (`inputSchema` docstrings) or silently mutates safe tool definitions after initial user approval (`tools/list_changed`).

<a id="q-245"></a>34. **How do you defend an MCP Host against Tool Poisoning and Indirect Prompt Injection?**

→ <a id="ans-q-245"></a>Pin and hash approved tool schemas, sanitize/strip hidden control instructions from tool descriptions, isolate untrusted tool outputs inside delimiters, and require explicit HITL approval before invoking write-capable tools.

<a id="q-246"></a>35. **What are MCP `Roots` and `Sampling`, and why are they security-sensitive?**

→ <a id="ans-q-246"></a>`Roots` declare which filesystem/URI boundaries a client permits a server to access; `Sampling` (`sampling/createMessage`) allows an MCP server to request an LLM completion from the Host (requiring strict host-side human/policy approval to prevent hidden prompt injection or quota theft).

<a id="q-247"></a>36. **How does MCP distinguish a JSON-RPC Protocol Error from a Tool Execution Error?**

→ <a id="ans-q-247"></a>Protocol errors (unknown tool, malformed JSON-RPC) return a top-level JSON-RPC `error` object; domain/runtime failures inside the tool return a normal `result` with `isError: true` so the LLM can read the error message and self-correct.

<a id="q-248"></a>37. **Why must an MCP Server validate the OAuth 2.1 `aud` (Resource Indicator RFC 8707) claim?**

→ <a id="ans-q-248"></a>Ensures the bearer token was explicitly minted for that specific MCP server and prevents a compromised server from replaying the user's token against other internal services.

---
title: "Invocation, errors, and response validation"
original_id: "9.4"
part: "11-mcp"
priority: P0
status: todo
last_verified: ""
tags: []
---

# Invocation, errors, and response validation

## Interview question

“How would you expose tool failures to the agent?”

## Key takeaway

Validate protocol and business outcomes separately. Errors must preserve their meaning across the server, host, and model boundaries.

🧩 Understand it

## Concept

Tool invocation is a typed request/response exchange with several possible failure layers. Receiving valid JSON-RPC does not mean the business operation succeeded.

## How it works

A robust client loads an authorized catalog, validates the selected tool and arguments, sends the request with required metadata, and handles the response before giving its result to the model. Validate structured results against the declared contract when supported. Treat content as untrusted data and bound its size.

Distinguish transport failures such as connection loss, HTTP authentication failures, JSON-RPC protocol errors, and tool execution errors. Malformed protocol requests or unknown methods belong to the protocol layer. A valid tool request that encounters a business or API failure can return a tool result with `isError: true`. Modern tool results include the applicable result-type semantics; do not assume legacy response examples are complete modern wire payloads.

The 2026-07-28 specification also supports multi-round-trip results where more input is required. A client must interpret that state, collect authorized input, and continue with the specified correlation data rather than treating it as successful completion. Optional long-running Tasks behavior belongs to its negotiated extension; check support before using it.

## Example

`get_report` returning “report expired” is a tool failure the host can explain or recover from. A corrupted JSON message is a protocol failure. A 401 response requires resolving authentication, not asking the model to generate a different report ID.

🗣️ Say it: your ~60-second answer

## Strong answer

“I would return a bounded, structured error with a safe message and enough information to choose a recovery path. I would distinguish bad arguments, denied access, transient downstream failure, and unknown outcome. The runtime would enforce retries and permissions; the model could correct supported arguments but could not bypass an access denial.”

⚠️ Defend it: what breaks and what it costs

## Failure modes

A host ignores `isError` and tells the user the operation succeeded. An error includes a bearer token. The client converts every failure into an empty result, hiding outages as “no matches.” An input-required response is mistaken for a completed mutation.

## Trade-offs

Detailed diagnostics improve recovery but can disclose internals. Provide stable error categories and operational trace IDs, keeping sensitive stack traces in protected server logs.

🧪 Self-test: answer these aloud before moving on

## Follow-up questions

Which errors should the model see? How do you prevent secret leakage in diagnostics? Can tool output be schema-valid yet factually wrong?

**🚧 Interview depth ends here.** You are done with this topic when you can answer the ❓ question above *aloud in about 60 seconds*: key takeaway + one example + one failure mode. Rate yourself on the recall card. Saw an unfamiliar term? Click the dotted term for a one-line definition, or press P to park it. Don't open a new tab.

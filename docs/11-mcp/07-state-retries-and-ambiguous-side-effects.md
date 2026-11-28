---
title: "State, retries, and ambiguous side effects"
original_id: "9.7"
part: "11-mcp"
priority: unset
status: todo
last_verified: ""
tags: []
---

# State, retries, and ambiguous side effects

## Interview question

“How do you make MCP retries safe?”

## Key takeaway

State and retry safety are application contracts. See [Agent recovery — Part 8](../10-agents/README.md) for the shared failure model.

🧩 Understand it

## Concept

Protocol statelessness does not imply stateless tools, safe retries, or exactly-once execution. State needed across calls must be represented explicitly and protected as application data.

## How it works

Return an explicit handle for a job, browser context, draft, or report, and accept it in later calls. Store its owner, lifecycle, expiry, and status in a durable backend. A handle names state; for an authenticated server it does not by itself authorize access. Avoid connection-local assumptions.

JSON-RPC request IDs correlate messages; they are not automatically durable idempotency keys. Define an application-level operation ID for mutations, persist the operation record, and provide status reconciliation. If a call times out, the external operation might have committed. Repeating `tools/call` with a new JSON-RPC ID does not prevent a duplicate effect.

For read-only operations, bounded retries may be appropriate. For mutations, use the same application operation ID and verify duplicate handling. If a tool has no deduplication or status lookup, surface uncertainty rather than blindly repeating a consequential action. Cancellation also does not prove rollback: closing a response stream can abandon observation while work already committed.

## Example

`start_analysis(operation_id, object_id)` returns a job handle. After connection loss the client checks `get_operation(operation_id)`. Any replica can resolve that operation from shared storage. The next status call revalidates caller access rather than trusting that the caller once created the job.

🗣️ Say it: your ~60-second answer

## Strong answer

“I separate protocol request IDs from a stable business operation key. The server deduplicates mutations and exposes status. After a timeout I reconcile before retrying. I also classify transient errors, cap attempts, and respect the run deadline. MCP transport recovery alone cannot guarantee exactly-once side effects.”

⚠️ Defend it: what breaks and what it costs

## Failure modes

A load-balanced server loses in-memory job state. A state handle leaks across tenants. A retry creates two tickets. The client reports canceled while the server successfully completes. A timeout causes both the client and server to retry the same downstream mutation independently.

## Trade-offs

Explicit handles and durable operation ledgers add storage and cleanup work. They make recovery inspectable and avoid coupling correctness to a particular connection or worker.

🧪 Self-test: answer these aloud before moving on

## Follow-up questions

What happens after a deduplication record expires? How do you reject key reuse with different arguments? Can a canceled call still succeed?

**🚧 Interview depth ends here.** You are done with this topic when you can answer the ❓ question above *aloud in about 60 seconds*: key takeaway + one example + one failure mode. Rate yourself on the recall card. Saw an unfamiliar term? Click the dotted term for a one-line definition, or press P to park it. Don't open a new tab.

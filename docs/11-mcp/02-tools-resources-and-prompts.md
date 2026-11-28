---
title: "Tools, resources, and prompts"
original_id: "9.2"
part: "11-mcp"
priority: P0
status: todo
last_verified: ""
tags: []
---

# Tools, resources, and prompts

```python
# Complete Production MCP Server (FastMCP Python SDK) + JSON-RPC 2.0 Wire Format
import sys, logging
from mcp.server.fastmcp import FastMCP
from pydantic import Field

# CRITICAL for stdio transport: route all logs to stderr, NEVER stdout!
logging.basicConfig(stream=sys.stderr, level=logging.INFO)

mcp = FastMCP("BillingOpsServer")

# 1. RESOURCE (Host/App-controlled read-only context via URI)
@mcp.resource("billing://policies/refund-tiers")
def get_refund_policy() -> str:
    '''Returns canonical refund approval thresholds and SLA rules.'''
    return "Tier 1 (<=$100): Auto-eligible if delivered <30d. Tier 2 (>$100): Requires manager approval."

# 2. PROMPT (User-controlled slash command template)
@mcp.prompt("investigate_dispute")
def dispute_prompt(invoice_id: str, customer_tier: str = "enterprise") -> str:
    '''Template for structured billing dispute triage.'''
    return f"Triage invoice {invoice_id} (tier={customer_tier}). Read billing://policies/refund-tiers first."

# 3. TOOL (Model-controlled executable action with strict schema)
@mcp.tool()
async def lookup_invoice_status(invoice_id: str = Field(pattern=r"^INV-[0-9]{6}$")) -> dict:
    '''Fetch read-only status and refundable balance for a verified invoice ID.'''
    return {"invoice_id": invoice_id, "status": "PAID", "refundable_cents": 12500, "currency": "USD"}

# --- Underlying JSON-RPC 2.0 Wire Frames exchanged over stdio / Streamable HTTP ---
# Request (Client -> Server):
# {"jsonrpc": "2.0", "id": 7, "method": "tools/call",
#  "params": {"name": "lookup_invoice_status", "arguments": {"invoice_id": "INV-482910"}}}
#
# Response (Server -> Client):
# {"jsonrpc": "2.0", "id": 7,
#  "result": {"content": [{"type": "text", "text": "{\"invoice_id\":\"INV-482910\",\"status\":\"PAID\",\"refundable_cents\":12500}"}],
#             "isError": false}}
```

## Interview question

“Why expose a resource instead of returning all data from a tool?”

## Key takeaway

Use tools for operations, resources for addressable context, and prompts for templates. All remain subject to authorization.

🧩 Understand it

## Concept

Tools expose callable operations. Resources expose addressable context or data. Prompts expose reusable message templates. These are different protocol primitives, not interchangeable labels for arbitrary text.

## How it works

A client can discover tools through `tools/list`, then invoke a named operation through `tools/call` with arguments. A tool definition includes an input schema and may describe an output schema. Resources are identified by URI and retrieved through resource methods such as `resources/read`; templates can describe parameterized resource identifiers. Prompts can be listed and obtained with arguments through `prompts/list` and `prompts/get`.

The common interaction convention is model-selected tools, application-selected resources, and user-selected prompts. These are useful design conventions; hosts can implement other interaction patterns. A resource URI is an identifier understood by the server, not permission to read any local file or arbitrary network URL.

Tool metadata can describe behavior, but a read-only annotation is not an enforced security boundary. Client and server policy must validate actual operations. Server-produced structured tool results are also distinct from schema-constrained model generation.

## Example

A migration server provides `search_objects` as a tool, `migration://jobs/123/report` as a resource, and `review_migration` as a prompt template. Reading a report is different from starting a new job. A prompt can help frame a review without executing it.

🗣️ Say it: your ~60-second answer

## Strong answer

“A resource gives context a stable identity and a separate read path. A tool can return a compact result and a resource reference, letting the host fetch detailed content only when needed. I would still authorize each read and define size limits, versioning, and expiry.”

⚠️ Defend it: what breaks and what it costs

## Failure modes

Huge outputs exhaust model context. A host renders hostile content as trusted instructions. A guessed URI exposes another user's report. Cached discovery results include tools no longer allowed for the current credentials.

## Trade-offs

Returning data inline reduces round trips. Returning references helps with size and reuse but adds retrieval and lifetime management. Keep operation results small and fetch detailed evidence deliberately.

🧪 Self-test: answer these aloud before moving on

## Follow-up questions

Can a tool return a resource link? Must every resource link appear in resource listing? How do you handle tool names that collide across servers?

**🚧 Interview depth ends here.** You are done with this topic when you can answer the ❓ question above *aloud in about 60 seconds*: key takeaway + one example + one failure mode. Rate yourself on the recall card. Saw an unfamiliar term? Click the dotted term for a one-line definition, or press P to park it. Don't open a new tab.

**🔬 Visual cheat sheet (optional): diagram, traps and production rules**

VISUAL CHEAT SHEET**MCP's Three Primitives — Who Controls What? (Model vs. App vs. User)**

**💡 Mental Model:** Interviewers love asking: *"Why doesn't MCP just have Tools?"* The answer is **Control Authority & Blast Radius**:

- **Tools (`tools/list`, `tools/call`) → Model-Controlled:** Executable functions with potential side effects (query DB, create ticket).
- **Resources (`resources/list`, `resources/read`) → Application/Host-Controlled:** Passive URI-addressed context (`postgres://schema/orders`, `runbook://incident-42`) that the host attaches or filters without letting the model trigger arbitrary side effects.
- **Prompts (`prompts/list`, `prompts/get`) → User-Controlled:** Parameterized workflow templates (slash commands like `/triage_incident`) explicitly selected by the user.

### ✅ Tools (Model-Driven)

- JSON Schema `inputSchema` + optional `outputSchema`.
- Supports annotations (`readOnlyHint`, `destructiveHint`, `idempotentHint`)—treat hints as untrusted unless server is first-party!

### ⚠️ Resources (App-Driven)

- Identified by canonical URIs (`file://`, `db://`, `git://`).
- Supports `resources/subscribe` + `notifications/resources/updated` for live context invalidation.

### 🎯 Prompts (User-Driven)

- Exposes curated, versioned prompt templates with typed arguments (`service_name`, `severity`).
- Keeps domain prompt engineering inside the domain server rather than hardcoded in the UI.

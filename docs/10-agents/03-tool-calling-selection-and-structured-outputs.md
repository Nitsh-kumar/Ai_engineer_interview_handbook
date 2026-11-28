---
title: "Tool calling, selection, and structured outputs"
original_id: "8.3"
part: "10-agents"
priority: P0
status: todo
last_verified: ""
tags: []
---

# Tool calling, selection, and structured outputs

```python
from pydantic import BaseModel, ConfigDict, Field, ValidationError

class RefundToolArgs(BaseModel):
    '''LLM-facing schema: note that user_id and tenant_id are NOT exposed here!'''
    model_config = ConfigDict(extra="forbid", strict=True)
    order_id: str = Field(pattern=r"^ORD-[0-9]{6}$", description="6-digit order identifier, e.g. ORD-104920")
    amount_cents: int = Field(gt=0, le=50_000, description="Refund in cents; max 50000 ($500.00) without human approval")
    reason_code: str = Field(pattern=r"^(DAMAGED|LATE_DELIVERY|WRONG_ITEM)$")

async def execute_refund_tool(raw_args: dict, auth_ctx: dict, db) -> dict:
    # Gate 1: Strict syntactic & range validation
    try:
        args = RefundToolArgs.model_validate(raw_args)
    except ValidationError as exc:
        return {"ok": False, "error_type": "VALIDATION_ERROR", "retryable": True, "details": exc.errors()}

    # Gate 2 & 3: Server-side ownership check (tenant_id comes from verified JWT, NEVER from LLM)
    order = await db.fetch_order(order_id=args.order_id, tenant_id=auth_ctx["tenant_id"])
    if not order:
        return {"ok": False, "error_type": "NOT_FOUND_OR_UNAUTHORIZED", "retryable": False}
    if args.amount_cents > order.refundable_cents:
        return {"ok": False, "error_type": "DOMAIN_RULE_VIOLATION", "retryable": True,
                "max_refundable_cents": order.refundable_cents}

    receipt = await db.issue_idempotent_refund(
        order_id=args.order_id, amount_cents=args.amount_cents, actor_id=auth_ctx["user_id"]
    )
    return {"ok": True, "refund_id": receipt.id, "remaining_refundable_cents": receipt.remaining}
```

## Interview question

“If structured output follows a schema, why do you still validate it?”

## Key takeaway

The model proposes; the runtime validates and executes. Schema compliance is one validation layer.

🧩 Understand it

## Concept

Tool calling produces a proposed function name and arguments. Structured outputs constrain response shape. Neither feature proves that the selected operation is appropriate or authorized.

## How it works

Expose narrow tools with clear names, explicit argument schemas, units, identifier formats, limits, and descriptions of side effects. The model selects from the tools presented in context. The runtime maps the call to actual code after schema and policy checks. Tool results then become observations for the next step.

Keep three checks separate: syntactic validity, domain validity, and authorization. `{"amount": 500}` can be valid JSON and valid schema while still exceeding the caller's permitted transfer limit. Never use model-provided `user_id` or `tenant_id` as authenticated identity. Derive identity from the trusted execution context.

For large catalogs, retrieve or route to a small authorized subset before model selection. Preserve stable tool names and schema versions. Return structured fields such as status, result identifier, retryability, and a bounded diagnostic message. Avoid one giant “execute anything” tool when a handful of domain operations would enforce safer constraints.

## Example

Prefer `get_migration_status(job_id)` and `propose_patch(object_id, change_request)` over `run_shell(command)` for an assistant that only needs migration diagnostics. For patch output, validate file paths, supported operation types, and allowed repository scope after validating its JSON structure.

🗣️ Say it: your ~60-second answer

## Strong answer

“The schema protects structure, not business correctness. I still validate resource ownership, allowed values, preconditions, and side effects. The tool executes only after server-side authorization. I also handle model refusal, truncation, unsupported schema features, and provider errors instead of assuming every response is usable JSON.”

⚠️ Defend it: what breaks and what it costs

## Failure modes

Ambiguous descriptions lead to the wrong tool. An integer is interpreted as seconds instead of milliseconds. A valid resource identifier points to another tenant. A model emits several writes that must actually happen sequentially. Concurrent tool execution is safe only for independent operations.

## Trade-offs

Small tools make permissions and tests clearer but can increase round trips. Coarser tools reduce orchestration overhead but hide more behavior. Match the boundary to a useful business operation, not every low-level library function.

🧪 Self-test: answer these aloud before moving on

## Follow-up questions

When should tool selection be deterministic? What happens if the tool catalog changes during a run? How do you handle two tools with similar names?

**🚧 Interview depth ends here.** You are done with this topic when you can answer the ❓ question above *aloud in about 60 seconds*: key takeaway + one example + one failure mode. Rate yourself on the recall card. Saw an unfamiliar term? Click the dotted term for a one-line definition, or press P to park it. Don't open a new tab.

**🔬 Visual cheat sheet (optional): diagram, traps and production rules**

VISUAL CHEAT SHEET**3-Layer Tool Defense — Never Trust Model-Proposed Arguments**

**💡 Mental Model:** An LLM tool call is an **untrusted RPC request written by a stranger**. Even with constrained JSON schema decoding (`strict=True`), a syntactically valid JSON object can violate business invariants (e.g., negative refund amount) or attempt cross-tenant privilege escalation (e.g., passing another customer's `account_id`). Every tool invocation must pass through three concentric gates before touching a database or external API.

![3-Layer Tool Validation Pipeline](../../assets/diagrams/10-agents-tool-calling-selection-and-structured-outputs-1.svg)

Figure 8.3 — Never expose security-sensitive context (`tenant_id`, `user_id`, `role`) as LLM tool parameters; bind them server-side from the authenticated request context in Gate 3.

### ✅ High-Precision Tool Design

- Keep active toolset small (≤ 10–15 tools per turn); use semantic or category routing if you have 50+ tools.
- Write docstrings with explicit positive/negative boundaries ("Use for X; do NOT use for Y").

### ⚠️ Tool Schema Anti-Patterns

- Putting `user_id` or `is_admin` inside the LLM's JSON schema (allows prompt injection to impersonate any user).
- Returning raw 50KB stack traces or HTML pages as tool outputs, blowing up the context window.

### 🎯 ~4-YoE Production Rule

- Use Pydantic `ConfigDict(extra="forbid", strict=True)` on every tool schema and bind identity parameters via closure or dependency context outside the model's schema.

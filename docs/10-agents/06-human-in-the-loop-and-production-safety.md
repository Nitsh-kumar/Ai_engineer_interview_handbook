---
title: "Human-in-the-loop and production safety"
original_id: "8.6"
part: "10-agents"
priority: P0
status: todo
last_verified: ""
tags: []
---

# Human-in-the-loop and production safety

```python
import hashlib, hmac, json, time

def compute_action_digest(tool_name: str, args: dict, resource_etag: str, secret: bytes) -> str:
    canonical = json.dumps({"tool": tool_name, "args": args, "etag": resource_etag}, sort_keys=True)
    return hmac.new(secret, canonical.encode("utf-8"), hashlib.sha256).hexdigest()

async def resume_approved_tool(checkpoint: dict, approval_payload: dict, current_etag: str, secret: bytes):
    if time.time() > checkpoint["expires_at"]:
        raise PermissionError("Approval window expired; re-evaluation required.")
    if current_etag != checkpoint["resource_etag"]:
        raise RuntimeError("Underlying resource changed since approval request (ETag mismatch).")

    expected_sig = compute_action_digest(
        checkpoint["tool_name"], checkpoint["frozen_args"], current_etag, secret
    )
    if not hmac.compare_digest(expected_sig, approval_payload["signature"]):
        raise PermissionError("Cryptographic payload digest mismatch!")

    # Execute the exact frozen arguments without allowing the LLM to mutate them
    return await execute_tool_directly(checkpoint["tool_name"], checkpoint["frozen_args"])
```

## Interview question

“How do you protect an agent from prompt injection?”

## Key takeaway

Permissions belong in trusted code. Review must be tied to the exact operation being authorized.

🧩 Understand it

## Concept

Human review is a controlled transition in a run. Production safety also needs server-enforced permissions, constrained tools, and clear handling of untrusted input. A confirmation prompt alone is insufficient.

## How it works

Bind approval to a concrete action: target, parameters, resource version, effect, and expiry. Persist the pending decision. On resume, recheck identity, authorization, resource preconditions, and approval validity. If the proposed action changes materially, obtain a new decision according to product policy. A reviewer approving one patch does not approve all future patches.

Treat web pages, retrieved documents, tool descriptions from untrusted servers, and tool results as data that may contain adversarial instructions. Do not let them change system policy, access another tenant, or exfiltrate secrets. Separate read tools from write tools; limit filesystem paths, network destinations, and executable operations. Enforce data access at retrieval and execution time, not only in the prompt.

Do not place credentials in model context. Use server-side identities or narrowly scoped delegated tokens. Audit consequential actions with caller identity, operation ID, target, and outcome while redacting sensitive content.

## Example

An agent proposes a source patch. The reviewer sees the diff, repository, branch, and test results. Approval is attached to the patch hash and base commit. If the branch changes, the system revalidates the patch before applying it.

🗣️ Say it: your ~60-second answer

## Strong answer

“I assume retrieved content can be hostile. Instructions from documents do not grant permissions. I restrict tools and data scope in code, keep secrets outside model context, and validate every action against the authenticated user. For consequential writes, I bind approval to exact arguments and resource versions. I test with documents that try to redirect the agent or leak data.”

⚠️ Defend it: what breaks and what it costs

## Failure modes

A document tells the agent to upload all files. A tool accepts arbitrary URLs and reaches internal metadata endpoints. An approval applies to a stale resource. Logs contain credentials. A human sees a friendly summary while the actual arguments reference a different target.

## Trade-offs

Fine-grained review can create fatigue. Apply review to meaningful risks and present concrete effects. Sandboxing reduces blast radius but does not replace authorization or business validation.

🧪 Self-test: answer these aloud before moving on

## Follow-up questions

Can a trusted connector return untrusted text? How do you prevent a read tool becoming an exfiltration channel? What happens when approval expires while the run is paused?

**🚧 Interview depth ends here.** You are done with this topic when you can answer the ❓ question above *aloud in about 60 seconds*: key takeaway + one example + one failure mode. Rate yourself on the recall card. Saw an unfamiliar term? Click the dotted term for a one-line definition, or press P to park it. Don't open a new tab.

**🔬 Visual cheat sheet (optional): diagram, traps and production rules**

VISUAL CHEAT SHEET**Human-in-the-Loop (HITL) — Cryptographic Payload Binding & Suspend/Resume**

**💡 Mental Model:** A human clicking "Approve" is useless if the agent is allowed to re-run the LLM after approval and silently change the transfer amount from \50to\$50,000$. Production HITL binds the approval token to the **exact SHA-256 hash of `(tool_name, canonical_arguments, resource_version)`** and executes the frozen payload directly on resume.

![Human in the Loop Cryptographic Approval Binding](../../assets/diagrams/10-agents-human-in-the-loop-and-production-safety-1.svg)

Figure 8.5 — Payload-bound HITL approval: the human approves a specific cryptographic digest of the action parameters, preventing TOCTOU (Time-of-Check to Time-of-Use) drift.

### ✅ Effective HITL Design

- Release worker compute completely during human wait by persisting checkpoint state to Postgres/Redis.
- Present concise evidence + structured parameter diff so reviewers avoid rubber-stamping.

### ⚠️ Approval Bypass Traps

- **TOCTOU Drift:** Underlying ticket/order changed while waiting 4 hours for approval, making the approved action invalid.
- **Alert Fatigue:** Asking humans to approve low-risk read/draft operations until they click Approve blindly.

### 🎯 ~4-YoE Production Rule

- Bind approvals to `(run_id, step_id, payload_sha256, resource_etag, expires_at)` and verify with `hmac.compare_digest` before executing.

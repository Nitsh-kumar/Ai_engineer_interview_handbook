## Agents and MCP — 40 revision questions

<a id="q-212"></a>1. **What makes an application an agent?**

→ <a id="ans-q-212"></a>Model chooses some runtime actions; application executes and controls permissions, state, and termination.

<a id="q-213"></a>2. **When is a workflow better?** 60-MIN CORE

→ <a id="ans-q-213"></a>Known steps, predictable control flow, simpler tests; keep uncertain investigation in a bounded stage.

<a id="q-214"></a>3. **What happens in a reasoning loop?**

→ <a id="ans-q-214"></a>Assemble context, obtain action or answer, validate, execute, record observation, repeat within budgets.

<a id="q-215"></a>4. **How do you stop endless agent execution?**

→ <a id="ans-q-215"></a>Deadlines, step/cost/token limits, tool timeouts, repeated-call detection, explicit completion criteria.

<a id="q-216"></a>5. **Why is a plan insufficient evidence of progress?**

→ <a id="ans-q-216"></a>Planned steps differ from completed operations; verify observable outcomes and update state.

<a id="q-217"></a>6. **How do you design reliable tools?**

→ <a id="ans-q-217"></a>Narrow domain actions, clear names, typed arguments, units, side effects, bounded structured results.

<a id="q-218"></a>7. **Does structured output guarantee correctness?**

→ <a id="ans-q-218"></a>Structure only; still validate ownership, domain constraints, preconditions, refusal and truncation.

<a id="q-219"></a>8. **State versus memory versus checkpoint?**

→ <a id="ans-q-219"></a>Operational run facts; retained decision context; durable recovery snapshot; keep external effects separately traceable.

<a id="q-220"></a>9. **How do you resume after a crash?**

→ <a id="ans-q-220"></a>Load checkpoint, reconcile uncertain writes, reuse operation keys, resume unfinished steps under valid authorization.

<a id="q-221"></a>10. **When should an agent retry a tool?** 60-MIN CORE

→ <a id="ans-q-221"></a>Classify failure: correct invalid input, back off transient reads, retry side-effecting calls only on confirmed pre-execution failures before the external request is sent, quarantine ambiguous post-send timeouts or task cancellations (`asyncio.CancelledError`) in `RECONCILIATION_REQUIRED`, and avoid layered retry multiplication.

<a id="q-222"></a>11. **How do you prevent duplicate side effects?** 60-MIN CORE

→ <a id="ans-q-222"></a>Stable business key, atomic deduplication where possible, input fingerprint, stored result and status lookup.

<a id="q-223"></a>12. **What makes human approval valid?**

→ <a id="ans-q-223"></a>Exact target and arguments, resource version, effect, expiry, persisted decision, revalidation before execution.

<a id="q-224"></a>13. **How do you reduce prompt-injection risk?**

→ <a id="ans-q-224"></a>Untrusted content stays data, server-enforced least privilege, constrained egress/tools, secrets outside context.

<a id="q-225"></a>14. **How do you manage long-running context?**

→ <a id="ans-q-225"></a>Explicit operational state, selective retrieval, bounded results, source-preserving summaries, reload exact evidence.

<a id="q-226"></a>15. **When are multiple agents justified?**

→ <a id="ans-q-226"></a>Independent parallel tasks or separate contexts; clear ownership, output contracts, global budgets and integration checks.

<a id="q-227"></a>16. **How do you evaluate an agent?**

→ <a id="ans-q-227"></a>Representative versioned tasks, repeated trials, completion/correctness/permissions/cost/latency, traces and failure categories.

<a id="q-237"></a>26. **In LangGraph, why must parallel fan-out state keys define a Reducer (`Annotated[list, operator.add]`)?**

→ <a id="ans-q-237"></a>Without a reducer, concurrent nodes returning updates to the same key in the same superstep collide; the reducer deterministically merges each branch's partial update.

<a id="q-238"></a>27. **How does LangGraph's `interrupt()` differ from sleeping inside a Python coroutine?**

→ <a id="ans-q-238"></a>`interrupt()` serializes the graph checkpoint to Postgres and terminates the worker task completely (zero RAM/CPU held), resuming on any worker when `Command(resume=...)` arrives hours or days later.

<a id="q-239"></a>28. **What is the difference between `thread_id` and `checkpoint_id` in durable agent checkpointers?**

→ <a id="ans-q-239"></a>`thread_id` identifies the ongoing conversation/workflow timeline; `checkpoint_id` identifies a specific immutable state snapshot at a superstep, enabling time-travel debugging and branching replay.

<a id="q-240"></a>29. **When should you use LangGraph `Send(node, payload)` (Map-Reduce)?**

→ <a id="ans-q-240"></a>When an orchestrator node discovers a dynamic runtime list of subtasks (e.g., 12 files or 8 sub-questions) and fans them out in parallel to worker nodes with isolated input payloads.

<a id="q-241"></a>30. **Why is regex keyword filtering or string-appending `WHERE tenant_id = ...` insufficient for Text-to-SQL security?** 60-MIN CORE

→ <a id="ans-q-241"></a>Attackers or models can use CTEs, subqueries, `UNION` clauses, comments, or system functions (`pg_read_file`) to bypass keyword checks and outer `WHERE` filters; use layered enforcement: parse the SQL AST (`sqlglot`) to verify a single `SELECT` and inspect every referenced table across all subqueries/CTEs against an allowlist, enforce a bounded `LIMIT`, and execute under a non-bypass read-only DB role with `ENABLE` + `FORCE ROW LEVEL SECURITY` policies and `statement_timeout`.

<a id="q-242"></a>31. **How do you sandbox an LLM Code-Execution Agent safely in production?**

→ <a id="ans-q-242"></a>Run generated code inside ephemeral Firecracker microVMs or gVisor containers with `--network=none`, read-only root filesystem, strict CPU/memory/PID cgroups, and zero access to host IAM credentials.

<a id="q-243"></a>32. **How does Reflexion / Evaluator-Optimizer improve agent reliability?**

→ <a id="ans-q-243"></a>Pairs an actor node with a deterministic validator (compiler, SQL `EXPLAIN`, schema checker) or critic rubric that feeds specific actionable error traces back for a bounded number of repair turns (N ≤ 3).

<a id="q-249"></a>38. **How do you prevent context window explosion in a 15-step investigative agent?**

→ <a id="ans-q-249"></a>Truncate large tool payloads at ingestion, store full raw outputs in blob/artifact storage by reference ID, mask stale tool observations from older steps, and maintain a compact structured state scratchpad.

<a id="q-250"></a>39. **When is a Multi-Agent architecture an anti-pattern?**

→ <a id="ans-q-250"></a>When sub-agents share the same tools, pass full chat histories back and forth (multiplying latency and token cost 4 ×), or mutate shared state without a deterministic coordinator.

<a id="q-251"></a>40. **How do you evaluate an Agent offline before deploying a prompt or model upgrade?**

→ <a id="ans-q-251"></a>Record deterministic tool-mocked golden trajectories and grade (1) Final Outcome correctness, (2) Trajectory tool selection & argument validity, (3) Policy/safety guardrails (0 unauthorized tool calls), and (4) Step/token efficiency.

## Python — 32 questions

<a id="q-001"></a>1. **How does CPython execute source?**

→ <a id="ans-q-001"></a>Parse, compile code objects/bytecode, execute frames; implementation/version details vary.

<a id="q-002"></a>2. **What does assignment copy?**

→ <a id="ans-q-002"></a>Binds a name to an object; no automatic object copy.

<a id="q-003"></a>3. **`is` versus `==`?**

→ <a id="ans-q-003"></a>Identity versus equality; use `is None`; avoid identity for numeric/string values.

<a id="q-004"></a>4. **What is mutable?**

→ <a id="ans-q-004"></a>Object can change in place; immutable containers may contain mutable objects.

<a id="q-005"></a>5. **Shallow versus deep copy?** 60-MIN CORE

→ <a id="ans-q-005"></a>Outer copy versus recursive supported contents; resource ownership still matters.

<a id="q-006"></a>6. **Why avoid mutable defaults?**

→ <a id="ans-q-006"></a>Evaluated once at definition; use `None` or a factory for fresh state.

<a id="q-007"></a>7. **How does a list work?**

→ <a id="ans-q-007"></a>Dynamic reference array; O(1) indexing, amortized append, O(n) front insertion.

<a id="q-008"></a>8. **Why use a tuple?**

→ <a id="ans-q-008"></a>Fixed sequence; shallow immutability; hashable only if contents allow it.

<a id="q-009"></a>9. **How do dictionary/set lookups work?**

→ <a id="ans-q-009"></a>Hash and equality; average O(1), collision-dependent worst cases.

<a id="q-010"></a>10. **What makes a valid dictionary key?**

→ <a id="ans-q-010"></a>Stable hash; equal objects require equal hashes; don't mutate equality-relevant state.

<a id="q-011"></a>11. **When use a comprehension?**

→ <a id="ans-q-011"></a>Clear eager transformation; generator for lazy production; explicit loop for complex control flow.

<a id="q-012"></a>12. **How are arguments passed?**

→ <a id="ans-q-012"></a>Local parameter binds same object; mutation visible, local rebinding separate.

<a id="q-013"></a>13. **What do `*args` and `**kwargs` do?**

→ <a id="ans-q-013"></a>Collect extra positional/keyword arguments; call-site forms unpack values.

<a id="q-014"></a>14. **Why use keyword-only parameters?**

→ <a id="ans-q-014"></a>Explicit call contracts; prevent ambiguous positional settings.

<a id="q-015"></a>15. **What is a closure?**

→ <a id="ans-q-015"></a>Function retaining enclosing cells; late binding can capture final loop value.

<a id="q-016"></a>16. **What does a decorator do?**

→ <a id="ans-q-016"></a>Definition-time callable transformation; preserve metadata and async behavior with `wraps`.

<a id="q-017"></a>17. **What is an iterator?**

→ <a id="ans-q-017"></a>`__iter__`, `__next__`, exhaustion; often single-use.

<a id="q-018"></a>18. **What makes a generator memory efficient?**

→ <a id="ans-q-018"></a>Suspended frame, incremental values; entire pipeline must stay bounded/lazy.

<a id="q-019"></a>19. **How does a context manager clean up?**

→ <a id="ans-q-019"></a>Entry/exit protocol; `finally`; async variants; deliberate exception suppression only.

<a id="q-020"></a>20. **Where should exceptions be handled?**

→ <a id="ans-q-020"></a>Recover where possible, translate at boundaries, preserve causes, don't swallow programming errors.

<a id="q-021"></a>21. **Composition versus inheritance?**

→ <a id="ans-q-021"></a>Delegate to collaborators versus specialize hierarchy; choose real contracts over deep hierarchies.

<a id="q-022"></a>22. **ABC versus Protocol?**

→ <a id="ans-q-022"></a>Runtime abstract implementation requirements versus structural static contract.

<a id="q-023"></a>23. **Dataclass versus validation model?**

→ <a id="ans-q-023"></a>Internal record generation versus runtime boundary validation; default factories; shallow frozen behavior.

<a id="q-024"></a>24. **Do type hints validate JSON?**

→ <a id="ans-q-024"></a>Normally no runtime enforcement; validate external inputs explicitly.

<a id="q-025"></a>25. **How does CPython reclaim objects?**

→ <a id="ans-q-025"></a>Reference counting plus cycle detection; allocation/RSS behavior differs.

<a id="q-026"></a>26. **How investigate memory growth?**

→ <a id="ans-q-026"></a>Reachability, unbounded caches/tasks, allocation snapshots, RSS, native allocations.

<a id="q-027"></a>27. **What does the GIL restrict?** 60-MIN CORE

→ <a id="ans-q-027"></a>Conventional CPython bytecode execution; not all native work; not protection from logical races.

<a id="q-028"></a>28. **Threads versus processes?**

→ <a id="ans-q-028"></a>Shared memory/I/O overlap versus isolation/CPU parallelism; serialization and capacity costs.

<a id="q-029"></a>29. **How does asyncio execute work?**

→ <a id="ans-q-029"></a>Cooperative tasks on an event loop; await incomplete I/O; blocking code blocks the loop.

<a id="q-030"></a>30. **How improve a slow Python service?**

→ <a id="ans-q-030"></a>Measure traces/CPU/queueing, fix algorithms and round trips, bound concurrency, compare representative workloads.

<a id="q-031"></a>31. **How does `asyncio.Semaphore` prevent LLM rate-limit storms in `asyncio.gather`?**

→ <a id="ans-q-031"></a>Bounds maximum in-flight coroutines entering the critical section simultaneously while still launching tasks concurrently.

<a id="q-032"></a>32. **Why use `contextvars.ContextVar` instead of a module global in async FastAPI services?**

→ <a id="ans-q-032"></a>Each asyncio Task inherits an isolated copy of the context, preventing cross-request `tenant_id` or `trace_id` bleed across concurrent awaits.

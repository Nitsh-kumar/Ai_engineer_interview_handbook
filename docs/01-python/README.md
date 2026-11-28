# Part 1 — Python

## About this part

Study assumptions: Python 3.11+ syntax, CPython unless specified. Interpreter internals are implementation details, not guarantees for every Python implementation. The conventional GIL-enabled build remains common; free-threaded builds require a separate compatibility decision. Examples explain mechanisms and omit application-specific configuration.

## Topics

- [Execution model, names and identity](01-execution-model-names-and-identity.md) — Names reference objects. Mutation changes an object; assignment changes a binding. CPython compiles before execution, but remains a runtime interpreter. 🧩 Understand it
- [Mutability, copying and default arguments](02-mutability-copying-and-default-arguments.md) — Ask which references are shared, including nested ones. Allocate fresh defaults per call and copy only at deliberate ownership boundaries. 🧩 Understand it
- [Lists, tuples, dictionaries, sets and comprehensions](03-lists-tuples-dictionaries-sets-and-comprehensions.md) — Data-structure choice often matters more than micro-optimizing syntax. Distinguish average complexity, worst-case behavior and total allocation. 🧩 Understand it
- [Functions, arguments and closures](04-functions-arguments-and-closures.md) — Function interfaces are contracts. Understand argument binding and closure capture before using convenient wrappers. 🧩 Understand it
- [Decorators and context managers](05-decorators-and-context-managers.md) — Preserve callable contracts. Use with or async with to make cleanup explicit even when the body fails. 🧩 Understand it
- [Iterators and generators](06-iterators-and-generators.md) — Laziness is end to end. A generator is a paused computation, not a reusable list. 🧩 Understand it
- [Exceptions and error boundaries](07-exceptions-and-error-boundaries.md) — Handle only what you understand. Preserve the cause, clean up reliably and distinguish retryable failures from invalid requests. 🧩 Understand it
- [OOP, abstract classes, dataclasses and types](08-oop-abstract-classes-dataclasses-and-types.md) — Separate interfaces from implementations at real change boundaries. Types improve contracts; runtime validation still belongs at external boundaries. 🧩 Understand it
- [Memory management and garbage collection](09-memory-management-and-garbage-collection.md) — Find the retaining owner before changing garbage-collector settings. Reachability, Python allocations and process RSS are different measurements. 🧩 Understand it
- [GIL, threading, processes and parallelism](10-gil-threading-processes-and-parallelism.md) — Choose based on the bottleneck and actual interpreter build. The GIL neither prevents races nor means Python can never use multiple cores. 🧩 Understand it
- [Asyncio, async/await and the event loop](11-asyncio-async-await-and-the-event-loop.md) — Async improves how a process waits. Bound concurrency, manage task lifetimes and treat cancellation as part of the contract. 🧩 Understand it
- [Practical performance diagnosis](12-practical-performance-diagnosis.md) — Measure the whole request. Improve algorithms, round trips and allocation before syntax-level tuning. 🧩 Understand it

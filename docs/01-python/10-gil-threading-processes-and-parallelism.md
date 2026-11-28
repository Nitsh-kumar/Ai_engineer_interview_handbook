---
title: "GIL, threading, processes and parallelism"
original_id: "1.10"
part: "01-python"
priority: P0
status: todo
last_verified: ""
tags: []
---

# GIL, threading, processes and parallelism

## Interview question

Why did adding threads fail to speed up a CPU-heavy Python preprocessing loop?

## Key takeaway

Choose based on the bottleneck and actual interpreter build. The GIL neither prevents races nor means Python can never use multiple cores.

🧩 Understand it

## Concept

Concurrency means managing overlapping work; parallelism means work executes simultaneously. Threads share a process and memory. Processes have separate address spaces. In a conventional CPython build the GIL restricts simultaneous Python bytecode execution within an interpreter; it is not a business-logic lock.

## How it works

Threads can overlap blocking I/O because the interpreter or native library releases the GIL during many waits. CPU-heavy pure Python generally needs processes for multi-core execution on GIL-enabled builds. Native numeric libraries can release the GIL and use their own threads. Process pools exchange serialized data and incur startup, copying and coordination costs. Free-threaded CPython is a separate build option available from 3.13; supported status changes do not make it the default or make all dependencies thread-safe. Check the actual runtime and extension compatibility.

## Example

Use threads around a synchronous storage SDK when requests mainly wait for network responses. Use a bounded process pool or background worker for CPU-heavy document transformations. Use provider-native batching for embeddings rather than spawning a process per input. Protect a shared token refresh operation with synchronization even on conventional CPython.

🗣️ Say it: your ~60-second answer

## Strong answer

On a GIL-enabled CPython build, those threads still compete to execute Python bytecode. They add scheduling overhead without useful parallel CPU execution. I would profile the loop, improve the algorithm, batch or vectorize where appropriate, then consider a process pool. I would measure serialization and memory costs before choosing its size.

⚠️ Defend it: what breaks and what it costs

## Failure modes

Thread races corrupt shared state. Too many processes exhaust memory. Nested library thread pools oversubscribe the CPU. A process start method changes behavior across platforms or Python versions. Passing a live connection to a child process creates invalid resource ownership.

## Trade-offs

Threads share data cheaply but need synchronization. Processes provide isolation and CPU parallelism but require explicit communication. Async I/O gives efficient waiting when libraries support it; it does not replace CPU capacity.

🧪 Self-test: answer these aloud before moving on

## Follow-up questions

Why can NumPy behave differently? Can a race occur despite the GIL? What must be serializable for a process pool? Why should CPU pools not be created per request?

**🚧 Interview depth ends here.** You are done with this topic when you can answer the ❓ question above *aloud in about 60 seconds*: key takeaway + one example + one failure mode. Rate yourself on the recall card. Saw an unfamiliar term? Click the dotted term for a one-line definition, or press P to park it. Don't open a new tab.

**🔬 Visual cheat sheet (optional): diagram, traps and production rules**

VISUAL CHEAT SHEET **One Kitchen vs. Many Kitchens — GIL Threading, Multiprocessing & Asyncio Timeline**

**💡 Mental Model:** Think of a CPU core as a stove and the CPython GIL (Global Interpreter Lock) as a single chef's knife per process. **Asyncio** is 1 chef in 1 kitchen juggling 1,000 simmering pots on the network (zero thread-switching overhead, best for high-concurrency I/O). **Threading** is 8 chefs in 1 kitchen sharing 1 knife—great when calling C extensions (`numpy`, `onnxruntime`) that release the knife, or blocking SDKs, but terrible for pure-Python CPU loops where chefs fight over the knife every 5ms (`sys.getswitchinterval()`). **Multiprocessing** builds 8 separate kitchens with 8 knives—true multi-core CPU parallelism, at the cost of pickling ingredients through IPC pipes.

1. **Step 1 (Identify the Bottleneck):** Is your code waiting on network bytes (LLM API, Postgres, Redis), running C/C++/Rust native kernels, or executing pure-Python bytecode loops?
2. **Step 2 (Match the Execution Model):** Use `asyncio` for 100–10,000 concurrent network waits; `ThreadPoolExecutor` for blocking I/O libraries or GIL-releasing C extensions; `ProcessPoolExecutor` for pure-Python CPU work (chunking, regex, PDF parsing).
3. **Step 3 (Guard the Boundaries):** Never run a 500ms CPU loop directly on the `asyncio` event loop—offload via `await loop.run_in_executor(...)`.

![Concurrency timeline comparison of GIL threading, multiprocessing, and asyncio event loop](../../assets/diagrams/01-python-gil-threading-processes-and-parallelism-1.svg)

Comparison of Python concurrency models: Threading interleaves bytecode under one GIL; Multiprocessing runs independent interpreters across CPU cores; Asyncio multiplexes thousands of non-blocking sockets on a single thread.

### ✅ When It Shines

- **Asyncio:** Fan-out LLM calls, vector DB queries, SSE token streaming, high-connection gateways.
- **Threads:** Wrapping sync boto3/requests SDKs or running GIL-releasing C++/Rust extensions (`numpy`, `faiss`).
- **Processes:** Heavy pure-Python document parsing, regex scrubbing, or CPU-bound tokenization.

### ⚠️ When It Struggles / Traps

- **The GIL Myth:** The GIL protects CPython's internal refcounts, *not* your application invariants! `counter += 1` or check-then-act on a shared dict still suffers thread race conditions between bytecode opcodes.
- Using `os.fork()` after initializing CUDA/PyTorch or gRPC thread pools deadlocks child processes—always use `mp.get_context("spawn")`.

### 🎯 ~4-YoE Production Rule

- In production AI backends, run multi-worker Uvicorn processes (1 per vCPU for multi-core isolation) + `asyncio` inside each worker + a bounded `ProcessPoolExecutor` for CPU-heavy parsing.

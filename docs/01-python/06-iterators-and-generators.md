---
title: "Iterators and generators"
original_id: "1.6"
part: "01-python"
priority: P0
status: todo
last_verified: ""
tags: []
---

# Iterators and generators

## Interview question

How would you process a document export larger than available RAM?

## Key takeaway

Laziness is end to end. A generator is a paused computation, not a reusable list.

🧩 Understand it

## Concept

An iterable can produce an iterator. An iterator returns successive items through `next()` and raises `StopIteration` at exhaustion. A generator is a convenient iterator implemented with `yield`; its execution pauses between yielded values.

## How it works

A generator call creates a generator object without executing the entire body. Iteration resumes its saved frame, local variables and instruction position. Values can flow through a pipeline without constructing every intermediate list. This reduces peak memory only if every stage remains lazy. Iterators are often single-use; a second traversal can produce nothing. Async iterators support awaiting between items and use `async for`.

## Example

```python
import json

def records(path):
    with open(path, encoding="utf-8") as source:
        for line in source:
            if line.strip():
                yield json.loads(line)

def text_batches(items, batch_size=64):
    batch = []
    for item in items:
        batch.append(item["text"])
        if len(batch) == batch_size:
            yield batch
            batch = []
    if batch:
        yield batch
```

🗣️ Say it: your ~60-second answer

## Strong answer

I would read incrementally, parse bounded records and send bounded batches to the embedding provider. A generator keeps only the current record and batch in memory. I would also check the parser: wrapping a parser that first loads the whole file in a generator does not solve memory usage. I would checkpoint completed batches and limit downstream concurrency.

⚠️ Defend it: what breaks and what it costs

## Failure modes

A generator retains an open file while consumers stall. Errors happen during iteration rather than construction, outside an expected `try` block. `sum` or logging consumes the iterator before the real operation. A queue between lazy stages grows without bounds.

## Trade-offs

Generators reduce memory and improve time to first item, but complicate retries, multiple passes and random access. Materialize small stable results when repeatability is more valuable than streaming.

🧪 Self-test: answer these aloud before moving on

## Follow-up questions

What retains memory in a suspended generator? What happens when you convert it to a list? How do you close a partially consumed stream? How does backpressure propagate?

**🚧 Interview depth ends here.** You are done with this topic when you can answer the ❓ question above *aloud in about 60 seconds*: key takeaway + one example + one failure mode. Rate yourself on the recall card. Saw an unfamiliar term? Click the dotted term for a one-line definition, or press P to park it. Don't open a new tab.

**🔬 Visual cheat sheet (optional): diagram, traps and production rules**

VISUAL CHEAT SHEET **Conveyor Belt vs. Warehouse — Generator Suspended Stack Frames & O(1) Memory**

**💡 Mental Model:** Returning a list (`[parse(x) for x in file]`) builds an entire warehouse in RAM before the caller sees item #1. A generator (`yield`) is a single-item conveyor belt: calling a generator function doesn't run a single line of body code—it returns a `generator` object holding a paused `PyFrameObject` on the heap. Each `next(g)` resumes that exact stack frame at its saved bytecode instruction pointer (`f_lasti`), runs until `yield`, and freezes in place.

1. **Step 1 (Iterable vs. Iterator):** An *Iterable* (like a `list`) implements `__iter__()` to spawn a fresh cursor. An *Iterator* (and every generator) implements both `__iter__()` (returning `self`) and `__next__()`, meaning it is single-pass and exhaustible!
2. **Step 2 (Frame Suspension):** At `yield val`, CPython pauses the frame on the heap—preserving local variables and instruction offset—and hands `val` to the caller.
3. **Step 3 (Cleanup via `GeneratorExit`):** If the consumer breaks early or disconnects, `g.close()` throws `GeneratorExit` into the paused frame so `try...finally` / `with` blocks deterministically release connections.

![Eager list comprehension O(N) memory allocation versus lazy generator pipeline O(1) memory with suspended frame](../../assets/diagrams/01-python-iterators-and-generators-1.svg)

Top: Eager list comprehensions allocate complete intermediate arrays at every stage. Bottom: Chained generators keep paused `PyFrameObject` structs on the heap and pull one record through the entire pipeline on demand.

### ✅ When It Shines

- Streaming LLM SSE token chunks, JSONL dataset ingestion, and DB server-side cursors with flat `O(1)` memory.
- Composing bounded micro-batches via `itertools.islice` or Python 3.12+ `itertools.batched(stream, 128)`.

### ⚠️ When It Struggles / Traps

- **Silent Exhaustion Trap:** Iterating a generator twice (`sum(g)` then `len(list(g))`) silently yields `0` on the second pass without raising an error!
- **Late Binding in Generator Expressions:** `(x + factor for x in items)` evaluates `factor` when consumed, not when defined.

### 🎯 ~4-YoE Production Rule

- If a helper accepts a sequence it must iterate multiple times, type-hint `Sequence[T]` (or check `if isinstance(x, Iterator): x = list(x)`) rather than `Iterable[T]`.
- Always wrap resources inside generators with `try...finally` or `with` so abandoned generators close sockets/files on `GeneratorExit`.

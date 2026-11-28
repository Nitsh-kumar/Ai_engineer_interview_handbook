---
title: "Decorators and context managers"
original_id: "1.5"
part: "01-python"
priority: P0
status: todo
last_verified: ""
tags: []
---

# Decorators and context managers

## Interview question

Why did adding a decorator break my FastAPI endpoint signature?

## Key takeaway

Preserve callable contracts. Use `with` or `async with` to make cleanup explicit even when the body fails.

🧩 Understand it

## Concept

A decorator transforms a function or class at definition time. A context manager defines setup and deterministic cleanup around a block. They solve different problems: decorators adapt calls; context managers manage a lifetime.

## How it works

`@decorate` is roughly `function = decorate(function)`. Stacked decorators apply from the bottom upward. `functools.wraps` preserves metadata and exposes the wrapped function for introspection. A context manager's `__enter__` returns the value bound by `as`; `__exit__` receives exception information and can suppress the exception by returning a truthy value. An async context manager uses awaited entry and exit methods.

## Example

```python
from contextlib import contextmanager
from functools import wraps
from time import perf_counter
import logging

log = logging.getLogger(__name__)

def timed(fn):
    @wraps(fn)
    async def wrapper(*args, **kwargs):
        start = perf_counter()
        try:
            return await fn(*args, **kwargs)
        finally:
            log.info("duration_seconds=%f", perf_counter() - start)
    return wrapper

@contextmanager
def opened(path):
    handle = open(path, encoding="utf-8")
    try:
        yield handle
    finally:
        handle.close()
```

🗣️ Say it: your ~60-second answer

## Strong answer

The framework inspects the callable to derive parameters and dependencies. A wrapper with only `*args, **kwargs` can hide the original signature if metadata is not preserved. I would use `wraps`, preserve async behavior, and test the generated route contract. For authentication I would normally use framework dependencies, where the request lifecycle is explicit.

⚠️ Defend it: what breaks and what it costs

## Failure modes

Cleanup is omitted on an exception. A decorator logs sensitive arguments. A retry decorator retries non-idempotent operations. A context manager returns `True` and accidentally hides a failed transaction. A resource remains open because the generator is never closed.

## Trade-offs

Decorators reduce duplication but hide control flow. Context managers make resource ownership visible at the call site. Keep wrappers narrow and avoid mixing caching, retries, authorization and transaction management inside one decorator.

🧪 Self-test: answer these aloud before moving on

## Follow-up questions

Can a synchronous wrapper accidentally return an unawaited coroutine? In what order do decorators run? What happens if cleanup raises? When should `__exit__` suppress an exception?

**🚧 Interview depth ends here.** You are done with this topic when you can answer the ❓ question above *aloud in about 60 seconds*: key takeaway + one example + one failure mode. Rate yourself on the recall card. Saw an unfamiliar term? Click the dotted term for a one-line definition, or press P to park it. Don't open a new tab.

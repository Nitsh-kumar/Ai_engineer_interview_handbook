---
title: "Functions, arguments and closures"
original_id: "1.4"
part: "01-python"
priority: P0
status: todo
last_verified: ""
tags: []
---

# Functions, arguments and closures

## Interview question

Why do three callbacks created in a loop all return the same number?

## Key takeaway

Function interfaces are contracts. Understand argument binding and closure capture before using convenient wrappers.

🧩 Understand it

## Concept

Functions are objects: they can be passed, returned and stored. `*args` collects extra positional arguments into a tuple; `**kwargs` collects extra keyword arguments into a dictionary. At a call site, `*` and `**` unpack iterables and mappings. Closures retain access to variables in an enclosing function scope.

## How it works

Python binds arguments to parameters before running the body. `/` marks positional-only parameters; parameters after a bare `*` are keyword-only. Closures capture cells associated with enclosing names, rather than freezing each name's current value. Therefore functions created in a loop often observe the final loop value unless values are explicitly bound.

## Example

```python
def retrieve(query, /, *, tenant_id, limit=10):
    return query, tenant_id, limit

# Each closure binds its own value through a default.
handlers = [lambda item=i: item for i in range(3)]
assert [handler() for handler in handlers] == [0, 1, 2]

def counter():
    count = 0
    def increment():
        nonlocal count
        count += 1
        return count
    return increment
```

🗣️ Say it: your ~60-second answer

## Strong answer

The closures look up the same enclosing loop variable when called. They do not automatically snapshot its value on each iteration. I would bind the value as a default parameter or create the callback through a factory. For request handlers, I would prefer explicit arguments if hidden captured state makes concurrency behavior unclear.

⚠️ Defend it: what breaks and what it costs

## Failure modes

A wrapper forwards duplicate arguments and raises `TypeError`. A permissive `**kwargs` layer swallows a misspelled setting. A closure retains a large object unexpectedly. A shared closure counter races between threads because reading, updating and writing are a compound operation.

## Trade-offs

Closures are useful for small local policies. Classes are clearer when state needs inspection, reset, synchronization or multiple operations. Explicit function signatures improve discoverability and static checking; generic forwarding is useful at infrastructure boundaries.

🧪 Self-test: answer these aloud before moving on

## Follow-up questions

How do keyword-only parameters improve API safety? What does `nonlocal` change? When would you use `functools.partial`? Why can unrestricted `**kwargs` hide mistakes?

**🚧 Interview depth ends here.** You are done with this topic when you can answer the ❓ question above *aloud in about 60 seconds*: key takeaway + one example + one failure mode. Rate yourself on the recall card. Saw an unfamiliar term? Click the dotted term for a one-line definition, or press P to park it. Don't open a new tab.

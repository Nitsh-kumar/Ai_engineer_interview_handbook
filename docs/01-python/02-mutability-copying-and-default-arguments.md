---
title: "Mutability, copying and default arguments"
original_id: "1.2"
part: "01-python"
priority: P0
status: todo
last_verified: ""
tags: []
---

# Mutability, copying and default arguments

## Interview question

A chat endpoint leaks previous users' messages into new requests. What Python bug would you check?

## Key takeaway

Ask which references are shared, including nested ones. Allocate fresh defaults per call and copy only at deliberate ownership boundaries.

🧩 Understand it

## Concept

Lists, dictionaries and sets are mutable. Integers, strings and tuples are immutable. Immutability of a container does not imply immutability of its contents. A tuple can hold a mutable list. Hashability requires a stable hash and compatible equality; immutable-looking objects are not automatically hashable.

## How it works

A shallow copy creates a new outer container while retaining references to nested objects. `copy.deepcopy` recursively copies supported contents and uses a memo to preserve relationships and handle cycles. It does not provide a meaningful duplicate of a live database session, file handle or remote service. Function defaults are evaluated when the function definition executes, not on every call.

## Example

```python
from copy import deepcopy

base = {"filters": {"tenant": "a"}}
shallow = base.copy()
deep = deepcopy(base)
shallow["filters"]["tenant"] = "b"
assert base["filters"]["tenant"] == "b"
assert deep["filters"]["tenant"] == "a"

def add_message(message, history=None):
    if history is None:
        history = []
    history.append(message)
    return history
```

🗣️ Say it: your ~60-second answer

## Strong answer

I would inspect shared mutable state, especially `history=[]` in function signatures and module-level lists. A mutable default is reused across calls. I would allocate request state inside the call or use a factory, then verify tenant and conversation identifiers at persistence boundaries. Copying only the outer dictionary would not fix nested shared state.

⚠️ Defend it: what breaks and what it costs

## Failure modes

`[[0] * 3] * 4` repeats references to the same row. A shallow-copied prompt configuration can still share nested tool settings. Deep copying a large retrieval result adds latency and memory without solving resource ownership.

## Trade-offs

Immutable records simplify reasoning and safe sharing. Mutation reduces allocations but needs clear ownership. Copy-on-write at meaningful boundaries is usually easier to audit than copying every object defensively.

🧪 Self-test: answer these aloud before moving on

## Follow-up questions

Can a tuple contain mutable data? When does a custom class become unhashable? Can deep copy be expensive? Why is `None` a better sentinel than an empty list?

**🚧 Interview depth ends here.** You are done with this topic when you can answer the ❓ question above *aloud in about 60 seconds*: key takeaway + one example + one failure mode. Rate yourself on the recall card. Saw an unfamiliar term? Click the dotted term for a one-line definition, or press P to park it. Don't open a new tab.

**🔬 Visual cheat sheet (optional): diagram, traps and production rules**

VISUAL CHEAT SHEET **The Outer Envelope vs. Inner Payload — Shallow Copy & The `def`-Time Default Trap**

**💡 Mental Model:** A shallow copy (`copy.copy()`, `list[:]`, `dict.copy()`) buys a brand-new outer folder and copies the index cards of memory addresses inside—the nested objects on the heap are still shared! And default arguments (`def fn(buf=[])`) are evaluated **once when the module imports (`def` time)** and stored in `fn.__defaults__`, turning that default list into a hidden global singleton across all requests.

1. **Step 1 (Shallow Copy):** Allocates a new top-level container array, copying child pointers `[ptr0, ptr1]`. Appending to the outer container is isolated; mutating `child[0]["role"]` mutates the original!
2. **Step 2 (Deep Copy):** `copy.deepcopy(obj, memo)` recursively clones the entire object graph, tracking visited `id(obj)` addresses in a `memo` dict to survive cyclic references without infinite recursion.
3. **Step 3 (Default Binding):** CPython executes `MAKE_FUNCTION` once at import time, attaching default objects to `__defaults__`. Every call omitting the argument reuses that exact heap address.

![Shallow copy shared inner references versus deep copy and mutable default argument trap](../../assets/diagrams/01-python-mutability-copying-and-default-arguments-1.svg)

Left: Shallow copying a config dictionary duplicates only the top-level keys; nested lists remain aliased across requests. Right: Mutable defaults live inside `fn.__defaults__` on the function object itself, accumulating state across independent invocations.

### ✅ When It Shines

- Shallow copies are fast (`O(K)` top-level keys) when nested values are immutable (`str`, `int`, `tuple`, frozen dataclasses).
- `dataclasses.field(default_factory=list)` and Pydantic `Field(default_factory=list)` safely invoke a factory per instance.

### ⚠️ When It Struggles / Traps

- Sharing a base LLM prompt template dict and calling `cfg.copy()` before `cfg["messages"].append(user_msg)` leaks conversation history across users.
- `copy.deepcopy()` on objects holding DB sessions, sockets, or PyTorch GPU tensors is either 100x slower or throws `TypeError`.

### 🎯 ~4-YoE Production Rule

- Always use `None` sentinel for mutable defaults: `def fn(items: list[str] | None = None): items = [] if items is None else list(items)`.
- Prefer immutable config objects (`@dataclass(frozen=True, slots=True)`) over defensive `deepcopy` in hot paths.

---
title: "Execution model, names and identity"
original_id: "1.1"
part: "01-python"
priority: P0
status: todo
last_verified: ""
tags: []
---

# Execution model, names and identity

## Interview question

Why does a function update my dictionary but fail to replace the caller's dictionary?

## Key takeaway

Names reference objects. Mutation changes an object; assignment changes a binding. CPython compiles before execution, but remains a runtime interpreter.

🧩 Understand it

## Concept

Python source defines objects and operations. A variable is a name bound to an object, not a storage box containing a copied value. `==` compares values according to the object's equality implementation; `is` compares identity. Use `is None`, not identity tests for strings or numbers.

## How it works

CPython parses source, compiles it into code objects containing bytecode, and executes instructions through interpreter frames. A frame contains local state and references to globals and builtins. Imported modules normally execute once per interpreter and are cached in `sys.modules`. A `.pyc` cache can avoid recompilation; it does not turn Python into a standalone native executable. Function calls create frames, bind arguments, execute the body and return an object reference. Name lookup generally follows local, enclosing function, global and builtin scopes. Assignment inside a function normally makes a name local unless `global` or `nonlocal` says otherwise.

## Example

```python
original = {"status": "queued"}
alias = original
alias["status"] = "running"
assert original["status"] == "running"
assert alias is original

def mark(job):
    job["status"] = "done"       # Mutates shared object.
    job = {"status": "new"}      # Rebinds only local name.
```

🗣️ Say it: your ~60-second answer

## Strong answer

Arguments bind local parameter names to the same objects the caller passed. Mutating that dictionary is visible through every reference. Assigning a new dictionary to the parameter changes only the local binding. I make this contract clear: either mutate deliberately or return a new value and assign it at the caller.

⚠️ Defend it: what breaks and what it costs

## Failure modes

Module import can unexpectedly open connections or execute network requests. Circular imports fail depending on import order. Shared module-level dictionaries can mix state between requests. `is` may appear to work on an interned string and fail for an equivalent runtime string.

## Trade-offs

Dynamic dispatch supports flexible integrations but adds runtime checks. Import-time initialization is convenient but makes tests, worker startup and failure recovery harder. Explicit application startup usually gives resources a clearer lifetime.

🧪 Self-test: answer these aloud before moving on

## Follow-up questions

What makes a name local? What executes during import? Why can circular imports expose partially initialized modules? Does bytecode stay stable between Python versions?

**🚧 Interview depth ends here.** You are done with this topic when you can answer the ❓ question above *aloud in about 60 seconds*: key takeaway + one example + one failure mode. Rate yourself on the recall card. Saw an unfamiliar term? Click the dotted term for a one-line definition, or press P to park it. Don't open a new tab.

**🔬 Visual cheat sheet (optional): diagram, traps and production rules**

VISUAL CHEAT SHEET **Python Names as Sticky Notes, Not Storage Boxes — Binding vs. In-Place Mutation**

**💡 Mental Model:** In C/C++, variables are typed memory boxes where assignment overwrites bytes inside the box. In CPython, variables are untyped sticky notes attached to heap-allocated `PyObject` structs (which carry refcount, type pointer, and value). Assignment (`=`) moves a sticky note to a new object; mutation (`.append()`, `[]=`) walks the pointer and alters the heap object in-place, affecting every sticky note attached to it.

1. **Step 1 (Compile to Bytecode):** Source code is parsed into an AST and compiled into stack-machine bytecode (`LOAD_FAST`, `STORE_FAST`, `CALL`) stored in a code object (`__code__`).
2. **Step 2 (Pass-by-Object-Reference):** Calling `fn(x)` copies the 8-byte pointer into the callee's frame local array (`f_localsplus`) and increments `ob_refcnt`—zero payload bytes are copied.
3. **Step 3 (Rebinding vs. Mutating):** Inside `fn`, `param = new_val` rebinds only the local sticky note; `param.append(val)` mutates the shared heap object visible to the caller.

![CPython frame stack and heap object binding versus mutation diagram](../../assets/diagrams/01-python-execution-model-names-and-identity-1.svg)

CPython frame locals store 8-byte pointers to heap PyObjects. Passing a list aliases the same PyListObject; mutating it alters caller state, while integer arithmetic allocates a new PyLongObject and rebinds the local slot.

### ✅ When It Shines

- Zero-copy function argument passing for large dicts, tensors, or Pydantic models.
- O(1) singleton identity checks (`if x is None:` or custom `_MISSING = object()` sentinels).

### ⚠️ When It Struggles / Traps

- In-place mutation of shared request context dicts across async tasks corrupts sibling task state.
- Using `is` for integers or strings (works for `-5..256` in REPL due to CPython interning, fails in prod on dynamic values).

### 🎯 ~4-YoE Production Rule

- Treat input arguments as read-only unless mutation is the explicit contract (and returns `None` like `list.sort()`).
- Never use `if x:` when `0`, `""`, or `[]` are valid inputs—always check `if x is not None:`.

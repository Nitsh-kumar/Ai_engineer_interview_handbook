---
title: "Lists, tuples, dictionaries, sets and comprehensions"
original_id: "1.3"
part: "01-python"
priority: P0
status: todo
last_verified: ""
tags: []
---

# Lists, tuples, dictionaries, sets and comprehensions

## Interview question

Why did replacing a list with a set improve a filtering loop?

## Key takeaway

Data-structure choice often matters more than micro-optimizing syntax. Distinguish average complexity, worst-case behavior and total allocation.

🧩 Understand it

## Concept

Choose a collection by access pattern. Lists preserve order and support indexed mutable sequences. Tuples represent fixed collections. Dictionaries map keys to values and preserve insertion order. Sets represent unique hashable values and support membership and set algebra.

## How it works

A CPython list stores an array of object references with spare capacity. Indexing is O(1); append is amortized O(1); insertion or removal near the front shifts references and is O(n). A tuple stores a fixed sequence of references. Dictionary and set implementations use hash tables: average lookup is O(1), with collision-dependent worst cases. Their keys must obey `a == b` implies `hash(a) == hash(b)`. Dictionary insertion order is a language guarantee in modern Python; set iteration order is not. A comprehension eagerly constructs its result, whereas a generator expression defers production.

## Example

```python
# Keep the most recent score for a document, then filter.
scores = {row["document_id"]: row["score"] for row in rows}
allowed_ids = set(tenant_document_ids)
visible = [doc for doc in results if doc.id in allowed_ids]

from collections import deque
queue = deque(["doc-1", "doc-2"])
next_document = queue.popleft()
```

🗣️ Say it: your ~60-second answer

## Strong answer

The original loop repeatedly scanned the list for membership, so filtering m results against n allowed IDs could approach O(mn). Building a set costs O(n) once and gives average constant-time membership, moving the overall work toward O(n+m). I would still account for memory and preserve output ordering separately if required.

⚠️ Defend it: what breaks and what it costs

## Failure modes

A giant comprehension allocates the full result before downstream processing starts. Repeated `list + [item]` copies the list. Mutable custom keys can corrupt lookup assumptions. A set silently removes duplicates that may carry business meaning. A nested comprehension can conceal an accidental quadratic algorithm.

## Trade-offs

Lists are simple and compact for sequential access; sets spend extra memory to accelerate membership. Comprehensions are good for readable transformations, but explicit loops handle branching, logging and error paths more clearly. Use a deque for frequent operations at both ends.

🧪 Self-test: answer these aloud before moving on

## Follow-up questions

Why is `pop(0)` expensive? How do duplicate dictionary keys behave? Why should you avoid modifying a dictionary while iterating over it? When is a generator better than a list?

**🚧 Interview depth ends here.** You are done with this topic when you can answer the ❓ question above *aloud in about 60 seconds*: key takeaway + one example + one failure mode. Rate yourself on the recall card. Saw an unfamiliar term? Click the dotted term for a one-line definition, or press P to park it. Don't open a new tab.

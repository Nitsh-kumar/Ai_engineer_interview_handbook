---
title: "OOP, abstract classes, dataclasses and types"
original_id: "1.8"
part: "01-python"
priority: P0
status: todo
last_verified: ""
tags: []
---

# OOP, abstract classes, dataclasses and types

## Interview question

How would you allow a RAG service to switch vector providers without rewriting business logic?

## Key takeaway

Separate interfaces from implementations at real change boundaries. Types improve contracts; runtime validation still belongs at external boundaries.

🧩 Understand it

## Concept

Classes combine state and behavior. Composition delegates work to collaborators; inheritance specializes an existing contract. Abstract base classes define required operations. Dataclasses generate routine record methods. Type hints describe expected values for tools and readers; they do not normally enforce runtime types.

## How it works

Attribute lookup follows instance/class rules and the method resolution order. Methods bind the instance automatically. `super()` follows that resolution order rather than simply naming a parent. An ABC can prohibit instantiating classes with unimplemented abstract methods. A `Protocol` expresses a structural contract for type checking. A dataclass can generate initialization, representation and equality; `frozen=True` limits attribute assignment but does not deeply freeze nested contents.

## Example

```python
from dataclasses import dataclass, field
from typing import Protocol

@dataclass(frozen=True)
class SearchHit:
    document_id: str
    score: float
    tags: list[str] = field(default_factory=list)

class Retriever(Protocol):
    async def search(self, query: str, tenant_id: str) -> list[SearchHit]: ...

class AnswerService:
    def __init__(self, retriever: Retriever):
        self.retriever = retriever
```

🗣️ Say it: your ~60-second answer

## Strong answer

I would define the retrieval contract around our use case: query, tenant scope and normalized hits. Provider adapters implement it, while the answer service receives an adapter by composition. A Protocol is enough when static structural typing is useful; an ABC helps when runtime construction must enforce implementations. I would not expose provider-specific response objects throughout the domain.

⚠️ Defend it: what breaks and what it costs

## Failure modes

A mutable class attribute is shared by instances. A frozen dataclass still contains a mutable list. Type hints create false confidence when unvalidated external data enters the system. Inheritance creates overrides that violate assumptions in the base class.

## Trade-offs

Dataclasses fit internal records; Pydantic fits runtime boundary validation. ABCs make hierarchy explicit; Protocols allow independent implementations. Prefer a small useful interface over a generic abstraction with dozens of unused methods.

🧪 Self-test: answer these aloud before moving on

## Follow-up questions

What does dependency inversion achieve here? How do you validate untrusted JSON? Why use `default_factory`? Why does `Optional[str]` mean `str | None`, not automatically an optional argument?

**🚧 Interview depth ends here.** You are done with this topic when you can answer the ❓ question above *aloud in about 60 seconds*: key takeaway + one example + one failure mode. Rate yourself on the recall card. Saw an unfamiliar term? Click the dotted term for a one-line definition, or press P to park it. Don't open a new tab.

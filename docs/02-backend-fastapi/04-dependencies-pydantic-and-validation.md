---
title: "Dependencies, Pydantic and validation"
original_id: "2.4"
part: "02-backend-fastapi"
priority: P0
status: todo
last_verified: ""
tags: []
---

# Dependencies, Pydantic and validation

## Interview question

Why use both type hints and Pydantic?

## Key takeaway

Validate structure at the boundary, business rules in the service and permissions against the requested resource.

🧩 Understand it

## Concept

Dependency injection supplies collaborators and request-scoped context without constructing everything inside route functions. Pydantic validates untrusted values against a declared model. Validation checks shape and constraints; authorization checks permission, and neither replaces the other.

## How it works

FastAPI builds a dependency graph, resolves nested dependencies and normally reuses a dependency result within the same request unless caching is disabled. Dependencies can return values or yield resources with cleanup. Pydantic v2 parses input through its validation system and can coerce compatible values unless strict behavior is requested. Constraints apply to fields; cross-field rules need explicit validators. A response model defines the public output contract and can filter internal fields.

## Example

```python
from typing import Annotated
from fastapi import Depends
from pydantic import BaseModel, ConfigDict, Field

class AskRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    question: str = Field(min_length=1, max_length=4000)
    top_k: int = Field(default=5, ge=1, le=20, strict=True)

class AskResponse(BaseModel):
    answer: str
    citation_ids: list[str]

@app.post("/v1/answers", response_model=AskResponse)
async def answer(
    body: AskRequest,
    user: Annotated[Principal, Depends(current_principal)],
):
    return await answer_service.answer(body.question, user.tenant_id, body.top_k)
```

`Principal`, `current_principal` and `answer_service` are application collaborators. Tenant identity comes from verified authentication context, not a trusted request-body field.

🗣️ Say it: your ~60-second answer

## Strong answer

Type hints help static tools check our own code, but external JSON is untrusted at runtime. Pydantic validates it at the API boundary and gives a predictable error structure. I would use bounded lengths and counts to protect expensive processing, then perform domain checks and authorization in the service. I would also define an output model to avoid exposing internal fields.

⚠️ Defend it: what breaks and what it costs

## Failure modes

Coercion accepts values the domain wanted rejected. An unlimited prompt or batch size causes cost spikes. A response accidentally includes an API key from an ORM object. A validation error reveals secret input in logs. Dependency overrides in tests differ from the production lifetime.

## Trade-offs

Strict input contracts reject ambiguity but can break existing clients. Coercion helps ergonomic interfaces but should be deliberate. Use separate create, update, persistence and response models where their contracts differ.

🧪 Self-test: answer these aloud before moving on

## Follow-up questions

How does Pydantic v2 differ from v1 APIs? Can strict JSON validation differ from strict Python-object validation? Does a valid URL make a fetch safe? When does dependency cleanup run?

**🚧 Interview depth ends here.** You are done with this topic when you can answer the ❓ question above *aloud in about 60 seconds*: key takeaway + one example + one failure mode. Rate yourself on the recall card. Saw an unfamiliar term? Click the dotted term for a one-line definition, or press P to park it. Don't open a new tab.

---
title: "HTTP, REST, methods and status codes"
original_id: "2.1"
part: "02-backend-fastapi"
priority: P0
status: todo
last_verified: ""
tags: []
---

# HTTP, REST, methods and status codes

## Interview question

Why return 202 for document ingestion rather than keep the HTTP request open?

## Key takeaway

Methods express semantics, not merely route names. Status codes must match what has actually completed.

🧩 Understand it

## Concept

HTTP defines request and response semantics. REST is an architectural style built around resources, representations and a uniform interface. An HTTP JSON API is not automatically fully RESTful; in interviews, explain its concrete resource and state semantics rather than debating labels.

## How it works

A request has a method, target, headers and optionally a body. The response has a status, headers and optionally a body. TLS protects transport. A TCP connection can carry multiple requests depending on protocol and keep-alive behavior; HTTP/2 multiplexes streams. GET is safe and idempotent by semantics. PUT and DELETE are idempotent in intended effect; repeated calls may produce different responses. POST normally does not promise idempotency. PATCH can be idempotent depending on the operation, such as setting a field versus incrementing it.

## Example

`POST /v1/documents` creates an upload record and returns `201 Created` plus `Location`. `POST /v1/documents/d1/ingestions` accepts durable processing and returns `202 Accepted` with an operation URL. `GET /v1/operations/o1` returns its current status. `204 No Content` has no response body. `400` means an invalid request; FastAPI commonly uses `422` for schema validation. `401` means authentication is needed or failed; `403` means access is forbidden. `409` represents a state conflict, `429` rate limiting, `502` a bad upstream response, `503` temporary unavailability and `504` a gateway timeout.

🗣️ Say it: your ~60-second answer

## Strong answer

Ingestion can outlive a normal request deadline. I would persist an operation, enqueue work and return a status URL. A 202 means accepted for processing, not completed successfully. The status endpoint must expose eventual success or failure. I would make creation safe under client retries and avoid claiming acceptance before durable work exists.

⚠️ Defend it: what breaks and what it costs

## Failure modes

A GET endpoint triggers a billable job and is repeated by a crawler or retrying intermediary. A 200 response contains an unstructured failure string that clients treat as success. A 202 is returned before enqueueing fails, leaving a job that never executes.

## Trade-offs

Resource-oriented routes provide predictable contracts. Command-like operations are reasonable when they represent real domain actions. Keep behavior explicit and document retry, validation and state-transition rules.

🧪 Self-test: answer these aloud before moving on

## Follow-up questions

Can a DELETE return 404 on its second call and remain idempotent? Can GET have a body? When should a resource use PUT versus PATCH? Which headers influence caching?

**🚧 Interview depth ends here.** You are done with this topic when you can answer the ❓ question above *aloud in about 60 seconds*: key takeaway + one example + one failure mode. Rate yourself on the recall card. Saw an unfamiliar term? Click the dotted term for a one-line definition, or press P to park it. Don't open a new tab.

---
title: "Exceptions and error boundaries"
original_id: "1.7"
part: "01-python"
priority: P0
status: todo
last_verified: ""
tags: []
---

# Exceptions and error boundaries

## Interview question

Where should retries and exception handling live in a layered backend?

## Key takeaway

Handle only what you understand. Preserve the cause, clean up reliably and distinguish retryable failures from invalid requests.

🧩 Understand it

## Concept

Exceptions separate successful results from failures. Catch failures at a level that can recover or translate them meaningfully. An empty list is not a safe substitute for a failed database query when it makes users believe no data exists.

## How it works

Python searches the active stack for a matching handler and unwinds frames. `finally` runs during normal exit and exception unwinding. `else` runs only when the `try` body completes without an exception. `raise ... from exc` preserves an explicit cause. Most application failures derive from `Exception`; process-exit and cancellation-related control signals require more care than a blanket catch.

## Example

```python
class DocumentUnavailable(Exception):
    pass

def read_document(store, document_id):
    try:
        return store.read(document_id)
    except TimeoutError as exc:
        raise DocumentUnavailable(document_id) from exc
```

Catch this domain failure at the API boundary, record the internal cause, and return a stable public error without stack traces or credentials.

🗣️ Say it: your ~60-second answer

## Strong answer

The adapter translates provider-specific failures into meaningful categories. The orchestration layer decides whether retrying is safe within its deadline. The API boundary maps the final outcome to a response. I avoid retrying independently at every layer, because three retries at three layers can multiply calls and overload the dependency.

⚠️ Defend it: what breaks and what it costs

## Failure modes

A broad handler hides a programming error. Cleanup overwrites the original exception. A `return` in `finally` suppresses a failure. Logs expose tokens. Async cancellation is caught and ignored, preventing shutdown or violating a deadline. Repeated logging at every layer produces noise without improving diagnosis.

## Trade-offs

Specific exceptions give callers useful decisions but create a larger public error vocabulary. Translate at boundaries, preserve causes internally and avoid exposing every vendor exception as your domain API.

🧪 Self-test: answer these aloud before moving on

## Follow-up questions

Why use exception chaining? Why is `except: pass` dangerous? Should validation failures be retried? What does a return statement in `finally` do?

**🚧 Interview depth ends here.** You are done with this topic when you can answer the ❓ question above *aloud in about 60 seconds*: key takeaway + one example + one failure mode. Rate yourself on the recall card. Saw an unfamiliar term? Click the dotted term for a one-line definition, or press P to park it. Don't open a new tab.

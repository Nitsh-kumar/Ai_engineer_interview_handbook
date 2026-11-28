---
title: "File uploads, streaming and WebSockets"
original_id: "2.8"
part: "02-backend-fastapi"
priority: P0
status: todo
last_verified: ""
tags: []
---

# File uploads, streaming and WebSockets

### Production Pattern: FastAPI SSE Streaming with Client Disconnect Cancellation

```python
import asyncio
import json
from collections.abc import AsyncIterator
from fastapi import FastAPI, Request
from fastapi.responses import StreamingResponse

app = FastAPI()

async def llm_token_stream(prompt: str) -> AsyncIterator[str]:
    for idx, token in enumerate(["Here", " is", " the", " grounded", " answer."]):
        await asyncio.sleep(0.1)  # Simulated upstream LLM chunk wait
        yield token

@app.post("/v1/chat/stream")
async def stream_chat(request: Request, prompt: str) -> StreamingResponse:
    async def event_generator() -> AsyncIterator[str]:
        stream = llm_token_stream(prompt)
        try:
            async for token in stream:
                # Stop generating & stop billing if the client closed the tab!
                if await request.is_disconnected():
                    break
                payload = json.dumps({"delta": token})
                yield f"event: token\ndata: {payload}\n\n"
            yield "event: done\ndata: [DONE]\n\n"
        except asyncio.CancelledError:
            # Triggered by ASGI server when client socket drops mid-await
            raise
        finally:
            # Deterministic cleanup: closes upstream httpx/OpenAI stream
            if hasattr(stream, "aclose"):
                await stream.aclose()

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache, no-transform",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",  # Prevents Nginx from buffering SSE chunks!
        },
    )
```

## Interview question

Can you change a streaming response to HTTP 500 after sending the first tokens?

## Key takeaway

Bound bytes and buffers. A stream needs a completion protocol, and a long-lived connection needs explicit lifecycle management.

🧩 Understand it

## Concept

Uploads receive potentially large, untrusted bytes. Streaming sends results incrementally. WebSockets provide a persistent bidirectional channel. Server-sent events provide a simpler server-to-browser event stream over HTTP when the client does not need a persistent bidirectional protocol.

## How it works

Multipart parsers separate upload fields. FastAPI `UploadFile` uses a spooled file interface, avoiding an unconditional single in-memory byte string; calling `read()` without a bound can still load the entire file. `StreamingResponse` consumes an iterator or async iterator and sends body chunks. Headers and status are generally committed before all chunks complete. WebSockets perform an HTTP handshake and then exchange frames; each connection consumes application capacity and needs lifecycle handling.

## Example

A browser uploads a PDF directly to object storage using a limited upload authorization, then submits its object ID to an ingestion API. The API validates size, type, ownership and policy, and a worker parses it. For answer streaming, send events such as `start`, `token`, `citation`, `error` and `done`. Include a request ID so the client can reconcile disconnects with server state.

🗣️ Say it: your ~60-second answer

## Strong answer

Generally no: status and headers have already been sent. I validate and authorize before starting the stream, then define an application-level error event for failures during generation. I also handle client disconnects and cancel upstream work where possible. Streaming improves time to first output, but the final completion still needs an explicit success indicator.

⚠️ Defend it: what breaks and what it costs

## Failure modes

An upload exceeds parser or storage limits. A forged filename causes path traversal. A document contains malicious content. Slow consumers accumulate buffers. Proxies terminate idle streams. A disconnected browser leaves paid generation running. In-memory WebSocket connection maps do not span workers.

## Trade-offs

Direct object-storage uploads reduce API memory and network load. Streaming improves perceived latency but complicates retries and errors. WebSockets support bidirectional interaction but require reconnection, heartbeat and distribution policies. SSE is often sufficient for answer tokens.

🧪 Self-test: answer these aloud before moving on

## Follow-up questions

How do reverse-proxy buffers affect streaming? What is backpressure? How do WebSockets authenticate and reconnect? Does every emitted token correspond to one network packet?

**🚧 Interview depth ends here.** You are done with this topic when you can answer the ❓ question above *aloud in about 60 seconds*: key takeaway + one example + one failure mode. Rate yourself on the recall card. Saw an unfamiliar term? Click the dotted term for a one-line definition, or press P to park it. Don't open a new tab.

**🔬 Visual cheat sheet (optional): diagram, traps and production rules**

VISUAL CHEAT SHEET **Choosing the Pipe — SSE Streaming vs. WebSockets vs. HTTP 202 Async Polling**

**💡 Mental Model:** Don't use a complex bidirectional tunnel when a one-way firehose or a claim ticket will do: **SSE (`text/event-stream`)** is a standard HTTP response kept open to push server-to-client tokens—it works natively with HTTP/2, corporate proxies, and auth headers, making it the gold standard for LLM token streaming. **WebSockets** upgrade TCP into a stateful full-duplex pipe—use only when the client continuously streams binary/events back (e.g., real-time voice audio or collaborative canvas). **HTTP 202 + Job ID** is a dry-cleaner claim ticket—essential when jobs take minutes (PDF ingestion, fine-tuning, batch video) and would otherwise get killed by 60s load-balancer timeouts.

1. **Step 1 (Time-to-First-Byte vs. Total Duration):** SSE drops perceived latency from 12s (full LLM generation) to 250ms (first token) by flushing `data: {...}\n\n` frames immediately.
2. **Step 2 (Proxy Buffering Trap):** Reverse proxies (Nginx/Cloudflare) buffer chunked responses by default; always emit `X-Accel-Buffering: no` and `Cache-Control: no-cache` on SSE responses.
3. **Step 3 (Abort Upstream on Disconnect):** When a user clicks "Stop Generating" or closes the tab, detect disconnection and cancel the upstream LLM stream immediately so you stop burning GPU/API tokens!

![Comparison of Server-Sent Events SSE, WebSockets, and HTTP 202 Async Polling architectures](../../assets/diagrams/02-backend-fastapi-file-uploads-streaming-and-websockets-1.svg)

Protocol architecture guide: SSE for server-to-client LLM token streaming over standard HTTP, WebSockets for low-latency bidirectional audio/events, and HTTP 202 Accepted + Queue for durable multi-minute jobs.

### ✅ When It Shines

- **SSE:** Streaming ChatGPT-style completions, tool-call progress events, and reasoning traces over standard HTTP/2.
- **Chunked `UploadFile`:** Streaming large PDF/audio uploads in 1MB chunks to S3 without loading the entire file into pod RAM.

### ⚠️ When It Struggles / Traps

- Calling `await file.read()` without a byte size argument lets a single 2GB upload OOM-kill your FastAPI container.
- Keeping an SSE or HTTP connection open for a 4-minute batch RAG evaluation fails randomly when AWS ALB / Cloudflare cuts idle connections at 60–100s.

### 🎯 ~4-YoE Production Rule

- Default to **SSE** for interactive LLM generation (<60s), **HTTP 202 + Task Queue** for anything >30s or requiring retry durability, and **WebSockets** strictly when sub-100ms client-to-server streaming is required.

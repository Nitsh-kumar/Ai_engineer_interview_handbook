import asyncio, json
from fastapi import FastAPI, Request
from fastapi.responses import StreamingResponse

app = FastAPI()

async def stream_llm_sse(request: Request, prompt: str, llm_client, run_id: str):
    stream_handle = await llm_client.open_stream(prompt=prompt)
    try:
        async for token in stream_handle:
            if await request.is_disconnected():
                # Immediately abort upstream generation so we stop burning output tokens!
                await stream_handle.aclose()
                break
            payload = json.dumps({"run_id": run_id, "delta": token})
            yield f"event: token\ndata: {payload}\n\n"
        yield f"event: done\ndata: {json.dumps({'run_id': run_id, 'status': 'complete'})}\n\n"
    except asyncio.CancelledError:
        await stream_handle.aclose()
        raise
    finally:
        await stream_handle.aclose()

@app.post("/v1/chat/stream")
async def chat_stream_endpoint(request: Request, body: dict):
    return StreamingResponse(
        stream_llm_sse(request, body["prompt"], request.app.state.llm, body["run_id"]),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )

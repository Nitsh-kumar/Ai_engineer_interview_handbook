import asyncio
import json
import sqlite3
from pathlib import Path

import pytest

LAB_PATH = 'applied-ai/06_6_fastapi_streaming_sse_generator_with_client_disconnect_cancellation.py'
def test_sse_stream_emits_tokens_and_terminal_event(load_lab):
    pytest.importorskip("fastapi")
    module = load_lab(LAB_PATH)

    class Request:
        async def is_disconnected(self):
            return False

    class Stream:
        async def __aiter__(self):
            for token in ("hello", " world"):
                yield token

        async def aclose(self):
            return None

    class Client:
        async def open_stream(self, prompt):
            assert prompt == "question"
            return Stream()

    async def collect():
        return [
            item async for item in module.stream_llm_sse(
                Request(), "question", Client(), "run-1"
            )
        ]

    events = asyncio.run(collect())
    assert json.loads(events[0].split("data: ", 1)[1]) == {
        "run_id": "run-1",
        "delta": "hello",
    }
    assert events[-1].startswith("event: done\n")
    assert json.loads(events[-1].split("data: ", 1)[1]) == {
        "run_id": "run-1",
        "status": "complete",
    }

import asyncio
import json
import sqlite3
from pathlib import Path

import pytest

LAB_PATH = 'applied-ai/07_7_idempotent_tool_execution_wrapper_with_payload_fingerprinting_task_cancellation_and_ambiguous_outcome_quarantine.py'
def test_idempotent_tool_replays_success_and_quarantines_ambiguous_outcomes(load_lab):
    module = load_lab(LAB_PATH)
    store = {}
    calls = []

    async def succeeds(value):
        calls.append(value)
        return {"value": value}

    async def exercise_success():
        first = await module.execute_idempotent_tool(
            "key-1", "lookup", {"value": 4}, store, succeeds
        )
        replay = await module.execute_idempotent_tool(
            "key-1", "lookup", {"value": 4}, store, succeeds
        )
        assert first["_idempotent_replay"] is False
        assert replay["_idempotent_replay"] is True
        assert calls == [4]
        with pytest.raises(module.IdempotencyConflictError):
            await module.execute_idempotent_tool(
                "key-1", "lookup", {"value": 5}, store, succeeds
            )

    asyncio.run(exercise_success())

    async def ambiguous(**kwargs):
        raise TimeoutError("response lost")

    async def exercise_ambiguous():
        with pytest.raises(module.AmbiguousExecutionError):
            await module.execute_idempotent_tool(
                "key-2", "mutate", {"value": 1}, store, ambiguous
            )
        assert store["key-2"]["status"] == "RECONCILIATION_REQUIRED"
        with pytest.raises(module.AmbiguousExecutionError):
            await module.execute_idempotent_tool(
                "key-2", "mutate", {"value": 1}, store, succeeds
            )

    asyncio.run(exercise_ambiguous())

import asyncio
import json
import sqlite3
from pathlib import Path

import pytest

LAB_PATH = 'python-backend/f1_f1_sync_and_async_aware_timing_plus_bounded_retry_decorator_functools_wraps.py'
def test_timed_retry_preserves_metadata_and_handles_sync_and_async(load_lab):
    module = load_lab(LAB_PATH)
    calls = []

    @module.timed_retry(max_attempts=3, base_delay=0)
    def sync_call():
        calls.append("sync")
        if len(calls) < 3:
            raise TimeoutError
        return "done"

    assert sync_call() == "done"
    assert len(calls) == 3
    assert sync_call.__name__ == "sync_call"

    async_calls = []

    @module.timed_retry(max_attempts=2, base_delay=0)
    async def async_call():
        async_calls.append(True)
        if len(async_calls) == 1:
            raise ConnectionError
        return "async done"

    assert asyncio.run(async_call()) == "async done"
    assert len(async_calls) == 2

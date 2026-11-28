import asyncio
import json
import sqlite3
from pathlib import Path

import pytest

LAB_PATH = 'applied-ai/01_1_bounded_async_llm_batch_runner_semaphore_plus_exponential_backoff_plus_jitter.py'
def test_bounded_batch_limits_concurrency_and_retries_transient_errors(load_lab, monkeypatch):
    module = load_lab(LAB_PATH)
    original_sleep = asyncio.sleep

    async def no_wait(delay):
        await original_sleep(0)

    monkeypatch.setattr(module.asyncio, "sleep", no_wait)
    monkeypatch.setattr(module.random, "uniform", lambda low, high: low)
    active = 0
    peak = 0
    attempts = {}

    async def worker(item):
        nonlocal active, peak
        active += 1
        peak = max(peak, active)
        await asyncio.sleep(0)
        active -= 1
        attempts[item] = attempts.get(item, 0) + 1
        if item == "retry" and attempts[item] == 1:
            raise module.RetryableLLMError("temporary")
        return item.upper()

    results = asyncio.run(
        module.run_bounded_batch(["a", "retry", "c"], worker, max_concurrency=2, max_retries=1)
    )
    assert results == ["A", "RETRY", "C"]
    assert attempts["retry"] == 2
    assert peak <= 2

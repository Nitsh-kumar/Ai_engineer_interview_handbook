import asyncio
import json
import sqlite3
from pathlib import Path

import pytest

LAB_PATH = 'applied-ai/04_4_async_dual_token_bucket_rate_limiter_rpm_plus_tpm_with_capacity_validation_and_overdraft_reconciliation.py'
def test_dual_bucket_rejects_impossible_reservations_and_tracks_overdraft(load_lab):
    module = load_lab(LAB_PATH)
    limiter = module.DualTokenBucketLimiter(rpm_limit=2, tpm_limit=10)

    with pytest.raises(ValueError):
        asyncio.run(limiter.acquire(11))
    with pytest.raises(ValueError):
        asyncio.run(limiter.acquire(0))

    async def reserve_and_reconcile():
        await limiter.acquire(6)
        await limiter.reconcile(6, 12)

    asyncio.run(reserve_and_reconcile())
    assert limiter.llm_tokens < -1.9

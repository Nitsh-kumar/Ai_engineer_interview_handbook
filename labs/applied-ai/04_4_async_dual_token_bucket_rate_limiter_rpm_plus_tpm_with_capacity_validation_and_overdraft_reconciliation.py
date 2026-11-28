"""Key Invariants & Boundaries: (1) Reject impossible requests (estimated_tokens > tpm_cap or <= 0) immediately with ValueError so callers never wait forever for a bucket to fill above its maximum capacity; (2) when actual_tokens > estimated_tokens, allow reconcile() to record negative balance debt that subsequent refills pay down rather than clamping to 0.0 and forgiving the overrun; (3) note that an in-process limiter only paces a single Python worker—use a shared Redis Lua script (§4.4) for deployment-wide enforcement across replicas, and remember that local token estimates do not replace the provider's authoritative quota accounting."""

import asyncio, time

class DualTokenBucketLimiter:
    '''
    Per-process async admission controller enforcing both Requests-Per-Minute (RPM)
    and Tokens-Per-Minute (TPM) budgets with post-call usage reconciliation.
    '''
    def __init__(self, rpm_limit: float, tpm_limit: float):
        if rpm_limit < 1.0 or tpm_limit < 1.0:
            raise ValueError("rpm_limit and tpm_limit must both be >= 1.0")
        self.rpm_cap, self.tpm_cap = float(rpm_limit), float(tpm_limit)
        self.req_tokens, self.llm_tokens = float(rpm_limit), float(tpm_limit)
        self.req_rate, self.tpm_rate = self.rpm_cap / 60.0, self.tpm_cap / 60.0
        self.updated_at = time.monotonic()
        self._lock = asyncio.Lock()

    def _refill(self) -> None:
        now = time.monotonic()
        elapsed = max(0.0, now - self.updated_at)
        self.req_tokens = min(self.rpm_cap, self.req_tokens + elapsed * self.req_rate)
        self.llm_tokens = min(self.tpm_cap, self.llm_tokens + elapsed * self.tpm_rate)
        self.updated_at = now

    async def acquire(self, estimated_tokens: int) -> None:
        if estimated_tokens <= 0:
            raise ValueError("estimated_tokens must be > 0")
        if estimated_tokens > self.tpm_cap:
            raise ValueError(
                f"estimated_tokens ({estimated_tokens}) exceeds bucket capacity ({self.tpm_cap}); "
                "rejecting immediately to prevent an infinite wait."
            )
        while True:
            async with self._lock:
                self._refill()
                if self.req_tokens >= 1.0 and self.llm_tokens >= estimated_tokens:
                    self.req_tokens -= 1.0
                    self.llm_tokens -= estimated_tokens
                    return
                wait_req = max(0.0, (1.0 - self.req_tokens) / self.req_rate)
                wait_tpm = max(0.0, (estimated_tokens - self.llm_tokens) / self.tpm_rate)
                sleep_for = max(wait_req, wait_tpm, 0.01)
            await asyncio.sleep(sleep_for)

    async def reconcile(self, estimated_tokens: int, actual_tokens: int) -> None:
        '''Refunds unused reserved tokens or debits excess usage (allowing negative debt to be refilled).'''
        if estimated_tokens <= 0 or actual_tokens < 0:
            raise ValueError("Invalid token counts for reconciliation")
        async with self._lock:
            self._refill()
            diff = estimated_tokens - actual_tokens
            # Cap refunds at tpm_cap, but do NOT clamp to 0.0 when actual_tokens > estimated_tokens
            # so token overruns are paid back by future refill time.
            self.llm_tokens = min(self.tpm_cap, self.llm_tokens + diff)

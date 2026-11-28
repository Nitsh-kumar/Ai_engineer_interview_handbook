import asyncio, random
from typing import Callable, Awaitable, TypeVar

T = TypeVar("T")

class RetryableLLMError(Exception):
    '''Raised on HTTP 429 Rate Limit, 502, 503, 504, or network timeout.'''

async def run_bounded_batch(
    items: list[str],
    worker_fn: Callable[[str], Awaitable[T]],
    max_concurrency: int = 10,
    max_retries: int = 4,
    per_call_timeout: float = 15.0,
) -> list[T | Exception]:
    sem = asyncio.Semaphore(max_concurrency)

    async def _invoke_one(item: str) -> T | Exception:
        async with sem:
            for attempt in range(max_retries + 1):
                try:
                    async with asyncio.timeout(per_call_timeout):
                        return await worker_fn(item)
                except (RetryableLLMError, TimeoutError) as exc:
                    if attempt == max_retries:
                        return exc
                    # Bounded exponential backoff with jitter
                    backoff = min(20.0, (0.5 * (2 ** attempt))) * random.uniform(0.5, 1.0)
                    await asyncio.sleep(backoff)
                except Exception as fatal_exc:  # Non-retryable 400 / validation error
                    return fatal_exc
        return RuntimeError("Unreachable")

    return await asyncio.gather(*(_invoke_one(x) for x in items))

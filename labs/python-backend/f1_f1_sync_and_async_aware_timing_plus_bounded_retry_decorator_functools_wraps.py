import asyncio, functools, inspect, time
from typing import Any, Callable, TypeVar

F = TypeVar("F", bound=Callable[..., Any])

def timed_retry(max_attempts: int = 3, base_delay: float = 0.05, retry_on: tuple[type[Exception], ...] = (TimeoutError, ConnectionError)):
    '''Preserves function metadata (__name__, __doc__, signature) and supports both sync and async functions.'''
    if max_attempts < 1:
        raise ValueError("max_attempts must be >= 1")

    def decorator(fn: F) -> F:
        if inspect.iscoroutinefunction(fn):
            @functools.wraps(fn)
            async def async_wrapper(*args: Any, **kwargs: Any) -> Any:
                for attempt in range(1, max_attempts + 1):
                    t0 = time.perf_counter()
                    try:
                        return await fn(*args, **kwargs)
                    except retry_on:
                        if attempt == max_attempts:
                            raise
                        await asyncio.sleep(base_delay * (2 ** (attempt - 1)))
                    finally:
                        _elapsed_ms = (time.perf_counter() - t0) * 1000.0
            return async_wrapper  # type: ignore[return-value]

        @functools.wraps(fn)
        def sync_wrapper(*args: Any, **kwargs: Any) -> Any:
            for attempt in range(1, max_attempts + 1):
                t0 = time.perf_counter()
                try:
                    return fn(*args, **kwargs)
                except retry_on:
                    if attempt == max_attempts:
                        raise
                    time.sleep(base_delay * (2 ** (attempt - 1)))
                finally:
                    _elapsed_ms = (time.perf_counter() - t0) * 1000.0
        return sync_wrapper  # type: ignore[return-value]
    return decorator

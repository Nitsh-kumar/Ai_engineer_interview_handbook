"""Key Invariants & Production Boundaries: (1) Never claim that a local wrapper alone guarantees “at-most-once” or “exactly-once” external side effects—if the downstream tool commits a mutation and the network response times out or the caller cancels the task, deleting the operation record would allow a retry to execute the mutation a second time; (2) distinguish a confirmed PreExecutionError (raised before the external request is sent, safe to clear and retry) from an ambiguous timeout, connection drop, or asyncio.CancelledError after execution has started (remember that in Python 3.8+, asyncio.CancelledError inherits from BaseException and bypasses except Exception:!), which must be caught explicitly, quarantined in RECONCILIATION_REQUIRED, and re-raised; (3) cancellation while waiting to acquire another operation's lock happens before entering the critical section and must never alter the active operation's record; (4) an in-memory dict + per-key asyncio.Lock only coordinates coroutines inside a single process and does not survive restarts—in production, store the operation record in PostgreSQL (UNIQUE (tenant_id, idempotency_key)) and pass the idempotency key to the downstream provider API."""

import asyncio, hashlib, json
from typing import Any, Callable, Awaitable

class IdempotencyConflictError(Exception):
    '''Raised when the same idempotency_key is reused with different tool arguments.'''

class PreExecutionError(Exception):
    '''Raised when validation or preflight fails BEFORE any external side effect is sent.'''

class AmbiguousExecutionError(Exception):
    '''Raised when execution fails or times out AFTER the external effect may have started.'''

_KEY_LOCKS: dict[str, asyncio.Lock] = {}

async def execute_idempotent_tool(
    idempotency_key: str,
    tool_name: str,
    tool_args: dict[str, Any],
    store: dict[str, dict],
    fn: Callable[..., Awaitable[dict]],
) -> dict:
    '''
    Single-process teaching implementation of idempotent tool state transitions:
    - Replays cached result on COMPLETED with matching payload fingerprint.
    - Rejects mutated arguments on the same key with IdempotencyConflictError.
    - Clears record ONLY on confirmed PreExecutionError before external I/O.
    - Quarantines ambiguous timeouts/errors AND post-start asyncio.CancelledError in
      RECONCILIATION_REQUIRED to block blind re-execution, while re-raising CancelledError.
    - Cancellation while waiting on `async with lock:` does not modify the active record.
    '''
    canonical = json.dumps({"tool": tool_name, "args": tool_args}, sort_keys=True)
    arg_hash = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
    lock = _KEY_LOCKS.setdefault(idempotency_key, asyncio.Lock())

    async with lock:
        existing = store.get(idempotency_key)
        if existing is not None:
            if existing["arg_hash"] != arg_hash:
                raise IdempotencyConflictError(f"Key {idempotency_key} reused with mutated arguments!")
            status = existing["status"]
            if status == "COMPLETED":
                return {**existing["result"], "_idempotent_replay": True}
            if status == "RECONCILIATION_REQUIRED":
                raise AmbiguousExecutionError(
                    f"Key {idempotency_key} has an unresolved outcome ({existing.get('error')}); "
                    "reconcile downstream state before retrying."
                )
            raise RuntimeError(f"Operation {idempotency_key} is currently IN_PROGRESS.")

        store[idempotency_key] = {"status": "IN_PROGRESS", "arg_hash": arg_hash, "result": None}
        try:
            result = await fn(**tool_args)
            store[idempotency_key] = {"status": "COMPLETED", "arg_hash": arg_hash, "result": result}
            return {**result, "_idempotent_replay": False}
        except PreExecutionError:
            # Confirmed failure before external effect started: safe to remove and retry
            store.pop(idempotency_key, None)
            raise
        except asyncio.CancelledError as cancel_exc:
            # CancelledError inherits from BaseException (bypasses `except Exception:`).
            # Execution already started (`fn` was invoked), so external state is uncertain:
            # quarantine as RECONCILIATION_REQUIRED and re-raise cancellation!
            store[idempotency_key] = {
                "status": "RECONCILIATION_REQUIRED",
                "arg_hash": arg_hash,
                "result": None,
                "error": f"CancelledError: {cancel_exc or 'task cancelled after execution started'}",
            }
            raise
        except Exception as exc:
            # Outcome is ambiguous (effect may have committed before timeout/network drop):
            # keep record in RECONCILIATION_REQUIRED so retries do not blindly duplicate the effect!
            store[idempotency_key] = {
                "status": "RECONCILIATION_REQUIRED",
                "arg_hash": arg_hash,
                "result": None,
                "error": f"{type(exc).__name__}: {exc}",
            }
            raise AmbiguousExecutionError(
                f"Operation {idempotency_key} failed with ambiguous outcome; marked RECONCILIATION_REQUIRED."
            ) from exc

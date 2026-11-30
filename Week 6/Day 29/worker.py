"""
Day 29 Retryable Worker with Bounded Attempts
Implements retry logic with a strict ceiling (MAX_RETRIES = 3).
Integrates with IdempotencyManager to ensure that retrying an operation never produces duplicate results.
"""

from typing import Callable, Any, Dict
from idempotency import IdempotencyManager, IdempotencyState


class RetryableWorker:
    """
    Executes tasks with bounded retry policies and idempotency enforcement.
    """
    MAX_RETRIES: int = 3

    def __init__(self, idempotency_mgr: IdempotencyManager):
        self.idemp_mgr = idempotency_mgr
        self.execution_count = 0

    def execute_with_idempotency(
        self,
        idempotency_key: str,
        owner_id: int,
            work_fn: Callable[[], Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Executes work_fn safely:
        If idempotency_key has already been processed, returns the saved result.
        Otherwise executes work_fn with bounded retries and caches outcome.
        """
        existing = self.idemp_mgr.acquire_lock(idempotency_key, owner_id)
        if existing and existing.state == IdempotencyState.COMPLETED:
            # Replay cached outcome
            return existing.response_data

        if existing and existing.state == IdempotencyState.IN_PROGRESS:
            raise RuntimeError("Operation currently in progress. Duplicate concurrent request rejected.")

        # Execute with bounded retries
        last_error = None
        for attempt in range(1, self.MAX_RETRIES + 1):
            try:
                self.execution_count += 1
                result = work_fn()
                # Persist outcome for idempotency replay
                self.idemp_mgr.save_outcome(idempotency_key, owner_id, result)
                return result
            except Exception as exc:
                last_error = exc
                if attempt == self.MAX_RETRIES:
                    break

        raise RuntimeError(f"Operation failed after {self.MAX_RETRIES} attempts. Last error: {last_error}")
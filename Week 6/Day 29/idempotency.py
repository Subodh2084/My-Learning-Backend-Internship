"""
Day 29 Idempotency Manager
Prevents duplicate background actions caused by client retries or network drops.
Stores request outcomes keyed by a unique 'Idempotency-Key'.
"""

from typing import Dict, Any, Optional
from datetime import datetime, timezone
from dataclasses import dataclass
from enum import Enum


class IdempotencyState(str, Enum):
    IN_PROGRESS = "IN_PROGRESS"
    COMPLETED = "COMPLETED"


@dataclass
class IdempotencyRecord:
    key: str
    owner_id: int
    state: IdempotencyState
    response_data: Optional[Dict[str, Any]] = None
    created_at: datetime = None

    def __post_init__(self):
        if not self.created_at:
            self.created_at = datetime.now(timezone.utc)


class IdempotencyManager:
    """
    Manages operation deduplication using idempotency keys.
    If a request with an existing key arrives:
    - If COMPLETED: immediately returns the cached outcome (no duplicate processing).
    - If IN_PROGRESS: raises an error or waits (prevents concurrent double-execution).
    """
    def __init__(self):
        self._records: Dict[str, IdempotencyRecord] = {}

    def acquire_lock(self, key: str, owner_id: int) -> Optional[IdempotencyRecord]:
        """
        Attempts to register the key.
        Returns existing record if found, or None if lock successfully acquired.
        """
        composite_key = f"user:{owner_id}:idemp:{key}"
        if composite_key in self._records:
            return self._records[composite_key]

        # Acquire lock in IN_PROGRESS state
        self._records[composite_key] = IdempotencyRecord(
            key=composite_key,
            owner_id=owner_id,
            state=IdempotencyState.IN_PROGRESS
        )
        return None

    def save_outcome(self, key: str, owner_id: int, response_data: Dict[str, Any]) -> None:
        """Stores final response and marks state as COMPLETED."""
        composite_key = f"user:{owner_id}:idemp:{key}"
        record = self._records.get(composite_key)
        if record:
            record.state = IdempotencyState.COMPLETED
            record.response_data = response_data

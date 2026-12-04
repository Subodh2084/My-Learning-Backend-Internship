"""
Day 33 Liveness vs Readiness Health Service
Separates process health (/health/live) from database readiness (/health/ready).
"""

from typing import Tuple, Dict, Any
import time


class DatabaseDependencyChecker:
    """Simulates database connectivity probe with timeout and health state."""
    def __init__(self):
        self.is_database_online: bool = True
        self.latency_ms: float = 12.0

    def check_connection(self, timeout_seconds: float = 2.0) -> Tuple[bool, str]:
        """
        Executes a database ping (e.g. SELECT 1).
        Returns (is_healthy, status_message).
        """
        if not self.is_database_online:
            return False, "Database connection refused: host 'db:5432' unreachable."
        return True, "Database connection operational."


class HealthService:
    """
    Implements standard Kubernetes/Container health probes:
    - Liveness (/health/live): returns 200 if ASGI process is running.
    - Readiness (/health/ready): returns 200 if dependencies (DB) are ready, or 503 if unavailable.
    """
    def __init__(self, db_checker: DatabaseDependencyChecker):
        self.db_checker = db_checker

    def check_liveness(self) -> Dict[str, Any]:
        """Process is running and responsive."""
        return {
            "status": "alive",
            "uptime_seconds": 120,
            "timestamp": time.time()
        }

    def check_readiness(self) -> Tuple[int, Dict[str, Any]]:
        """Validates that critical backend dependencies are reachable."""
        is_healthy, message = self.db_checker.check_connection(timeout_seconds=2.0)
        if not is_healthy:
            return 503, {
                "status": "not_ready",
                "database": "down",
                "error": message
            }
        return 200, {
            "status": "ready",
            "database": "connected"
        }

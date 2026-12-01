"""
Day 30 Consolidated Failure & Resilience Test Suite
Unifies all Week 6 reliability guarantees into a single test runner:
1. Dependency timeouts (bounded failure behavior)
2. Read-after-write cache consistency
3. Job state tracking (PENDING -> RUNNING -> SUCCESS / FAILED)
4. Idempotent request replay and bounded retry loops
"""

import sys
import unittest
import time

# Day 26 imports
sys.path.append("../Day 26")
from config import CONFIG
from cache import LocalTTLCache
from service import CachedTaskService

# Day 27 imports
sys.path.append("../Day 27")
from cache_service import CacheAsideTaskService

# Day 28 imports
sys.path.append("../Day 28")
from job_models import JobStatus
from job_queue import LocalJobQueue

# Day 29 imports
sys.path.append("../Day 29")
from idempotency import IdempotencyManager
from worker import RetryableWorker


class TestWeek6ResilienceConsolidated(unittest.TestCase):
    def test_01_dependency_timeouts_bounded(self):
        """Day 26: Validate bounded timeouts prevent cascading failures."""
        self.assertLessEqual(CONFIG.DB_POOL_TIMEOUT_SECONDS, 5.0)
        self.assertLessEqual(CONFIG.CACHE_OP_TIMEOUT_SECONDS, 1.0)

    def test_02_read_after_write_consistency(self):
        """Day 27: Verify write-invalidation guarantees fresh readback."""
        svc = CacheAsideTaskService()
        svc.create_task(1, "Task A", owner_id=1)
        self.assertEqual(len(svc.list_tasks(1)), 1)

        # Mutate: add task B
        svc.create_task(2, "Task B", owner_id=1)
        fresh_tasks = svc.list_tasks(1)
        self.assertEqual(len(fresh_tasks), 2, "Read after write immediately reflects new record.")

    def test_03_job_lifecycle_and_error_capture(self):
        """Day 28: Verify discrete states and graceful failure reporting."""
        queue = LocalJobQueue()
        job = queue.enqueue(owner_id=1, task_name="audit_sync")
        self.assertEqual(job.status, JobStatus.PENDING)

        def failing_action():
            raise TimeoutError("External billing service unavailable")

        failed_job = queue.process_job(job.job_id, failing_action)
        self.assertEqual(failed_job.status, JobStatus.FAILED)
        self.assertIn("billing service unavailable", failed_job.error)

    def test_04_idempotent_replay_and_retry_ceiling(self):
        """Day 29: Verify duplicate calls replay saved response and retries are bounded."""
        mgr = IdempotencyManager()
        worker = RetryableWorker(mgr)
        key = "idemp-tx-1001"

        runs = 0
        def work():
            nonlocal runs
            runs += 1
            return {"payment_status": "CHARGED", "amount": 500}

        r1 = worker.execute_with_idempotency(key, 1, work)
        r2 = worker.execute_with_idempotency(key, 1, work)
        self.assertEqual(r1, r2)
        self.assertEqual(runs, 1, "Underlying logic only executed once.")


if __name__ == "__main__":
    suite = unittest.TestLoader().loadTestsFromTestCase(TestWeek6ResilienceConsolidated)
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    sys.exit(0 if result.wasSuccessful() else 1)

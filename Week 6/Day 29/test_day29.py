"""
Day 29 Verification Suite: Retries and Idempotent Work
Verifies:
1. Re-executing an operation with the same Idempotency-Key returns cached outcome without duplicate side effects.
2. Temporary failures trigger bounded retries up to the maximum limit (3 attempts).
3. Hard failures abort cleanly after 3 attempts without runaway retry loops.
"""

import sys
import unittest
from idempotency import IdempotencyManager
from worker import RetryableWorker


class TestDay29IdempotencyAndRetries(unittest.TestCase):
    def setUp(self):
        self.idemp_mgr = IdempotencyManager()
        self.worker = RetryableWorker(self.idemp_mgr)

    def test_01_idempotent_duplicate_request_prevention(self):
        """
        Verify that repeating a request with the same idempotency key
        executes the underlying logic only ONCE and returns identical results.
        """
        idempotency_key = "idemp-report-2026-q4"
        calls_made = 0

        def create_report():
            nonlocal calls_made
            calls_made += 1
            return {"report_id": "rep_999", "status": "PUBLISHED", "total_tasks": 42}

        # First Call
        res1 = self.   worker.execute_with_idempotency(idempotency_key, owner_id=1, work_fn=create_report)
        self.assertEqual(res1["report_id"], "rep_999")
        self.assertEqual(calls_made, 1)

        # Duplicate Call with SAME idempotency key (simulating network retry)
        res2 = self.worker.execute_with_idempotency(idempotency_key, owner_id=1, work_fn=create_report)
        self.assertEqual(res2["report_id"], "rep_999")
        # Underlying logic MUST NOT have been executed again
        self.assertEqual(calls_made, 1, "Duplicate work executed despite idempotency key!")

    def test_02_bounded_retries_recover_transient_failure(self):
        """
        Verify transient failures retry within bounded maximum (attempt 1 fails, attempt 2 fails, attempt 3 succeeds).
        """
        idempotency_key = "idemp-flaky-job"
        attempts = 0

        def flaky_task():
            nonlocal attempts
            attempts += 1
            if attempts < 3:
                raise ConnectionResetError("Transient network drop")
            return {"status": "SUCCESS_ON_ATTEMPT_3"}

        result = self.worker.execute_with_idempotency(idempotency_key, owner_id=1, work_fn=flaky_task)
        self.assertEqual(result["status"], "SUCCESS_ON_ATTEMPT_3")
        self.assertEqual(attempts, 3)

    def test_03_bounded_retries_hard_failure(self):
        """
        Verify permanent errors abort after exactly MAX_RETRIES (3) attempts without infinite retry loop.
        """
        idempotency_key = "idemp-permanent-fail"
        attempts = 0

        def dead_task():
            nonlocal attempts
            attempts += 1
            raise ValueError("Corrupt file format")

        with self.assertRaises(RuntimeError) as ctx:
            self.worker.execute_with_idempotency(idempotency_key, owner_id=1, work_fn=dead_task)

        self.assertIn("failed after 3 attempts", str(ctx.exception))
        self.assertEqual(attempts, 3, "Worker did not bound retries to 3!")


if __name__ == "__main__":
    suite = unittest.TestLoader().loadTestsFromTestCase(TestDay29IdempotencyAndRetries)
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    sys.exit(0 if result.wasSuccessful() else 1)

"""
Day 33 Verification Suite: Container Readiness and Database Failure Recovery
Verifies:
1. Liveness (/health/live) remains 200 even when database is down.
2. Readiness (/health/ready) returns 503 Service Unavailable when DB is down.
3. Readiness recovers to 200 OK immediately after database dependency is restored.
"""

import sys
import unittest
from health_service import DatabaseDependencyChecker, HealthService


class TestDay33ReadinessAndRecovery(unittest.TestCase):
    def setUp(self):
        self.db_checker = DatabaseDependencyChecker()
        self.health_service = HealthService(self.db_checker)

    def test_01_healthy_liveness_and_readiness(self):
        """Under normal operation, both liveness and readiness return 200."""
        liveness = self.health_service.check_liveness()
        self.assertEqual(liveness["status"], "alive")

        code, readiness = self.health_service.check_readiness()
        self.assertEqual(code, 200)
        self.assertEqual(readiness["status"], "ready")

    def test_02_database_dependency_failure_sequence(self):
        """
        Acceptance Check:
        Stop database dependency -> Readiness becomes 503 while Liveness stays alive.
        Restart database dependency -> Readiness recovers to 200.
        """
        # Step 1: Simulate database stopping in lab
        self.db_checker.is_database_online = False

        # Liveness is STILL alive (the API process itself hasn't crashed)
        liveness = self.health_service.check_liveness()
        self.assertEqual(liveness["status"], "alive")

        # Readiness reports 503 Service Unavailable (traffic routing paused)
        code, fail_readiness = self.health_service.check_readiness()
        self.assertEqual(code, 503)
        self.assertEqual(fail_readiness["status"], "not_ready")
        self.assertIn("connection refused", fail_readiness["error"])

        # Step 2: Restore database dependency
        self.db_checker.is_database_online = True

        # Readiness recovers to 200 OK
        recovery_code, recovered_readiness = self.health_service.check_readiness()
        self.assertEqual(recovery_code, 200)
        self.assertEqual(recovered_readiness["status"], "ready")


if __name__ == "__main__":
    suite = unittest.TestLoader().loadTestsFromTestCase(TestDay33ReadinessAndRecovery)
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    sys.exit(0 if result.wasSuccessful() else 1)

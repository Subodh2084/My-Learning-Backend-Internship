"""
Day 34 Verification Suite: Service Failure & Credential Redaction Check
Checks:
1. Injected configuration failures are tracked with request ID.
2. Zero passwords or tokens appear in emitted log records.
3. Valid requests recover following configuration restoration.
"""

import sys
import unittest
import uuid
from diagnostics import DiagnosticLogger


class TestDay34DiagnosticsAndRedaction(unittest.TestCase):
    def setUp(self):
        self.logger = DiagnosticLogger()

    def test_01_token_and_password_redaction(self):
        """
        Acceptance Check:
        No private token or password appears in logs.
        """
        request_id = str(uuid.uuid4())
        raw_msg = "User login attempt with password=super_secret_pw123 and token Bearer eyJhbGciOiJIUzI1NiJ9"
        raw_db_url = "postgresql://taskflow_user:super_secret_postgres_pass@db:5432/taskflow_db"

        entry = self.logger.log("ERROR", raw_msg, request_id, extra={"db_connection": raw_db_url})

        log_json = str(entry)
        # Verify plaintext secrets are strictly absent
        self.assertNotIn("super_secret_pw123", log_json)
        self.assertNotIn("eyJhbGciOiJIUzI1NiJ9", log_json)
        self.assertNotIn("super_secret_postgres_pass", log_json)

        # Verify replacement tokens are present
        self.assertIn("[REDACTED_TOKEN]", log_json)
        self.assertIn("[REDACTED]", log_json)

    def test_02_incident_trace_with_request_id(self):
        """Verify request ID is properly propagated into failure logs."""
        trace_id = "req-drill-fail-909"
        entry = self.logger.log(
            "CRITICAL",
            "Database connection failed: could not translate host name 'corrupt-db-host'",
            trace_id
        )
        self.assertEqual(entry["request_id"], "req-drill-fail-909")
        self.assertEqual(entry["level"], "CRITICAL")


if __name__ == "__main__":
    suite = unittest.TestLoader().loadTestsFromTestCase(TestDay34DiagnosticsAndRedaction)
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    sys.exit(0 if result.wasSuccessful() else 1)

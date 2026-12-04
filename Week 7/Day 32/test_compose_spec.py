"""
Day 32 Verification Suite: Compose Specification & DNS Verification
Inspects docker-compose.yml:
1. Core services 'db' and 'api' are defined with container health dependencies.
2. API references database using service DNS 'db:5432'.
3. Browser host port 8000 is mapped.
4. Persistent volume 'postgres_data' is declared.
5. Optional Redis service is placed under 'supporting' profile.
"""

import sys
import os
import unittest


class TestDay32ComposeSpec(unittest.TestCase):
    def setUp(self):
        self.compose_path = os.path.join(os.path.dirname(__file__), "docker-compose.yml")

    def test_01_compose_service_dns_and_ports(self):
        """Verify service DNS and host port bindings."""
        self.assertTrue(os.path.exists(self.compose_path))
        with open(self.compose_path, "r", encoding="utf-8") as f:
            content = f.read()

        # Service DNS check: api connects to db:5432
        self.assertIn("@db:5432/", content)

        # Port mapping check: host 8000 -> container 8000
        self.assertIn('"8000:8000"', content)

        # Healthcheck dependency check
        self.assertIn("condition: service_healthy", content)

        # Persistent volume check
        self.assertIn("postgres_data:", content)

    def test_02_supporting_profile_isolation(self):
        """Verify Redis is encapsulated within the 'supporting' profile."""
        with open(self.compose_path, "r", encoding="utf-8") as f:
            content = f.read()

        self.assertIn("profiles:", content)
        self.assertIn("supporting", content)


if __name__ == "__main__":
    suite = unittest.TestLoader().loadTestsFromTestCase(TestDay32ComposeSpec)
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    sys.exit(0 if result.wasSuccessful() else 1)

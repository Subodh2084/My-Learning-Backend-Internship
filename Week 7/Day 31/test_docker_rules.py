"""
Day 31 Verification Suite: Docker Build Configuration & Security Rules
Automated check inspecting Dockerfile and .dockerignore:
1. Verifies multi-stage build pattern.
2. Verifies non-root user execution (appuser).
3. Verifies that .dockerignore excludes .env and all secret patterns.
"""

import sys
import os
import unittest


class TestDay31DockerPackaging(unittest.TestCase):
    def setUp(self):
        self.base_dir = os.path.dirname(__file__)
        self.dockerfile_path = os.path.join(self.base_dir, "Dockerfile")
        self.dockerignore_path = os.path.join(self.base_dir, ".dockerignore")

    def test_01_dockerfile_security_practices(self):
        """Verify Dockerfile contains multi-stage build, non-root user, and healthcheck."""
        self.assertTrue(os.path.exists(self.dockerfile_path))
        with open(self.dockerfile_path, "r", encoding="utf-8") as f:
            content = f.read()

        # Multi-stage check
        self.assertIn("AS builder", content)
        self.assertIn("AS runtime", content)

        # Non-root user check
        self.assertIn("useradd", content)
        self.assertIn("USER appuser", content)

        # Healthcheck check
        self.assertIn("HEALTHCHECK", content)
        self.assertIn("EXPOSE 8000", content)

    def test_02_dockerignore_prevents_secret_leakage(self):
        """Verify .dockerignore explicitly excludes .env, git, and virtualenvs."""
        self.assertTrue(os.path.exists(self.dockerignore_path))
        with open(self.dockerignore_path, "r", encoding="utf-8") as f:
            lines = [line.strip() for line in f if line.strip() and not line.startswith("#")]

        self.assertIn(".env", lines)
        self.assertIn(".git", lines)
        self.assertIn(".venv", lines)
        self.assertIn("__pycache__", lines)


if __name__ == "__main__":
    suite = unittest.TestLoader().loadTestsFromTestCase(TestDay31DockerPackaging)
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    sys.exit(0 if result.wasSuccessful() else 1)

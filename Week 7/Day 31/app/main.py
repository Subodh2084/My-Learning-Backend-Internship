"""
Day 31 Minimal Container Health API
"""

from fastapi import FastAPI

app = FastAPI(title="TaskFlow Containerized Service")


@app.get("/health")
def health_check():
    """Liveness probe endpoint utilized by Docker HEALTHCHECK."""
    return {"status": "ok", "environment": "docker", "day": 31}

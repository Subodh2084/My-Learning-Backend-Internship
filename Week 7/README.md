# Week 7: Docker Compose & Readiness — Module Summary

## 🎯 Weekly Focus
Containerizing the application stack, configuring internal service DNS networks, implementing separate liveness and readiness health checks, and establishing production runbooks.

---

## 📊 Week 7 Sprint & Deliverables Tracker

| Day | Module / Concept | Task / Objective | Status | Artifact / Deliverable | Verified Checkpoint |
| :--- | :--- | :--- | :---: | :--- | :--- |
| **Day 31** | **Docker API Image** | Build multi-stage Dockerfile; non-root user `appuser`; exclude secrets. | Complete | `Week 7/Day 31/Dockerfile`<br>↳ `test_docker_rules.py` | • Multi-stage verified.<br>• Non-root UID 10001 enforced.<br>• `.dockerignore` filters `.env`. |
| **Day 32** | **Compose Service Network** | Connect API & Postgres using service DNS `db:5432`; define volumes & profiles. | Complete | `Week 7/Day 32/docker-compose.yml`<br>↳ `test_compose_spec.py` | • DNS name `db` verified.<br>• Persistent volume configured.<br>• Optional services in `supporting` profile. |
| **Day 33** | **Container Readiness & Persistence** | Distinguish liveness from readiness (`/health/ready`); test DB recovery. | Complete | `Week 7/Day 33/health_service.py`<br>↳ `test_readiness.py` | • Readiness drops to 503 on DB drop.<br>• Liveness stays alive.<br>• Readiness auto-recovers. |
| **Day 34** | **Service Failure & Diagnostics** | Redact credentials from logs; correlate errors using `X-Request-ID`. | Complete | `Week 7/Day 34/diagnostics.py`<br>↳ `INCIDENT_REPORT.md` | • Zero tokens/passwords leaked.<br>• Request ID traces injected failures. |
| **Day 35** | **Packaging Review** | Compile peer runbook; test startup & non-destructive vs destructive cleanup. | Complete | `Week 7/Day 35/RUNBOOK.md`<br>↳ `verify_stack.py` | • Runbook peer-tested.<br>• `down` vs `down -v` clearly defined. |

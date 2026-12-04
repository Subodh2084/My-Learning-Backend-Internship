# Day 33: Container Readiness & Persistence

## 🎯 Probes Architecture

```
                  +-----------------------------------+
                  |      Container: taskflow_api      |
                  +-----------------------------------+
                   /                                 \
                  v                                   v
   [GET /health/live]                        [GET /health/ready]
   Status: 200 OK                            Executes: SELECT 1 ON db:5432
   (Indicates process is running)            - Returns 200 OK (DB Connected)
                                             - Returns 503 (DB Unreachable)
```

### Why Separate Liveness from Readiness?
- If the database restarts or experiences network blips, the API process should **not** be rebooted by Docker or Kubernetes (which causes crash-loops).
- Instead, the **Readiness probe fails (503)**, temporarily pausing ingress traffic until the database heals, while the process remains alive.

---

## 🧪 Acceptance Check
```powershell
python test_readiness.py
```
- [x] Liveness stays alive during database outage.
- [x] Readiness drops to 503 during outage.
- [x] Readiness recovers to 200 after restoration.

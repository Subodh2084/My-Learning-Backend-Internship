# Day 31: Docker API Image

## 🎯 Focus
1. Multi-stage Docker build separating compile-time dependencies from the minimal runtime image.
2. Running the container as a non-privileged user (`appuser`, UID 10001) for security hardening.
3. Enforcing strict build context filtering via `.dockerignore` to prevent leaking secrets (`.env`), git history, or local caches into image layers.

---

## 🛠️ Verification Commands
```powershell
# Build image
docker build -t taskflow-api:day31 .

# Run with port mapping
docker run -d --name taskflow_test -p 8000:8000 taskflow-api:day31

# Verify health endpoint
curl http://localhost:8000/health
```

---

## 🧪 Acceptance Check
Run automated rule verification:
```powershell
python test_docker_rules.py
```
- [x] Multi-stage build confirmed.
- [x] Non-root user execution verified.
- [x] Sensitive files and secrets excluded from context.

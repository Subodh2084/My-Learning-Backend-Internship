# Day 32: Compose Service Network & Profiles

## 🎯 Architecture & DNS Resolution

```
[Host Browser / Curl]  --> http://localhost:8000 (Host Port)
                                 |
                         [taskflow_network]
                                 |
                    +------------+------------+
                    |                         |
               (Service: api)            (Service: db)
              Internal IP 172.20.0.3    Internal IP 172.20.0.2
                    |                         |
                    +---- DNS "db:5432" ----->+
```

### Key Highlights:
1. **Service DNS:** Within the container bridge network `taskflow_network`, the database is addressed via hostname `db` (`postgresql://user:pass@db:5432/taskflow_db`).
2. **Deterministic Startup:** `depends_on` with `condition: service_healthy` ensures the API only starts once PostgreSQL passes its `pg_isready` healthcheck.
3. **Core vs Supporting Separation:** Supporting lab services (Redis) run under the `supporting` profile (`docker compose --profile supporting up`), leaving core API/DB completely decoupled.

---

## 🧪 Acceptance Check
```powershell
python test_compose_spec.py
```
- [x] Verified internal service DNS `db:5432`.
- [x] Verified host port mapping `8000:8000`.
- [x] Verified persistent volume `postgres_data`.
- [x] Verified profile isolation for optional services.
